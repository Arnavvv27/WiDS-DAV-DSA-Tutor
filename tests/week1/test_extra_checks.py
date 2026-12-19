"""Additional checks beyond the starter test suite."""
from types import SimpleNamespace
from unittest.mock import Mock
import pytest
from tutor import llm
from tutor.retrieval.bm25 import BM25
from tutor.retrieval.chunker import chunk_fixed_size
from tutor.rag import check_citations

def test_backoff_and_usage(monkeypatch):
    client = Mock()
    reply = SimpleNamespace(choices=[SimpleNamespace(message=SimpleNamespace(content=None))],
                            usage=SimpleNamespace(prompt_tokens=2, completion_tokens=0))
    client.chat.completions.create.side_effect = [TimeoutError(), TimeoutError(), reply]
    pauses = []
    monkeypatch.setattr(llm, "LOG", [])
    monkeypatch.setattr(llm, "get_client", lambda: client)
    monkeypatch.setattr(llm.time, "sleep", pauses.append)
    assert llm.chat([], model="offline") == ""
    assert pauses == [5, 10]
    assert llm.LOG[0]["prompt_tokens"] == 2

def test_invalid_overlap():
    with pytest.raises(ValueError):
        chunk_fixed_size("abc", size=2, overlap=2)

def test_empty_index_and_ties():
    assert BM25().fit([]).top_k(["unknown"]) == []
    assert BM25().fit([[], []]).top_k(["unknown"]) == [(0, 0), (1, 0)]

def test_first_and_last_source_bounds():
    assert check_citations("[s0] [ S 1 ] [S2] [s3]", 2)["invalid"] == [0, 3]
