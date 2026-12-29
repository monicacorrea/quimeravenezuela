import csv
import json
from unittest.mock import patch

import pytest

import main


def test_preview(monkeypatch, capsys):
    config = json.loads((main.ROOT / "config/search_keywords.json").read_text(encoding="utf-8"))
    assert set(main.CATEGORIES) == {
        k for k, v in config.items() if isinstance(v, list) and k not in ("dream_keywords", "exclude_phrases")
    }
    for category in main.CATEGORIES:
        monkeypatch.setattr("sys.argv", ["main.py", "--category", category])
        with patch("main.requests.get") as get:
            main.main()
            get.assert_not_called()
        query = capsys.readouterr().out.strip()
        assert query.startswith('("soñé" OR "soñe")')
        assert all(f'"{term}"' in query for term in config[category])
        assert query.endswith("-is:retweet lang:es")


def test_missing_key(monkeypatch):
    monkeypatch.setattr("sys.argv", ["main.py", "--fetch"])
    monkeypatch.delenv("SOCIALDATA_API_KEY", raising=False)
    with patch("main.load_dotenv"), patch("main.requests.get") as get, pytest.raises(SystemExit):
        main.main()
    get.assert_not_called()


def run_fetch(tmp_path, payload, status=200):
    with patch("main.requests.get") as get:
        get.return_value.status_code = status
        get.return_value.json.return_value = payload
        result = main.collect("query", "geography", "test", "fake", tmp_path)
        get.assert_called_once()
        assert get.call_args.kwargs["headers"]["Authorization"] == "Bearer fake"
        return result


def test_save(tmp_path):
    post = dict(id_str="123", tweet_created_at="2026-01-01", text='Soñé,\n"Caracas"', lang="es")
    payload = {"tweets": [post, post]}
    count, path = run_fetch(tmp_path, payload)
    assert count == 1
    assert run_fetch(tmp_path, payload)[1] != path
    with path.open(encoding="utf-8", newline="") as stream:
        rows = list(csv.DictReader(stream))
    assert len(rows) == 1 and rows[0]["text"] == post["text"]
    assert "username" not in rows[0]


@pytest.mark.parametrize("payload,status", [({}, 200), ({"tweets": [{}]}, 200), ({}, 401), ({}, 429)])
def test_errors(tmp_path, payload, status):
    with pytest.raises(ValueError):
        run_fetch(tmp_path, payload, status)
    assert not list(tmp_path.iterdir())


def test_empty(tmp_path):
    assert run_fetch(tmp_path, {"tweets": []}) == (0, None)
    assert not list(tmp_path.iterdir())


def test_exclusions():
    terms = ["siempre soñé", "siempre soñe", "futbol"]
    assert main.excluded("¡SIEMPRE  soñé con eso!", terms)
    assert main.excluded("Siempre soñe", terms)
    assert main.excluded("Futbol.", terms)
    assert not main.excluded("Soñé que jugaba con futbolistas", terms)
    assert not main.excluded("Siempre soñemos", terms)
