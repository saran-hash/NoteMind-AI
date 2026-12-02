"""Shared lightweight fixtures for NoteMind AI tests.

The Flask API tests replace external RAG services with deterministic fakes so
CI does not download embedding models or require external API credentials.
"""
import os
import sys
import types

import pytest


BACKEND_DIR = os.path.abspath(os.path.join(os.path.dirname(__file__), "..", "backend"))
if BACKEND_DIR not in sys.path:
    sys.path.insert(0, BACKEND_DIR)

os.environ.setdefault("CHROMA_PATH", os.path.join(os.path.dirname(__file__), ".test_chroma"))
os.environ.setdefault("GEMINI_API_KEY", "")
os.environ.setdefault("CORS_ORIGINS", "http://localhost")


class FakeEmbedder:
    def encode(self, texts, convert_to_numpy=True, normalize_embeddings=True):
        return [[0.1, 0.2, 0.3] for _ in texts]


class FakeCollection:
    def __init__(self):
        self.items = []
        self.query_result = {"ids": [[]], "documents": [[]], "metadatas": [[]], "distances": [[]]}

    def count(self):
        return len(self.items)

    def query(self, **kwargs):
        return self.query_result

    def add(self, documents, embeddings, metadatas, ids):
        self.items.extend(zip(ids, documents, metadatas))

    def delete(self, where=None):
        if where and "conversation_id" in where:
            cid = where["conversation_id"]
            self.items = [item for item in self.items if item[2].get("conversation_id") != cid]
        else:
            self.items = []

    def reset_query(self):
        self.query_result = {"ids": [[]], "documents": [[]], "metadatas": [[]], "distances": [[]]}


class FakeChromaClient:
    def __init__(self, collection):
        self.collection = collection

    def delete_collection(self, name):
        self.collection.items.clear()

    def get_or_create_collection(self, name, metadata=None):
        return self.collection


_fake_collection = FakeCollection()
_fake_rag = types.ModuleType("rag_utils")
_fake_rag.load_embedder = lambda model_name="test": FakeEmbedder()
_fake_rag.init_chroma = lambda path: FakeChromaClient(_fake_collection)
_fake_rag.get_or_create_collection = lambda client, name: _fake_collection
_fake_rag.extract_text_from_base64_pdf = lambda value: "Extracted test PDF text"
_fake_rag.extract_text_from_plain_text = lambda value: (value or "").strip()
_fake_rag.extract_text_from_youtube = lambda url: ("Test transcript", "abcdefghijk")
_fake_rag.build_chunks = lambda text, title, source_type, source_id: [
    types.SimpleNamespace(content=text, title=title, idx=0, source_type=source_type, source_id=source_id)
] if text else []
_fake_rag.add_chunks_to_chroma = lambda collection, embedder, chunks, conversation_id=None: len(chunks)
_fake_rag.query_chroma = lambda collection, embedder, question, top_k=6, conversation_id=None: []
_fake_rag.strip_think_tags = lambda value: value
sys.modules["rag_utils"] = _fake_rag


@pytest.fixture
def api(monkeypatch):
    import app as app_module

    if not hasattr(app_module, "_test_real_run_llm"):
        app_module._test_real_run_llm = app_module.run_llm
    app_module.collection = _fake_collection
    app_module.collection.items.clear()
    app_module.collection.reset_query()
    app_module.embedder = FakeEmbedder()
    monkeypatch.setattr(app_module, "query_chroma", lambda *args, **kwargs: [])
    monkeypatch.setattr(app_module, "run_llm", lambda prompt, model_type="chat": "A test answer.")
    return app_module


@pytest.fixture
def client(api):
    api.app.config.update(TESTING=True)
    return api.app.test_client()
