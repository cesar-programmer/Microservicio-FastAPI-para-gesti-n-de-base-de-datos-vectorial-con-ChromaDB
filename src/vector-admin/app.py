# src/vector-admin/app.py
import os, requests, streamlit as st
from dotenv import load_dotenv

load_dotenv()

# --- helpers ---------------------------------------------------------------

def _hdrs(token: str | None):
    return {"Authorization": f"Bearer {token}"} if token else {}

def _safe_get(url: str, token: str | None, **kw):
    try:
        r = requests.get(url, headers=_hdrs(token), timeout=20, **kw)
        r.raise_for_status()
        return r.json()
    except Exception as e:
        st.warning(f"GET {url} → {e}")
        return {}

def _safe_post(url: str, token: str | None, **kw):
    try:
        r = requests.post(url, headers=_hdrs(token), timeout=60, **kw)
        r.raise_for_status()
        # algunos endpoints devuelven texto
        try:
            return r.json()
        except Exception:
            return {"raw": r.text}
    except Exception as e:
        st.error(f"POST {url} → {e}")
        return {}

def _safe_delete(url: str, token: str | None, **kw):
    try:
        r = requests.delete(url, headers=_hdrs(token), timeout=20, **kw)
        r.raise_for_status()
        return r.json() if r.headers.get("content-type","").startswith("application/json") else {"raw": r.text}
    except Exception as e:
        st.error(f"DELETE {url} → {e}")
        return {}

# --- state (permite editar URL/TOKEN en la UI) -----------------------------

if "api_url" not in st.session_state:
    st.session_state.api_url = os.getenv("API_URL", "http://localhost:8000")
if "api_token" not in st.session_state:
    st.session_state.api_token = os.getenv("API_TOKEN", "changeme")

API_URL = st.session_state.api_url
API_TOKEN = st.session_state.api_token

# --- layout ----------------------------------------------------------------

st.set_page_config(page_title="Vector Admin", page_icon="🧠", layout="wide")
st.title("🧠 Vector Admin")

with st.sidebar:
    st.header("Server")
    api_url_in = st.text_input("API URL", API_URL)
    api_tok_in = st.text_input("Bearer Token (opcional)", API_TOKEN, type="password")
    c1, c2 = st.columns(2)
    with c1:
        if st.button("Apply"):
            st.session_state.api_url = api_url_in.strip()
            st.session_state.api_token = api_tok_in.strip()
            st.rerun()
    with c2:
        if st.button("Refresh"):
            st.rerun()

    # colecciones
    cols = _safe_get(f"{API_URL}/collections", API_TOKEN).get("collections", []) or ["docs"]
    current = st.selectbox("Collection", cols, index=0)

    # crear / borrar
    new_name = st.text_input("Create collection", placeholder="my_collection")
    if st.button("Create"):
        name = (new_name or "docs").strip()
        _safe_post(f"{API_URL}/collections", API_TOKEN, params={"name": name})
        st.success(f"Collection '{name}' created")
        st.rerun()

    # --- Delete selected (con confirmación) ---
    if st.button("Delete selected"):
        st.session_state["_ask_delete"] = True

    if st.session_state.get("_ask_delete"):
        # Si tu versión de Streamlit es >= 1.25 puedes usar st.dialog
        @st.dialog("Confirm delete")
        def _confirm_delete():
            st.warning(f"Vas a borrar la colección **{current}** y todos sus chunks. Esta acción no se puede deshacer.")
            c1, c2 = st.columns(2)
            if c1.button("Cancelar", use_container_width=True):
                st.session_state["_ask_delete"] = False
                st.rerun()
            if c2.button("Sí, borrar", type="primary", use_container_width=True):
                requests.delete(f"{API_URL}/collections/{current}", headers=_hdrs(API_TOKEN))
                st.session_state["_ask_delete"] = False
                st.success(f"Colección '{current}' eliminada")
                st.rerun()

        _confirm_delete()

tab_ingest, tab_query, tab_stats = st.tabs(["Ingest", "Query", "Stats"])

# --- Ingest ---------------------------------------------------------------

with tab_ingest:
    st.subheader("Paste text → chunks")
    t = st.text_area("Text", height=160, placeholder="Pega texto…")
    if st.button("Upsert text"):
        resp = _safe_post(
            f"{API_URL}/upsert/text",
            API_TOKEN,
            json={"text": t, "collection": current},
        )
        chunks = resp.get("chunks")
        if chunks is not None:
            st.success(f"✅ Ingested {chunks} chunk(s)")
        else:
            st.write(resp)

    st.divider()
    st.subheader("Upload files (.txt/.md/.pdf/.docx/.pptx)")
    up = st.file_uploader("Files", type=["txt","md","pdf","docx","pptx"], accept_multiple_files=True)
    if up and st.button("Ingest files"):
        total_chunks, files_ok = 0, 0
        for f in up:
            files = {"file": (f.name, f.getvalue())}
            resp = _safe_post(f"{API_URL}/upsert/file", API_TOKEN, params={"collection": current}, files=files)
            chunks = resp.get("chunks", 0)
            total_chunks += chunks
            files_ok += 1
            st.success(f"📄 {f.name}: {chunks} chunk(s)")
        st.toast(f"Done. {files_ok} file(s), {total_chunks} chunk(s)")

    st.divider()
    st.subheader("Fetch URL (HTML → text)")
    url = st.text_input("https://…")
    if st.button("Ingest URL") and url.strip():
        resp = _safe_post(
            f"{API_URL}/upsert/url",
            API_TOKEN,
            params={"url": url.strip(), "collection": current},
        )
        chunks = resp.get("chunks")
        if chunks is not None:
            st.success(f"🌐 {url} → {chunks} chunk(s)")
        else:
            st.write(resp)

# --- Query ---------------------------------------------------------------

with tab_query:
    st.subheader("Vector search")
    q = st.text_input("Query", placeholder="Pregunta en lenguaje natural…")
    k = st.slider("Top-K (resultados)", 1, 20, 4)
    if st.button("Search"):
        resp = _safe_post(
            f"{API_URL}/query",
            API_TOKEN,
            json={"query": (q or "").strip(), "top_k": int(k), "collection": current},
        )
        items = resp.get("items", [])
        if not items:
            st.info("Sin resultados.")
        for it in items:
            title = f"{it.get('metadata',{}).get('source','(inline)')} — score: {it.get('score')}"
            with st.expander(title):
                st.write(it.get("text","").strip())
                meta = it.get("metadata", {}) or {}
                meta.pop("text", None)
                st.caption("Metadatos")
                st.json(meta)
        st.caption("Nota: el 'score' es una distancia; **más bajo = más similar**.")

# --- Stats ---------------------------------------------------------------

with tab_stats:
    st.subheader("Colección")
    stats = _safe_get(f"{API_URL}/collections/{current}/stats", API_TOKEN)
    st.metric("Chunks", stats.get("count", "?"))

    st.divider()
    st.subheader("Documentos (deduplicado por metadata.source)")
    # 1) intento oficial: endpoint opcional del server
    resp = _safe_get(f"{API_URL}/collections/{current}/sources", API_TOKEN)
    rows = resp.get("items")

    # 2) fallback: si no hay endpoint, pedimos muchos items y deduplicamos por 'source'
    if not rows:
        approx_N = 5000  # seguro para colecciones pequeñas/medianas
        resp = _safe_post(
            f"{API_URL}/query", API_TOKEN,
            json={"query": " ", "top_k": approx_N, "collection": current}
        )
        counts = {}
        for it in resp.get("items", []):
            src = (it.get("metadata") or {}).get("source", "(inline)")
            counts[src] = counts.get(src, 0) + 1
        rows = [{"source": s, "chunks": n} for s, n in sorted(counts.items(), key=lambda x: (-x[1], x[0]))]

    if rows:
        st.dataframe(rows, use_container_width=True, hide_index=True)
        total_docs = len(rows)
        total_chunks = sum(r["chunks"] for r in rows)
        st.caption(f"≈ {total_docs} documento(s) únicos por `source`, {total_chunks} chunk(s) en total.")
    else:
        st.info("No pude inferir documentos. Ingresa texto/archivos primero.")
