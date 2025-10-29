# 🧠 Vector Service API

> Microservicio FastAPI para gestión de base de datos vectorial con ChromaDB

Servicio completo de almacenamiento y búsqueda vectorial con API REST, soporte para múltiples formatos de documentos (texto, PDF, DOCX, PPTX, URL) y UI de administración integrada.

[![Version](https://img.shields.io/badge/version-0.1.0-blue.svg)](https://github.com/tu-repo)
[![Python](https://img.shields.io/badge/python-3.11+-green.svg)](https://www.python.org/)
[![FastAPI](https://img.shields.io/badge/FastAPI-0.104+-teal.svg)](https://fastapi.tiangolo.com/)
[![ChromaDB](https://img.shields.io/badge/ChromaDB-latest-orange.svg)](https://www.trychroma.com/)

---

## 📋 Tabla de Contenidos

- [✨ Características](#-características)
- [🏗️ Arquitectura](#️-arquitectura)
- [🚀 Inicio Rápido](#-inicio-rápido)
- [⚙️ Configuración](#️-configuración)
- [🔐 Autenticación](#-autenticación)
- [📚 API Reference](#-api-reference)
  - [Gestión de Colecciones](#gestión-de-colecciones)
  - [Ingestión de Datos](#ingestión-de-datos)
  - [Búsqueda y Consultas](#búsqueda-y-consultas)
  - [Administración](#administración)
- [💻 Ejemplos de Uso](#-ejemplos-de-uso)
- [🤖 Integración RAG](#-integración-rag)
- [🐳 Despliegue](#-despliegue)
- [📖 Buenas Prácticas](#-buenas-prácticas)

---

## ✨ Características

- 🔍 **Búsqueda Semántica**: Potenciada por embeddings (OpenAI o MiniLM-ONNX)
- 📄 **Múltiples Formatos**: TXT, MD, PDF, DOCX, PPTX y URLs
- 🗂️ **Gestión de Colecciones**: Crear, listar, eliminar y estadísticas
- 🔐 **Autenticación**: Bearer token opcional
- ✂️ **Chunking Inteligente**: Segmentación configurable de documentos
- 🎨 **UI Administrativa**: Interfaz Streamlit para testing
- 🐳 **Docker Ready**: Despliegue con docker-compose
- 📊 **Metadatos Flexibles**: Sistema de etiquetado personalizable
- 🔄 **Persistencia**: Almacenamiento local con DuckDB/Parquet

---

## 🏗️ Arquitectura

```
chroma-service/
├── src/
│   ├── vector-service/              # 🎯 API FastAPI Principal
│   │   ├── app.py                   # Endpoints REST
│   │   ├── backends/                # Backends de BD vectorial
│   │   │   ├── base.py              # Interfaz base
│   │   │   └── chroma_backend.py    # Implementación ChromaDB
│   │   └── utils/                   # Utilidades
│   │       ├── chunking.py          # Segmentación de texto
│   │       ├── loaders.py           # Cargadores de archivos
│   │       └── text_extract.py      # Extracción de texto
│   │
│   └── vector-admin/                # 🎨 UI Streamlit
│       └── app.py                   # Dashboard administrativo
│
├── chroma_db/                       # 💾 Base de datos persistente
├── docker-compose.yml               # 🐳 Orquestación de servicios
├── .env                             # 🔑 Variables de entorno
└── README.md                        # 📖 Documentación
```

**Componentes Clave:**
- **FastAPI Service** → Puerto 8000 (API REST)
- **Streamlit Admin** → Puerto 8501 (UI Web)
- **ChromaDB** → Almacenamiento vectorial persistente

---

## 🚀 Inicio Rápido

### Prerequisitos

- Python 3.11 o superior
- `uv` (recomendado) o `pip`
- Docker & Docker Compose (opcional)

### Instalación Local

```bash
# 1. Clonar repositorio
git clone <tu-repo>
cd chroma-service

# 2. Crear entorno virtual
uv venv
source .venv/bin/activate  # En Windows: .venv\Scripts\activate

# 3. Instalar dependencias
uv pip install fastapi uvicorn chromadb streamlit pypdf python-docx python-pptx beautifulsoup4 pydantic python-dotenv requests

# 4. Configurar variables de entorno
cp .env.example .env
# Editar .env con tus valores

# 5. Iniciar servicio API
cd src/vector-service
uvicorn app:app --host 0.0.0.0 --port 8000 --reload

# 6. (En otra terminal) Iniciar UI Admin
cd src/vector-admin
streamlit run app.py --server.port 8501
```

### Inicio con Docker

```bash
# Construir e iniciar servicios
docker compose up -d --build

# Ver logs
docker compose logs -f

# Detener servicios
docker compose down
```

**URLs de Acceso:**
- API: http://localhost:8000
- Docs interactivos: http://localhost:8000/docs
- UI Admin: http://localhost:8501

---

## ⚙️ Configuración

### Variables de Entorno

#### Servicio API (`src/vector-service`)

| Variable | Descripción | Valor por Defecto |
|----------|-------------|-------------------|
| `API_BEARER_TOKEN` | Token de autenticación (opcional) | `(vacío)` |
| `CHROMA_PERSIST_DIR` | Directorio de persistencia ChromaDB | `./chroma_db` |
| `DEFAULT_COLLECTION` | Colección por defecto | `docs` |
| `OPENAI_API_KEY` | API key de OpenAI (opcional) | `(vacío)` |
| `OPENAI_EMBEDDING_MODEL` | Modelo de embeddings OpenAI | `text-embedding-3-small` |

#### UI Admin (`src/vector-admin`)

| Variable | Descripción | Valor por Defecto |
|----------|-------------|-------------------|
| `API_URL` | URL del servicio API | `http://localhost:8000` |
| `API_TOKEN` | Token para autenticación | `changeme` |

**Nota sobre Embeddings:**
- ✅ Con `OPENAI_API_KEY`: Usa modelos de OpenAI
- ⚡ Sin `OPENAI_API_KEY`: Usa MiniLM-ONNX (local, ~80MB en primera descarga)

### Configuración de Chunking

Los documentos se segmentan automáticamente antes de indexar:

- **Tamaño del chunk**: 1000 caracteres
- **Overlap**: 200 caracteres
- **Preserva contexto** entre fragmentos consecutivos

---

## 🔐 Autenticación

### Sin Autenticación
Si `API_BEARER_TOKEN` no está definido, todas las peticiones son públicas.

### Con Bearer Token
Si `API_BEARER_TOKEN` está configurado:

```bash
# Todas las peticiones requieren header
Authorization: Bearer <TOKEN>
```

**Códigos de Error:**
- `401 Unauthorized` → Token no proporcionado
- `403 Forbidden` → Token inválido

**Códigos de Error:**
- `401 Unauthorized` → Token no proporcionado
- `403 Forbidden` → Token inválido

---

## 📚 API Reference

### Base URL
```
http://localhost:8000
```

### Gestión de Colecciones

#### 🔹 Healthcheck
```http
GET /health
```

**Respuesta:**
```json
{ "status": "ok" }
```

---

#### 🔹 Listar Colecciones
```http
GET /collections
```

**Respuesta:**
```json
{
  "collections": ["docs", "my_collection"]
}
```

---

#### 🔹 Crear Colección
```http
POST /collections?name=<collection_name>
```

**Parámetros:**
- `name` (query): Nombre de la colección

**Respuesta:**
```json
{
  "ok": true,
  "name": "my_collection"
}
```

---

#### 🔹 Eliminar Colección
```http
DELETE /collections/{name}
```

**Respuesta:**
```json
{ "ok": true }
```

⚠️ **Advertencia**: Elimina la colección y todos sus chunks permanentemente.

---

#### 🔹 Estadísticas de Colección
```http
GET /collections/{name}/stats
```

**Respuesta:**
```json
{
  "name": "docs",
  "count": 78
}
```

> `count` representa número de **chunks**, no archivos originales.

---

#### 🔹 Listar Fuentes (Sources)
```http
GET /collections/{name}/sources
```

**Respuesta:**
```json
{
  "sources": [
    "manual.pdf",
    "inline",
    "https://example.com/page"
  ]
}
```

Lista única de `metadata.source`. Útil para filtrado y limpieza.

---

### Ingestión de Datos

#### 🔹 Upsert de Texto Inline
```http
POST /upsert/text
Content-Type: application/json
```

**Body:**
```json
{
  "text": "Tu texto crudo aquí...",
  "metadata": {
    "source": "inline",
    "topic": "demo"
  },
  "collection": "docs",
  "doc_id": "mydoc-001"
}
```

**Parámetros:**
- `text` (requerido): Texto a indexar
- `metadata` (opcional): Metadatos personalizados
- `collection` (opcional): Nombre de colección
- `doc_id` (opcional): Prefijo para IDs de chunks

**Respuesta:**
```json
{
  "ok": true,
  "chunks": 12
}
```

**IDs Generados**: `mydoc-001_0`, `mydoc-001_1`, `mydoc-001_2`, ...

---

#### 🔹 Upsert de Archivo
```http
POST /upsert/file?collection=<name>
Content-Type: multipart/form-data
```

**Form Data:**
- `file`: Archivo (.txt, .md, .pdf, .docx, .pptx)

**Respuesta:**
```json
{
  "ok": true,
  "chunks": 21
}
```

**Metadatos Automáticos:**
- `source`: Nombre del archivo
- `chunk_index`: Índice del fragmento

**Errores:**
- `400`: No se pudo extraer texto

---

#### 🔹 Upsert de URL
```http
POST /upsert/url?url=<https_url>&collection=<name>
```

**Parámetros:**
- `url` (query): URL completa (https)
- `collection` (query, opcional): Colección destino

**Respuesta:**
```json
{
  "ok": true,
  "chunks": 9
}
```

Extrae texto plano de HTML.

---

### Búsqueda y Consultas

#### 🔹 Query (Búsqueda Semántica)
```http
POST /query
Content-Type: application/json
```

**Body:**
```json
{
  "query": "¿Cómo optimizar el rendimiento?",
  "top_k": 4,
  "filters": {
    "source": "manual.pdf"
  },
  "collection": "docs"
}
```

**Parámetros:**
- `query` (requerido): Pregunta o término de búsqueda
- `top_k` (opcional): Número de resultados (default: 4)
- `filters` (opcional): Filtros por metadata
- `collection` (opcional): Colección objetivo

**Respuesta:**
```json
{
  "items": [
    {
      "id": "manual.pdf_11",
      "text": "...texto del chunk...",
      "metadata": {
        "source": "manual.pdf",
        "chunk_index": 11
      },
      "score": 1.0486
    }
  ]
}
```

**Score**: Mayor score = mayor similitud semántica

---

### Administración

#### 🔹 Eliminar por IDs
```http
POST /delete
Content-Type: application/json
```

**Body:**
```json
{
  "ids": ["mydoc-001_0", "mydoc-001_1"],
  "collection": "docs"
}
```

**Respuesta:**
```json
{
  "ok": true,
  "deleted": 2
}
```

---

## 💻 Ejemplos de Uso

### Configuración para cURL

```bash
# Si usas autenticación
export TOKEN="changeme"
export API_URL="http://127.0.0.1:8000"
```

### Ejemplos cURL

#### Healthcheck
```bash
curl -H "Authorization: Bearer $TOKEN" $API_URL/health
```

#### Crear Colección
```bash
curl -X POST \
  -H "Authorization: Bearer $TOKEN" \
  "$API_URL/collections?name=docs"
```

#### Upsert Texto
```bash
curl -X POST \
  -H "Authorization: Bearer $TOKEN" \
  -H "Content-Type: application/json" \
  -d '{
    "text": "Hola mundo. Este texto será segmentado.",
    "collection": "docs",
    "metadata": {"source": "inline", "project": "demo"},
    "doc_id": "hola-001"
  }' \
  $API_URL/upsert/text
```

#### Subir PDF
```bash
curl -X POST \
  -H "Authorization: Bearer $TOKEN" \
  -F "file=@/ruta/a/documento.pdf" \
  "$API_URL/upsert/file?collection=docs"
```

#### Ingestar desde URL
```bash
curl -X POST \
  -H "Authorization: Bearer $TOKEN" \
  "$API_URL/upsert/url?url=https://example.com&collection=docs"
```

#### Búsqueda Semántica
```bash
curl -X POST \
  -H "Authorization: Bearer $TOKEN" \
  -H "Content-Type: application/json" \
  -d '{
    "query": "mejores prácticas de rendimiento web",
    "top_k": 4,
    "collection": "docs"
  }' \
  $API_URL/query
```

#### Listar Fuentes
```bash
curl -H "Authorization: Bearer $TOKEN" \
  $API_URL/collections/docs/sources
```

#### Eliminar por IDs
```bash
curl -X POST \
  -H "Authorization: Bearer $TOKEN" \
  -H "Content-Type: application/json" \
  -d '{
    "ids": ["hola-001_0", "hola-001_1"],
    "collection": "docs"
  }' \
  $API_URL/delete
```

#### Eliminar Colección
```bash
curl -X DELETE \
  -H "Authorization: Bearer $TOKEN" \
  $API_URL/collections/docs
```

---

## 🤖 Integración RAG

### A) Cliente Básico con Requests

```python
import os
import requests

# Configuración
API_URL = os.getenv("API_URL", "http://127.0.0.1:8000")
TOKEN = os.getenv("API_TOKEN", "changeme")
HEADERS = {"Authorization": f"Bearer {TOKEN}"} if TOKEN else {}

def search_chunks(question: str, k: int = 4, collection: str = "docs"):
    """Busca chunks relevantes para una pregunta."""
    response = requests.post(
        f"{API_URL}/query",
        json={
            "query": question,
            "top_k": k,
            "collection": collection
        },
        headers=HEADERS
    )
    response.raise_for_status()
    return response.json()["items"]

def build_prompt(question: str, items):
    """Construye prompt con contexto para el LLM."""
    context = "\n\n---\n\n".join(item["text"] for item in items)
    return f"""Usa el contexto para responder con precisión.

[Contexto]
{context}

[Pregunta]
{question}

Responde en español y cita las partes relevantes del contexto.
"""

# Ejemplo de uso
if __name__ == "__main__":
    question = "¿Cómo acelerar un sitio web en móvil?"
    hits = search_chunks(question, k=4)
    prompt = build_prompt(question, hits)
    
    print(prompt)
    # Aquí llamarías a tu LLM (OpenAI, Gemini, etc.) con este prompt
```

---

### B) Retriever con LangChain

```python
from typing import List, Optional
import requests
import os
from langchain_core.documents import Document
from langchain_core.retrievers import BaseRetriever
from langchain_openai import ChatOpenAI
from langchain.chains.combine_documents import create_stuff_documents_chain
from langchain_core.prompts import ChatPromptTemplate

# Configuración
API_URL = os.getenv("API_URL", "http://127.0.0.1:8000")
TOKEN = os.getenv("API_TOKEN", "changeme")
HEADERS = {"Authorization": f"Bearer {TOKEN}"} if TOKEN else {}

class VectorServiceRetriever(BaseRetriever):
    """Retriever personalizado para Vector Service API."""
    
    api_url: str = API_URL
    collection: str = "docs"
    k: int = 4
    headers: Optional[dict] = HEADERS

    def _get_relevant_documents(
        self, 
        query: str, 
        *, 
        run_manager=None
    ) -> List[Document]:
        """Recupera documentos relevantes del servicio."""
        response = requests.post(
            f"{self.api_url}/query",
            json={
                "query": query,
                "top_k": self.k,
                "collection": self.collection
            },
            headers=self.headers
        )
        response.raise_for_status()
        items = response.json().get("items", [])
        
        return [
            Document(
                page_content=item["text"],
                metadata=item.get("metadata", {})
            )
            for item in items
        ]

# Crear retriever
retriever = VectorServiceRetriever(k=4, collection="docs")

# Configurar prompt
prompt = ChatPromptTemplate.from_messages([
    ("system", "Usa los documentos proporcionados para responder con precisión en español."),
    ("human", "{question}")
])

# Crear cadena RAG
llm = ChatOpenAI(model="gpt-4o-mini")
rag_chain = create_stuff_documents_chain(llm, prompt)

def ask(question: str):
    """Realiza una pregunta usando RAG."""
    docs = retriever.get_relevant_documents(question)
    return rag_chain.invoke({
        "question": question,
        "context": docs
    })

# Uso
print(ask("¿Cuáles son las mejores prácticas de performance web?"))
```

---

### C) Nodo para LangGraph

```python
import requests
import os

API_URL = os.getenv("API_URL", "http://127.0.0.1:8000")
TOKEN = os.getenv("API_TOKEN", "changeme")
HEADERS = {"Authorization": f"Bearer {TOKEN}"} if TOKEN else {}

def retrieve_node(state):
    """Nodo de retrieval para grafos LangGraph."""
    question = state["question"]
    k = state.get("k", 4)
    collection = state.get("collection", "docs")
    
    # Realizar búsqueda
    response = requests.post(
        f"{API_URL}/query",
        json={
            "query": question,
            "top_k": k,
            "collection": collection
        },
        headers=HEADERS
    )
    
    # Actualizar estado con contexto
    state["context"] = [
        {
            "text": item["text"],
            "metadata": item.get("metadata", {})
        }
        for item in response.json().get("items", [])
    ]
    
    return state
```

---

## 🐳 Despliegue

### A) Local con uv + uvicorn

```bash
# 1. Crear entorno
uv venv
source .venv/bin/activate

# 2. Instalar dependencias
uv pip install -r requirements.txt

# 3. Configurar .env
cat > .env << EOF
API_BEARER_TOKEN=changeme
CHROMA_PERSIST_DIR=./chroma_db
DEFAULT_COLLECTION=docs
OPENAI_EMBEDDING_MODEL=text-embedding-3-small
EOF

# 4. Iniciar servicio API
cd src/vector-service
uvicorn app:app --host 0.0.0.0 --port 8000 --reload

# 5. (Terminal 2) Iniciar UI
cd src/vector-admin
streamlit run app.py --server.port 8501
```

---

### B) Producción con Gunicorn

```bash
# Instalar gunicorn
uv pip install gunicorn uvicorn

# Ejecutar con workers
gunicorn -w 2 \
  -k uvicorn.workers.UvicornWorker \
  -b 0.0.0.0:8000 \
  app:app \
  --chdir src/vector-service
```

**Recomendaciones:**
- Usar Nginx como reverse proxy
- Configurar TLS/SSL
- Implementar rate limiting
- Configurar logs persistentes

---

### C) Docker Compose

#### `docker-compose.yml`

```yaml
version: "3.9"

services:
  vector-service:
    build:
      context: .
      dockerfile: Dockerfile.service
    environment:
      - API_BEARER_TOKEN=changeme
      - CHROMA_PERSIST_DIR=/data/chroma
      - DEFAULT_COLLECTION=docs
      - OPENAI_EMBEDDING_MODEL=text-embedding-3-small
      # - OPENAI_API_KEY=${OPENAI_API_KEY}
    volumes:
      - ./data/chroma:/data/chroma
    ports:
      - "8000:8000"
    restart: unless-stopped
    healthcheck:
      test: ["CMD", "curl", "-f", "http://localhost:8000/health"]
      interval: 30s
      timeout: 10s
      retries: 3

  vector-admin:
    build:
      context: .
      dockerfile: Dockerfile.admin
    environment:
      - API_URL=http://vector-service:8000
      - API_TOKEN=changeme
    ports:
      - "8501:8501"
    depends_on:
      - vector-service
    restart: unless-stopped
```

#### `Dockerfile.service`

```dockerfile
FROM python:3.11-slim

WORKDIR /app

# Instalar dependencias del sistema
RUN apt-get update && apt-get install -y \
    curl \
    && rm -rf /var/lib/apt/lists/*

# Copiar e instalar dependencias Python
COPY requirements.txt .
RUN pip install --no-cache-dir -r requirements.txt

# Copiar código de la aplicación
COPY src/vector-service /app

ENV PYTHONUNBUFFERED=1

EXPOSE 8000

CMD ["python", "-m", "uvicorn", "app:app", "--host", "0.0.0.0", "--port", "8000"]
```

#### `Dockerfile.admin`

```dockerfile
FROM python:3.11-slim

WORKDIR /app

# Copiar e instalar dependencias
COPY requirements-admin.txt .
RUN pip install --no-cache-dir -r requirements-admin.txt

# Copiar código de la UI
COPY src/vector-admin /app

ENV STREAMLIT_SERVER_HEADLESS=true
ENV STREAMLIT_SERVER_PORT=8501

EXPOSE 8501

CMD ["streamlit", "run", "app.py", "--server.port", "8501", "--server.address", "0.0.0.0"]
```

#### Archivos de Dependencias

**`requirements.txt`** (servicio):
```
fastapi>=0.104.0
uvicorn[standard]>=0.24.0
chromadb>=0.4.0
pydantic>=2.0.0
python-dotenv>=1.0.0
pypdf>=3.17.0
python-docx>=1.1.0
python-pptx>=0.6.0
beautifulsoup4>=4.12.0
requests>=2.31.0
```

**`requirements-admin.txt`** (UI):
```
streamlit>=1.28.0
requests>=2.31.0
python-dotenv>=1.0.0
```

#### Comandos Docker

```bash
# Construir e iniciar
docker compose up -d --build

# Ver logs en tiempo real
docker compose logs -f

# Ver logs de un servicio específico
docker compose logs -f vector-service

# Reiniciar servicios
docker compose restart

# Detener y eliminar
docker compose down

# Detener y eliminar volúmenes
docker compose down -v
```

---

## 📖 Buenas Prácticas

### 1. Gestión de Metadatos

✅ **Usa metadatos descriptivos:**
```json
{
  "source": "manual_v2.pdf",
  "doc_id": "manual-2024-01",
  "tenant_id": "org-123",
  "version": "2.0",
  "lang": "es",
  "created_at": "2024-10-28",
  "category": "technical"
}
```

### 2. Filtrado Efectivo

```bash
# Buscar solo en documentos específicos
curl -X POST $API_URL/query \
  -H "Content-Type: application/json" \
  -d '{
    "query": "rendimiento",
    "filters": {
      "source": "manual.pdf",
      "lang": "es"
    }
  }'
```

### 3. Reindexación

⚠️ **Cuándo reindexar:**
- Cambio de modelo de embeddings
- Modificación de estrategia de chunking
- Actualización importante de documentos

```bash
# Eliminar colección
curl -X DELETE $API_URL/collections/docs

# Recrear y reindexar
curl -X POST "$API_URL/collections?name=docs"
# ... volver a subir documentos
```

### 4. Monitoreo

```bash
# Verificar health regularmente
curl $API_URL/health

# Revisar estadísticas de colecciones
curl $API_URL/collections/docs/stats

# Listar fuentes para auditoría
curl $API_URL/collections/docs/sources
```

### 5. Optimización de Búsqueda

- **`top_k` óptimo**: 3-5 para la mayoría de casos
- **Metadatos estratégicos**: Facilitan filtrado preciso
- **IDs descriptivos**: `doc_id` permite gestión granular

### 6. Seguridad

```bash
# Usar variables de entorno, nunca hardcodear tokens
export API_BEARER_TOKEN=$(openssl rand -hex 32)

# Rotar tokens periódicamente
# Implementar HTTPS en producción
# Limitar rate de requests si es público
```

### 7. WSL2 / Docker

Si usas WSL2, en la UI configura:
```bash
API_URL=http://127.0.0.1:8000  # Para acceso desde Windows
# O en docker-compose
API_URL=http://vector-service:8000  # Para acceso entre contenedores
```

### 8. Notas Importantes

- ⚠️ `count` en `/stats` muestra **chunks**, no archivos originales
- 📊 Múltiples archivos pueden generar el mismo número de chunks
- 🔄 Los `chunk_index` son secuenciales dentro de cada documento
- 💾 La persistencia es automática con `CHROMA_PERSIST_DIR`

---

## 🤝 Contribuir

¿Encontraste un bug o tienes una sugerencia?

1. Fork el repositorio
2. Crea una rama: `git checkout -b feature/mi-mejora`
3. Commit: `git commit -am 'Agrega nueva funcionalidad'`
4. Push: `git push origin feature/mi-mejora`
5. Abre un Pull Request

---

## 📄 Licencia

Este proyecto está bajo licencia MIT. Ver archivo `LICENSE` para más detalles.

---

## 📧 Soporte

- 📖 **Documentación**: Este README
- 🐛 **Issues**: [GitHub Issues](https://github.com/tu-repo/issues)
- 💬 **Discusiones**: [GitHub Discussions](https://github.com/tu-repo/discussions)

---

**Hecho con ❤️ usando FastAPI, ChromaDB y Streamlit**