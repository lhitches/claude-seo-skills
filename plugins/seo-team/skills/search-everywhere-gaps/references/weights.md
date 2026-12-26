# Default weights

A weight is how much of this intent's conversation happens in that place. Each row adds to 100. Pick the row that matches the intent, then only adjust if the evidence you collected clearly says otherwise (say, YouTube's top 10 for this intent has several videos over 100k views, or a site: search finds no TikTok content at all). Move 5 points at a time, keep the total at 100, and write the reason in `weight_basis`.

| Intent type | Typical search | Google | AI answers | YouTube | Reddit | Instagram | TikTok | Forums |
|---|---|---|---|---|---|---|---|---|
| Product research (best X for Y) | best hiking boots for wide feet | 25 | 15 | 20 | 12 | 8 | 10 | 10 |
| How-to / fix it | how to waterproof leather boots | 20 | 15 | 30 | 10 | 5 | 10 | 10 |
| Local service | best physio in Fitzroy | 35 | 15 | 5 | 10 | 10 | 5 | 20 |
| Visual / style / inspiration | small bathroom tile ideas | 15 | 10 | 15 | 5 | 30 | 20 | 5 |
| B2B / software / considered buy | best CRM for a 10 person agency | 25 | 25 | 15 | 15 | 2 | 3 | 15 |
| Comparison (X vs Y) | Garmin vs Coros for trail running | 20 | 15 | 25 | 20 | 5 | 5 | 10 |

"Forums" means the market's real communities: in Australia Whirlpool, Bushwalk, ProductReview, OzBargain and niche forums; in the UK Mumsnet, Pistonheads and niche forums. Facebook groups need a login, so they are never checked.

## Why these numbers

They are a starting judgement, not measured traffic shares. Public tools can't see platform search volumes without paid keys, so the skill is transparent instead: the weights sit on the report, and anyone can change them and rerun `score.py`. If a user has better data (their own analytics, a keyword tool, YouTube search volume), use it and say so in `weight_basis`.
