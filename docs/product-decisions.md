# Product decisions

## Keep the review process small

I keep the date and source link in my private spreadsheet for my own reference. Only the text and the author’s name go into my Canva designs. I’ll reconsider a database if managing CSV files starts causing errors.

## Reuse a single search provider

I switched from Tweepy to SocialData and reused the query format I had tested with Requests. I made preview the default so I can check the terms before spending credits.

## Prioritize without discarding evidence

In a retrospective test, editorial exclusions would have removed 7 of the first 50 relevant results. A separate research mode keeps flagged records for evaluation. In the working sheet, relevance can supply a default approval status. I still check the original and decide what to share.

## Favor recent publication dates

On 29 December 2026, a three-month window would have kept 113 of the first 215 results, including 29 of 58 relevant results. This trade-off favors recent context while preserving historical search on demand.

## Measure repeated work separately from API cost

The third round yielded 17 unseen records from 86 hits. Matching IDs after collection prevents repeated review. It cannot reverse charges for data already retrieved. The next comparison should measure the cost per new relevant story under each strategy.
