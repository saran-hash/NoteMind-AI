"""Unit tests for deterministic helpers in backend/rag_utils.py."""
import importlib.util
import os
import sys
import types

import pytest


class FakeArray(list):
    def tolist(self):
        return list(self)


@pytest.fixture
def rag_module(monkeypatch):
    # Stub optional/heavy integrations: these tests exercise local pure-Python
    # processing and vector-query orchestration, not external services.
    chromadb = types.ModuleType("chromadb")
    chromadb.PersistentClient = lambda *args, **kwargs: None
    chromadb_config = types.ModuleType("chromadb.config")
    chromadb_config.Settings = lambda **kwargs: None
    chromadb.config = chromadb_config

    pypdf = types.ModuleType("pypdf")
    pypdf.PdfReader = lambda *args, **kwargs: None

    youtube = types.ModuleType("youtube_transcript_api")
    class NoTranscriptFound(Exception):
        pass
    class TranscriptsDisabled(Exception):
        pass
    class FakeTranscriptApi:
        @staticmethod
        def get_transcript(*args, **kwargs):
            return []
    youtube.YouTubeTranscriptApi = FakeTranscriptApi
    youtube.NoTranscriptFound = NoTranscriptFound
    youtube.TranscriptsDisabled = TranscriptsDisabled

    tqdm_module = types.ModuleType("tqdm")
    tqdm_module.tqdm = lambda values, *args, **kwargs: values

    for name, module in {
        "chromadb": chromadb,
        "chromadb.config": chromadb_config,
        "pypdf": pypdf,
        "youtube_transcript_api": youtube,
        "tqdm": tqdm_module,
    }.items():
        monkeypatch.setitem(sys.modules, name, module)

    source = os.path.abspath(os.path.join(os.path.dirname(__file__), "..", "backend", "rag_utils.py"))
    spec = importlib.util.spec_from_file_location("rag_utils_test_subject", source)
    module = importlib.util.module_from_spec(spec)
    monkeypatch.setitem(sys.modules, spec.name, module)
    spec.loader.exec_module(module)
    return module


def test_normalize_plain_text(rag_module):
    assert rag_module.extract_text_from_plain_text("  hello   world\x00\n\n\nnext ") == "hello world\n\nnext"


@pytest.mark.parametrize(("url", "expected"), [
    ("abcdefghijk", "abcdefghijk"),
    ("https://youtu.be/abcdefghijk", "abcdefghijk"),
    ("https://www.youtube.com/watch?v=abcdefghijk&t=20", "abcdefghijk"),
    ("https://www.youtube.com/shorts/abcdefghijk", "abcdefghijk"),
    ("https://www.youtube.com/embed/abcdefghijk", "abcdefghijk"),
])
def test_extract_youtube_video_id(rag_module, url, expected):
    assert rag_module.youtube_id_from_url(url) == expected


@pytest.mark.parametrize("url", ["", "https://example.com/not-a-video"])
def test_reject_invalid_youtube_url(rag_module, url):
    with pytest.raises(ValueError):
        rag_module.youtube_id_from_url(url)


def test_chunk_text_returns_empty_for_empty_input(rag_module):
    assert rag_module.chunk_text("") == []


def test_chunk_text_splits_long_text_and_keeps_content(rag_module):
    text = ("First paragraph. " * 400) + "\n\n" + ("Second paragraph. " * 400)
    chunks = rag_module.chunk_text(text, target_tokens=100, overlap_tokens=10)
    assert len(chunks) >= 2
    assert all(chunk.strip() for chunk in chunks)
    assert "First paragraph." in " ".join(chunks)
    assert "Second paragraph." in " ".join(chunks)


def test_build_chunks_assigns_sequential_indexes(rag_module):
    chunks = rag_module.build_chunks("one\n\ntwo", "Notes", "text", "notes-id")
    assert len(chunks) == 1
    assert chunks[0].title == "Notes"
    assert chunks[0].source_type == "text"
    assert chunks[0].source_id == "notes-id"
    assert chunks[0].idx == 0


def test_add_chunks_to_chroma_embeds_and_stores_metadata(rag_module):
    chunk = rag_module.Chunk("content", "title", 0, "text", "source")
    class Embedder:
        def embed(self, texts, **kwargs):
            assert texts == ["content"]
            return iter([FakeArray([0.1, 0.2, 0.3])])
    class Collection:
        def add(self, **kwargs):
            self.kwargs = kwargs
    collection = Collection()
    count = rag_module.add_chunks_to_chroma(collection, Embedder(), [chunk], conversation_id="conv-1")
    assert count == 1
    assert collection.kwargs["metadatas"][0]["conversation_id"] == "conv-1"
    assert collection.kwargs["documents"] == ["content"]


def test_add_empty_chunks_does_not_call_embedder(rag_module):
    class Embedder:
        def embed(self, *args, **kwargs):
            raise AssertionError("should not embed an empty list")
    assert rag_module.add_chunks_to_chroma(object(), Embedder(), []) == 0


def test_query_chroma_applies_conversation_filter(rag_module):
    class Embedder:
        def embed(self, *args, **kwargs):
            return iter([FakeArray([0.1, 0.2])])
    class Collection:
        def count(self):
            return 1
        def query(self, **kwargs):
            assert kwargs["where"] == {"conversation_id": "private-conv"}
            return {
                "ids": [["id-1"]],
                "documents": [["secret note"]],
                "metadatas": [[{"conversation_id": "private-conv"}]],
                "distances": [[0.1]],
            }
    hits = rag_module.query_chroma(Collection(), Embedder(), "question", conversation_id="private-conv")
    assert hits[0]["content"] == "secret note"


def test_query_chroma_does_not_retry_without_filter(rag_module):
    class Embedder:
        def embed(self, texts, **kwargs):
            assert texts == ["Represent this sentence for searching relevant passages: question"]
            return iter([FakeArray([0.1, 0.2])])
    class Collection:
        def count(self):
            return 2
        def query(self, **kwargs):
            assert kwargs.get("where") == {"conversation_id": "private-conv"}
            raise RuntimeError("filter failed")
    with pytest.raises(RuntimeError):
        rag_module.query_chroma(Collection(), Embedder(), "question", conversation_id="private-conv")


def test_query_chroma_merges_conversation_ids_and_deduplicates(rag_module):
    class Embedder:
        def embed(self, texts, **kwargs):
            assert texts == ["Represent this sentence for searching relevant passages: question"]
            return iter([FakeArray([0.1, 0.2])])
    class Collection:
        def count(self):
            return 3
        def query(self, **kwargs):
            cid = kwargs["where"]["conversation_id"]
            if cid == "one":
                return {"ids": [["same", "first"]], "documents": [["same doc", "first doc"]],
                        "metadatas": [[{"conversation_id": cid}, {"conversation_id": cid}]], "distances": [[0.2, 0.3]]}
            return {"ids": [["same", "second"]], "documents": [["same doc", "second doc"]],
                    "metadatas": [[{"conversation_id": cid}, {"conversation_id": cid}]], "distances": [[0.1, 0.4]]}
    hits = rag_module.query_chroma(Collection(), Embedder(), "question", top_k=3, conversation_id=["one", "two"])
    assert [hit["id"] for hit in hits] == ["same", "first", "second"]
    assert hits[0]["distance"] == 0.1


def test_strip_think_tags_and_markdown(rag_module):
    assert rag_module.strip_think_tags("<think>hidden</think>**Visible answer**") == "Visible answer"



def test_load_embedder_uses_fastembed(rag_module, monkeypatch):
    class FakeTextEmbedding:
        def __init__(self, model_name, threads):
            self.model_name = model_name
            self.threads = threads

    package = types.ModuleType("fastembed")
    package.TextEmbedding = FakeTextEmbedding
    monkeypatch.setitem(sys.modules, "fastembed", package)

    embedder = rag_module.load_embedder("test/model")
    assert isinstance(embedder, FakeTextEmbedding)
    assert embedder.model_name == "test/model"
    assert embedder.threads == 1


def test_load_embedder_raises_when_fastembed_is_missing(rag_module, monkeypatch):
    monkeypatch.delitem(sys.modules, "fastembed", raising=False)
    original_import = __import__

    def fail_fastembed_import(name, *args, **kwargs):
        if name == "fastembed":
            raise ImportError("not installed")
        return original_import(name, *args, **kwargs)

    monkeypatch.setattr("builtins.__import__", fail_fastembed_import)
    with pytest.raises(RuntimeError, match="fastembed is required"):
        rag_module.load_embedder("missing/model")
