# Geography search review | Pilot v0.1.0

**Decision:** Keep the existing SocialData query for now. Test a review order offline before changing which posts are collected. A place name alone cannot establish whether a post describes a dream about Venezuela.

## Review of all 20 geography results

| Visible term | Relevant | Other | Interpretation |
| --- | ---: | ---: | --- |
| Caracas | 4 | 0 | Strong signal in this sample |
| Maracaibo | 1 | 0 | Only one example |
| Margarita | 1 | 1 | Travel destination versus show title |
| Valencia | 0 | 3 | City ambiguous or context points elsewhere |
| Mérida | 0 | 2 | Shared place name |
| Amazonas | 0 | 2 | Regional reference without clear Venezuelan context |
| Ávila | 0 | 2 | Building name or surname |
| No visible dictionary term | 0 | 4 | Search match cannot be explained from cleaned text alone |
| **Total** | **6** | **14** | **30% retrieval precision** |

Human labels were retained. Matching ignores case and accents and removes links and account mentions. A missing term does not establish why the provider returned a result.

## Candidate review order

Run `python src/geography.py` from the repository root with the local evaluation CSV. The script prints aggregate counts only. Running it leaves the search code, dictionary and data unchanged.

1. Review Caracas and Maracaibo first, along with Margarita in the phrases “viaje a Margarita”, “viajar a Margarita”, “isla de Margarita” or “isla Margarita”.
2. Check the context of other visible dictionary terms. Look for independent evidence of a Venezuelan location and a dream during sleep.
3. Inspect the remaining records for missing context. Preserve uncertain cases for human review.

The first group contained all six relevant records and no other records. A rule limited to Caracas and Maracaibo would have missed one of six. The other groups contained ten and four records respectively. Nothing was discarded.

**Limitations.** The same 20 records informed the rule and its evaluation. Across the other 60 records, three met the priority rule and only two were labeled relevant. This cross-check illustrates a false positive, not an independent validation. The rule cannot establish search recall or reduce API charges.

## Next evaluation

I’ll set the rule before looking at a fresh sample and hide the priority labels while I review each post. Then I’ll compare the share of relevant posts in the first queue with the share in the full sample. I’ll count the stories I would have missed by place before deciding whether to narrow the search.
