---
name: dead-page-audit
description: Find the dead weight a site picked up while scaling content (often with AI) - pages competing for the same keyword, pages splitting one search intent, outdated pages, thin or repetitive pages, and pages with no search presence - and turn it into a fix list (merge, 301, refresh, expand, cut). Use when someone says their traffic or AI visibility dropped after publishing a lot of content, asks for a content audit, cannibalisation check, content pruning or "dead pages", or before publishing a new batch of articles.
---

# Dead-page audit

Before you publish another 100 pages, audit the ones you already have. Sites that scaled content fast
usually carry four kinds of dead weight, and Google judges the site on all of it:

1. **Same keyword**: two or more of your pages each taking a real share of impressions for one query.
2. **Same intent**: two pages whose search queries overlap heavily. One topic, split across pages.
3. **Outdated**: a past year in the title, H1 or URL, or a page not touched in 18 months.
4. **Thin or repeated**: under 300 words, or a title that is near-identical to another page's.

Plus pages with **no search presence**: in the crawl, zero impressions in the window.

## Step 1: get the data (ask the user for these)

- **Search Console, query x page, 90 days or more** (`query, page, clicks, impressions`). The Search
  Console UI stops at 1,000 rows, so for anything but a small site pull it from the API or Looker Studio.
- **Search Console, page level, same window** (`page, clicks, impressions`). Needed because the
  query x page export drops anonymised queries: a page can be missing from it and still get impressions.
- **A crawl** (optional but recommended): Screaming Frog "Internal: HTML" CSV works as is
  (`Address, Title 1, H1-1, Word Count, Last Modified`).
- **Backlinks by URL** (optional): Ahrefs, Semrush or similar. Used before anything is cut.

If they only have the UI export, run it anyway and say the results cover their top 1,000 rows only.

## Step 2: run the script

```bash
python3 scripts/deadpage_audit.py --gsc query_page.csv --gsc-pages pages.csv --pages crawl.csv \
  --exclude '/tag/|/category/|/author/' --out audit/
```

Exclude anything that is not meant to rank (tag, category, author, internal tool pages). Options:
`--thin 300` word floor, `--year` the current year, `--min-imp 20` ignores tiny queries.

It writes `audit/deadpage_summary.md` (counts and the top same-keyword queries and same-intent pairs) and
`audit/deadpage_actions.csv` (every flagged page with its clicks, impressions, flags and a suggested
action). It never changes anything on the site.

## Step 3: check the findings, do not just forward them

The script finds candidates. You decide. For the top 10 to 20:

- **Same keyword / same intent**: open both pages. Are they really answering the same question? If yes,
  keep the one with more clicks (the script marks it), move anything useful from the other into it, then
  301 the weaker URL to it. If they serve different intents that Google is mixing up, sharpen the titles
  and first paragraphs instead of merging.
- **Outdated** with impressions: refresh it (facts, dates, examples), keep the URL.
- **Thin**: expand it if the topic deserves a page, or merge it into the parent page. A glossary of short
  definitions is a pattern Google now discounts; merging terms into one strong page usually beats keeping
  a hundred thin ones.
- **No search presence**: check backlinks and internal links before cutting. Pages with links get a 301
  to the closest page on the same topic. Never redirect to the homepage: mass homepage redirects are
  treated as soft 404s.

## Step 4: hand back a fix list

One table, in this order: merges (largest impression split first), refreshes, expansions, cuts. For each
row: the URL, what to do, where it goes (for merges and 301s), and the reason in one line. Then:

- Do the merges and redirects in one batch, update internal links and the sitemap so nothing points at a
  redirect, and note the date.
- Watch Search Console's Page indexing report and the merged pages' clicks for four to six weeks.
- Hold new publishing on the affected topics until the merges are done.

## Notes

- Thresholds are starting points: a query counts as split when two pages each hold at least 15% of its
  impressions; pages count as one intent at 25% weighted query overlap with 5+ shared queries.
- Results are only as complete as the export. Say which window and which rows were used.
- Made by Lawrence Hitches (lawrencehitches.com). Run on his own site first: it found 58 pages sharing a
  keyword with another of his pages and 142 pages with no impressions in 90 days.
