# How Quimera evaluates searches

## Collection

Each query combines “soñé” or “soñe” with one category and Spanish language filtering. The program requests the latest page. By default it sends an inclusive lower bound at midnight UTC three calendar months before the search date, then checks returned timestamps. The cutoff uses the last available day for shorter months. Publication dates cannot establish when a dream occurred.

My script applies my exclusion list after retrieval in standard mode. Matching ignores case and repeated whitespace, respects word boundaries and distinguishes accents. Research mode retains those matches with a flag. Keep the dictionary snapshot with each evaluation. The research CSV records its fingerprint as well as a strategy version.

## Human review

I decide whether a post describes a dream during sleep with a clear connection to Venezuela. Aspirations and metaphors fall outside the research question. I mark a post Unclear when I need more context. Neither language nor a place name establishes a person's nationality.

Research mode prioritizes posts with both a dream form and a term from the queried category in the visible text after removing mentions and URLs. The second queue preserves less explicit cases. For a fresh evaluation, mix the order and conceal the suggested queue. Source verification, sensitivity and attribution remain editorial decisions.

## Denominators and limits

- The first two rounds produced 215 search hits across 11 categories and 211 distinct IDs. Repeated hits counted toward the categories that found them.
- On 29 December 2026 the cutoff was 29 September. Ten of 11 searches succeeded. National symbols returned zero. Institutions returned HTTP 422, so its result count is unknown.
- Of 86 hits, 69 repeated previously evaluated IDs. The 17 new records brought the total to 232 review rows and 228 distinct IDs. One case remained unclear.
- The priority queue contained two relevant, eight irrelevant and one unclear result. All six context results were irrelevant. Two confirmed positives are too few to establish performance on future samples.
- Precision equals relevant divided by relevant plus irrelevant. I classified every post myself. No one independently checked my labels. The results cannot measure how many dreams the search missed across X or represent the Venezuelan population.

## Reproducibility

The public tests use synthetic examples. The optional commands `python -m src.review` and `python -m src.geography` require private evaluation files under `data/`. They use the working dictionary, so results can change as terms evolve. The aggregate figures in the README describe the original rounds.
