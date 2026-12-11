# Standalone PDF RAG API

A backend-only multi-PDF question-answering service built with FastAPI, PyMuPDF,
BGE-small embeddings, ChromaDB, and the Gemini API. It runs separately from the
existing NoteMind application so the current API and frontend are not replaced.

## Features

- Upload multiple PDFs in one request.
- Extract text page by page and retain filename/page metadata.
- Split each page into overlapping chunks.
- Embed passages with `BAAI/bge-small-en-v1.5` (384-dimensional vectors).
- Persist vectors in ChromaDB.
- Ask questions across all uploaded PDFs or filter retrieval to selected document IDs.
- Return source filenames and page numbers.
- List and delete individual indexed PDFs.
- Interactive API documentation through FastAPI Swagger UI.

> Scanned/image-only PDFs are not supported yet. The extractor reports this clearly;
> OCR can be added as a later stage.

## Run locally

From the repository root:

```bash
python -m venv .venv

# Windows PowerShell
.\.venv\Scripts\Activate.ps1

# Linux / macOS
source .venv/bin/activate

pip install -r backend/requirements.txt
```

Create or update the repository-root `.env` file:

```env
GEMINI_API_KEY=your_gemini_api_key
GEMINI_MODEL=gemini-2.5-flash
BGE_MODEL_NAME=BAAI/bge-small-en-v1.5
```

Start this standalone API:

```bash
python -m uvicorn backend.document_rag.main:app --host 127.0.0.1 --port 8001 --reload
```

Open **http://127.0.0.1:8001/docs** to use Swagger UI. The BGE model is downloaded
the first time a PDF is uploaded or a question is asked. The ChromaDB files are
stored under `backend/document_rag/data/chroma_db/` and are not committed.

## Endpoints

| Method | Endpoint | Purpose |
|---|---|---|
| GET | `/health` | API and index status |
| POST | `/documents/upload` | Upload one or more PDFs (multipart form field: `files`) |
| GET | `/documents` | List indexed PDFs |
| DELETE | `/documents/{document_id}` | Delete one PDF and its chunks |
| POST | `/chat` | Ask a question against all PDFs or selected document IDs |

### Upload PDFs

Use Swagger UI or send a multipart request with one or more `files` fields:

```bash
curl -X POST "http://127.0.0.1:8001/documents/upload" \
  -F "files=@./invoice-a.pdf" \
  -F "files=@./policy.pdf"
```

### Ask a question

```json
{
  "question": "What is the payment due date?",
  "top_k": 5
}
```

To search only selected PDFs, pass their IDs:

```json
{
  "question": "What is the payment due date?",
  "document_ids": ["document-id-returned-by-upload"],
  "top_k": 5
}
```

## Notes

- Maximum upload size is 20 MB per PDF by default. Override with
  `DOCUMENT_RAG_MAX_FILE_BYTES` (bytes).
- The API is intended for local development. Add authentication, rate limiting,
  and deployment-specific storage controls before exposing it publicly.
- BGE-small is used for both document and query embeddings. Queries include the
  model's recommended retrieval instruction; passage text is embedded without it.
