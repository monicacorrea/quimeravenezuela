import csv
from unittest.mock import patch

import pytest

import main
from src.review import review, REVIEW_FIELDS

CONFIG = {"geography": ["Caracas"], "exclude_phrases": ["el comandante"]}


@pytest.mark.parametrize("text,queue", [
    ("SOÑE con Caracas", "Priority"),
    ("Soñé con @Caracas", "Context review"),
    ("Soñé https://example.com/Caracas", "Context review"),
    ("Caracas", "Context review"),
    ("Soñé con CaracasX", "Context review"),
])
def test_signals(text, queue):
    result = dict(zip(REVIEW_FIELDS, review(text, "geography", CONFIG)))
    assert result["review_queue"] == queue
    assert result["publication_status"] == result["relevance"] == "Pending"


def test_research_separation(tmp_path):
    posts = [dict(id_str=str(i), tweet_created_at="2026-01-01", lang="es", text=text)
             for i, text in enumerate(["Soñé con el mar", "Soñé con el comandante en Caracas"])]
    with patch("main.requests.get") as get:
        get.return_value.status_code = 200
        get.return_value.json.return_value = {"tweets": posts}
        args = ("query", "geography", "test", "fake", tmp_path, CONFIG["exclude_phrases"])
        n, normal = main.collect(*args)
        assert n == 1
        with normal.open() as stream:
            assert [r["tweet_id"] for r in csv.DictReader(stream)] == ["0"]
        n, path = main.collect(*args, research_config=CONFIG)
        assert n == 2 and path.parent == tmp_path / "research"
        with path.open() as stream:
            first, second = csv.DictReader(stream)
        assert first["tweet_id"] == "1" and first["relevance"] == "Pending"
        assert first["publication_status"] == "Excluded"
        assert first["matched_exclusions"] == "el comandante"
        assert first["strategy_version"] == "0.3.0"
        assert len(first["dictionary_sha256"]) == 64
        assert second["review_queue"] == "Context review"
