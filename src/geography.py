"""Offline geography review queues. No network calls or automatic exclusions."""
import csv
import json
import re
import unicodedata
from collections import Counter
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]


def normalize(text):
    text = re.sub(r"https?://\S+|@\w+", " ", text, flags=re.I)
    text = text.replace(r"\n", " ")
    return "".join(c for c in unicodedata.normalize("NFD", text.casefold())
                   if not unicodedata.combining(c))


def queue(text, terms):
    body = normalize(text)
    matches = {normalize(term) for term in terms
               if re.search(r"\b" + re.escape(normalize(term)) + r"\b", body)}
    if not matches:
        return "No visible term"
    if matches & {"caracas", "maracaibo"}:
        return "Priority"
    if "margarita" in matches and re.search(
            r"\b(?:viaje a|viajar a|isla de|isla)\s+margarita\b", body):
        return "Priority"
    return "Check context"


def main():
    config = json.loads((ROOT / "config/search_keywords.json").read_text(encoding="utf-8"))
    counts = Counter()
    with (ROOT / "data/search_evaluation_v0.1.0.csv").open(encoding="utf-8", newline="") as stream:
        for row in csv.DictReader(stream):
            group = queue(row["text"], config["geography"])
            if row["search_category"] != "geography":
                if group != "Priority":
                    continue
                group = "Priority outside geography"
            label = row["relevance"]
            if label not in ("Relevant", "Not relevant"):
                raise ValueError("Unexpected relevance label")
            counts[group, label] += 1
    for group in ("Priority", "Check context", "No visible term", "Priority outside geography"):
        hits = counts[group, "Relevant"]
        print(f"{group}: {hits}/{hits + counts[group, 'Not relevant']} labeled relevant")


if __name__ == "__main__":
    main()
