"""Preview a Quimera search or collect one SocialData results page."""
import argparse
import csv
import json
import os
import re
from datetime import datetime, timezone
from dateutil.relativedelta import relativedelta
import tempfile
from pathlib import Path

from src.review import REVIEW_FIELDS, excluded, review

import requests
from dotenv import load_dotenv

ROOT = Path(__file__).resolve().parent
URL = "https://api.socialdata.tools/twitter/search"
CATEGORIES = (
    "national_identity",
    "geography",
    "gastronomy",
    "regional_identity",
    "colloquial_language",
    "cultural_references",
    "religion_and_traditions",
    "sports",
    "indigenous_references",
    "national_symbols",
    "local_businesses_and_institutions",
)
FIELDS = ("tweet_id", "created_at", "text", "language", "search_category", "dictionary_version")


def build_query(config, category, *, months=3, today=None):
    """Use UTC calendar dates. None explicitly requests historical results."""
    window = ""
    if months is not None:
        if months < 1:
            raise ValueError("Use a positive number of months or --historical")
        cutoff = (today or datetime.now(timezone.utc).date()) - relativedelta(months=months)
        window = f"since:{cutoff.isoformat()}_00:00:00_UTC "
    def group(terms):
        return "(" + " OR ".join(f'"{term}"' for term in terms) + ")"

    # Keep the two forms evaluated in the original notebook.
    dreams = [word for word in config["dream_keywords"] if word in ("soñé", "soñe")]
    if len(dreams) != 2 or not config[category]:
        raise ValueError("Missing pilot search terms")
    return f'{group(dreams)} {group(config[category])} {window}-is:retweet lang:{config["language"]}'


def collect(query, category, version, key, directory, exclusions=(), *, research_config=None):
    # Reuse the exact requested boundary even if the request crosses midnight.
    match = re.search(r"(?:^| )since:(\d{4}-\d{2}-\d{2})_00:00:00_UTC(?: |$)", query)
    cutoff = datetime.fromisoformat(match[1]).replace(tzinfo=timezone.utc) if match else None
    response = requests.get(
        URL, params={"query": query, "type": "Latest"},
        headers={"Authorization": f"Bearer {key}", "Accept": "application/json"},
        timeout=30, allow_redirects=False,
    )
    if response.status_code != 200:
        raise ValueError(f"SocialData returned HTTP {response.status_code}")
    payload = response.json()
    if not isinstance(payload, dict) or not isinstance(payload.get("tweets"), list):
        raise ValueError("Unexpected SocialData response")
    rows = {}
    for post in payload["tweets"]:
        if not isinstance(post, dict):
            raise ValueError("Invalid post")
        fields = (post.get("id_str"), post.get("tweet_created_at"),
                  post.get("full_text") or post.get("text"), post.get("lang"))
        if not all(isinstance(v, str) and v.strip() for v in fields):
            raise ValueError("Incomplete post. No file written.")
        if cutoff:
            try:
                posted = datetime.fromisoformat(fields[1].replace("Z", "+00:00"))
            except ValueError:
                raise ValueError("Invalid publication date. No file written.") from None
            if posted.tzinfo is None:
                raise ValueError("Missing publication timezone. No file written.")
            if posted < cutoff:
                continue
        extra = ()
        if research_config is not None:
            extra = review(fields[2], category, research_config)
        elif excluded(fields[2], exclusions):
            continue
        rows[fields[0]] = (*fields, category, version, *extra)
    if not rows:
        return 0, None
    research = research_config is not None
    if research:
        directory = directory / "research"
    directory.mkdir(exist_ok=True, parents=True)
    with tempfile.NamedTemporaryFile(mode="w", encoding="utf-8", newline="",
                                     dir=directory, prefix=category + "_",
                                     suffix=".csv", delete=False) as output:
        writer = csv.writer(output)
        writer.writerow(FIELDS + REVIEW_FIELDS if research else FIELDS)
        ordered = rows.values()
        if research:
            index = len(FIELDS) + REVIEW_FIELDS.index("review_queue")
            ordered = sorted(ordered, key=lambda row: row[index] != "Priority")
        writer.writerows(ordered)
    return len(rows), Path(output.name)


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--category", choices=CATEGORIES, default=CATEGORIES[0])
    parser.add_argument("--fetch", action="store_true", help="Make one potentially billable request")
    parser.add_argument("--research", action="store_true",
                        help="Keep flagged records in a separate review file. Requires --fetch for live collection.")
    dates = parser.add_mutually_exclusive_group()
    dates.add_argument("--months", type=int, default=3, help="Look back N calendar months (default 3)")
    dates.add_argument("--historical", action="store_true", help="Remove the lower date limit")
    args = parser.parse_args()
    try:
        config = json.loads((ROOT / "config/search_keywords.json").read_text(encoding="utf-8"))
        query = build_query(config, args.category, months=None if args.historical else args.months)
        if not args.fetch:
            print(query)
            return
        load_dotenv(ROOT / ".env")
        key = os.getenv("SOCIALDATA_API_KEY", "").strip()
        if not key:
            parser.error("Set SOCIALDATA_API_KEY before using --fetch")
        count, path = collect(
            query, args.category, config["version"], key, ROOT / "data",
            config.get("exclude_phrases", []), research_config=config if args.research else None,
        )
        print(f"Saved {count} unique posts to {path}" if path else "No posts retained after filtering.")
    except requests.RequestException:
        parser.error("SocialData request failed. Check connectivity and response format.")
    except (OSError, ValueError, KeyError) as error:
        parser.error(str(error))


if __name__ == "__main__":
    main()
