import csv
from datetime import date
from unittest.mock import patch

import pytest

import main

CONFIG = {"dream_keywords": ["soñé", "soñe"], "geography": ["Caracas"], "language": "es"}


@pytest.mark.parametrize("today, expected", [
    ("2026-12-29", "2026-09-29"), ("2026-01-31", "2025-10-31"),
    ("2024-05-31", "2024-02-29"), ("2025-05-31", "2025-02-28"),
])
def test_calendar_window(today, expected):
    query = main.build_query(CONFIG, "geography", today=date.fromisoformat(today))
    assert f"since:{expected}_00:00:00_UTC " in query


def test_options():
    assert "since:" not in main.build_query(CONFIG, "geography", months=None)
    assert "since:2026-11-29" in main.build_query(CONFIG, "geography", months=1, today=date(2026, 12, 29))
    with pytest.raises(ValueError):
        main.build_query(CONFIG, "geography", months=0)


@pytest.mark.parametrize("research", [None, CONFIG])
def test_api_and_csv_boundary(tmp_path, research):
    query = main.build_query(CONFIG, "geography", today=date(2026, 12, 29))
    times = ["2026-09-28T23:59:59Z", "2026-09-29T00:00:00.000Z",
             "2026-09-29T01:00:00+02:00", "2026-09-28T21:00:00-04:00"]
    posts = [dict(id_str=str(i), tweet_created_at=t, text="Soñé con Caracas", lang="es")
             for i, t in enumerate(times)]
    with patch("main.requests.get") as get:
        get.return_value.status_code = 200
        get.return_value.json.return_value = {"tweets": posts}
        n, path = main.collect(query, "geography", "test", "fake", tmp_path, research_config=research)
        assert get.call_args.kwargs["params"]["query"] == query
        assert n == 2
        with path.open() as stream:
            assert {row["tweet_id"] for row in csv.DictReader(stream)} == {"1", "3"}
