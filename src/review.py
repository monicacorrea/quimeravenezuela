"""Offline evaluation of the Quimera review order. Never decides relevance."""
import csv
import hashlib
import json
import re
import unicodedata
from collections import Counter
from pathlib import Path

VERSION = "0.3.0"
REVIEW_FIELDS = ("strategy_version", "dictionary_sha256", "review_queue", "matched_exclusions",
                 "relevance", "publication_status")


def matches(text, phrases):
    body = " ".join(text.casefold().split())
    for phrase in phrases:
        term = " ".join(phrase.casefold().split())
        if term and re.search(r"(?<!\w)" + re.escape(term) + r"(?!\w)", body):
            yield phrase


def excluded(text, phrases):
    return next(matches(text, phrases), None) is not None


def review(text, category, config):
    visible = re.sub(r"https?://\S+|@\w+", " ", text, flags=re.I)
    visible = unicodedata.normalize("NFKC", visible).replace("\\n", " ")
    terms = [unicodedata.normalize("NFKC", term) for term in config[category]]
    priority = excluded(visible, ("soñé", "soñe")) and excluded(visible, terms)
    flags = list(matches(text, config.get("exclude_phrases", [])))
    snapshot = json.dumps(config, sort_keys=True, ensure_ascii=False).encode()
    return (VERSION, hashlib.sha256(snapshot).hexdigest(), "Priority" if priority else "Context review",
            " | ".join(flags), "Pending", "Excluded" if flags else "Pending")


def evaluate(path, config):
    counts = Counter()
    with path.open(encoding="utf-8-sig", newline="") as stream:
        for row in csv.DictReader(stream):
            label = row["relevance"]
            if label not in ("Relevant", "Not relevant"):
                raise ValueError("Only completed evaluations can be scored")
            _, _, queue, _, _, status = review(row["text"], row["search_category"], config)
            counts[queue, label] += 1
            if status == "Excluded":
                counts[status, label] += 1
    return counts


if __name__ == "__main__":
    root = Path(__file__).resolve().parents[1]
    config = json.loads((root / "config/search_keywords.json").read_text(encoding="utf-8"))
    for sample in ("0.1.0", "0.2.0_reviewed"):
        counts = evaluate(root / "data" / f"search_evaluation_v{sample}.csv", config)
        print(sample)
        for group in ("Priority", "Context review", "Excluded"):
            hits = counts[group, "Relevant"]
            print(f"{group}: {hits}/{hits + counts[group, 'Not relevant']} relevant")
