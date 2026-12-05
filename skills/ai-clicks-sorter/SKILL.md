---
name: ai-clicks-sorter
description: Checks which pages AI answers (Google AI Overviews and AI Mode) actually send clicks to, from the Search Console Generative AI performance report export, and sorts every page into five groups with one thing to do for each - Named not clicked, Quoted and clicked, New-topic winners, Answered in full, Brand pages. Then opens the pages AI clicks most and the pages it shows but rarely clicks, compares what is on them, and gives the patterns as hypotheses with 5 things to do. Outputs a short summary, a table per group, report.html and report.md. Use when someone shares a Search Console AI report export, asks "which pages does AI send me clicks from", "AI Overview clicks", "AI Mode clicks in Search Console", "is AI stealing my clicks", "sort my pages by AI clicks", or wants to know what to do about pages that show in AI answers but don't get clicked.
---

# AI Clicks Sorter

Google's Search Console now shows clicks from AI Overviews and AI Mode. This skill takes that export and sorts the site's pages the way an SEO would: which pages AI answers name but nobody clicks, which ones AI quotes and sends clicks to, which topics AI rewards, which pages the answer makes redundant, and the brand pages. Each group gets one thing to do.

## Inputs (ask once, then go)

1. **Required: the Generative AI report export.** The zip Search Console downloads, the CSVs inside it, or the Excel download. Tell them how to get it:
   - In Search Console, under **Performance**, open the **Generative AI** performance report (Search). Direct link: https://search.google.com/search-console/performance/search-analytics/ai (pick the property if asked).
   - Set the date range. Google added clicks on 1 Dec 2026 and fills them in for past dates too (we checked one site back to May 2026), so "Last 3 months" works. If some days show impressions with no clicks, the script spots it.
   - Click **Export**, then Download CSV or Download Excel. The Pages tab holds the data the skill needs; the download includes every tab.
2. **Optional, asked for once: the normal Performance report export for the same dates.** Performance, Search results, Search type Web, the same date range, then Export. It adds each page's position and AI's share of its clicks, and it's what finds the "Quoted and clicked" pages. If they don't have it, carry on without it.
3. **Optional: the brand name**, to spot brand pages by URL.

Don't ask anything else. If they've already given you a file, start.

## Run it

```
python <skill>/scripts/sort_pages.py --ai <ai export> [--web <normal export>] [--brand "<name>"] --out ai-clicks-report
```

- `--ai` and `--web` each take a zip, a folder, one or more CSVs (Pages.csv plus Chart.csv and Filters.csv if they have them) or an .xlsx.
- It writes `report.html`, `report.md`, `pages.csv` and `summary.json` into `--out` and prints the summary.
- Standard library only. Excel needs `openpyxl`; if it isn't installed, ask for the CSV download instead.
- If the script stops with a message (the AI file has a Position column so it's really the normal report, or the normal export is filtered to Image or Video), pass the message on in plain words and ask for the right file.

## The five groups

All thresholds are relative to the site's own averages, so it works for a 20-page local business and a 1,000-page publisher. Pages under the impressions floor (0.1% of the site's AI impressions, at least 100) are left out so one click doesn't swing the result. The full rules are in `references/groups.md`.

| Group | What it is | Do |
|---|---|---|
| **Named, not clicked** | Service, location or product pages shown a lot (at least the median page's AI impressions) with an AI click rate below the site average | Being named is the win, so work on getting named: reviews, mentions, the same business details everywhere. Don't rewrite them for clicks. |
| **Quoted and clicked** | Articles where AI clicks are a big share of all their Google clicks (twice the site's share, at least 15%), often while ranking badly | Keep the concrete answer AI quotes (prices, steps) easy to lift, and add more of them. |
| **New-topic winners** | Articles with an AI click rate at least 3 times the site's article average (and at least 5 AI clicks) | Write more on those topics now, while few sources cover them. |
| **Answered in full** | Articles shown a lot with an AI click rate at half the article average or less | Stop writing basics. Add what an answer can't give: your examples, data and tools. |
| **Brand pages** | Home, about, careers, case studies, contact | People are already asking about you; keep them sharp. |

Everything else is listed under "The rest".

**Page types come from the URL** (/blog/ and similar = article; /services/, service words and place names = service or location; about, careers, case studies = brand). If one is wrong, the user tells you in one line ("/solutions/ pages are service pages") and you rerun with `--map "/solutions/*=service"`. Types: service, location, product, content, brand, home, other. `--map` can repeat.

**AI share of a page's clicks** = clicks in the AI report divided by clicks in the normal Performance report (Web) for the same page and dates. Google counts AI clicks in both, so this is a fair share. Never divide AI-report figures by normal-report figures any other way, and never work out an AI click rate from AI impressions and normal-report clicks.

## Reply in chat

Lead with the summary the script printed. It is written the way an SEO would say it:

> Service and location pages get 60% of your AI impressions but only 22% of your AI clicks. /seo-services/ gets 54 clicks from 136K AI impressions...

Then one line per group with its "do", anything under "Check this first", and where the report files are. Keep it short. Australian English, no em or en dashes. Offer to fix page types if any look wrong.

## Then find out why (open the pages)

The groups say which pages win and lose AI clicks. This step looks at the pages themselves to see what separates them. Do it after the reply above, unless the user only wanted the sort. If you can't open web pages here, say so, list the pages to open, and stop.

1. **Take the two lists the script printed:** "Most AI clicks" and "Shown a lot, rarely clicked" (also in summary.json under `compare`). Brand pages are already left out. If the script says the lists hold different page types, compare articles with articles and service pages with service pages. A blog post and a service page differ for reasons that have nothing to do with how they're written.
2. **Open each page** and note, for each, yes, no or NOT CHECKED:
   - Answer first: does the first paragraph answer the page's main question?
   - Question headings: are most H2s questions a person would ask?
   - Lists or tables that hold real information
   - Schema: read the JSON-LD in the page source. If your fetch tool strips scripts, write NOT CHECKED. Never guess.
   - A visible date, and whether it is in the last 12 months
   - A named author with a reason to trust them
   - Something the answer can only point to: a price, the site's own data, a tool, a download, a template, a recent change or a local detail
   - How fully the page covers its topic, in one line
   Write NOT CHECKED whenever a page won't load or the item isn't visible to you. A check you couldn't do is never a pass or a fail.
3. **Write the patterns as hypotheses.** For each one, say how many pages in each list have it ("7 of 10 top pages, 2 of 10 rarely clicked") and name the pages. These are patterns in up to 20 pages from one site, with no query data, so call them hypotheses, never findings. Leave out any item where most pages are NOT CHECKED.
4. **Finish with 5 things to do, in order.** Each one names the pages it applies to and the pattern behind it. Put protecting pages that already win AI clicks ahead of rewriting pages that don't.

The report also lists **AI beats the rest of Google**: pages whose AI click rate is above their click rate across all of Google. The all-Google rate already includes the AI clicks, so these pages get a better rate from AI answers than from normal results. Mention them in the reply when there are any. Don't recompute it by subtracting AI figures from normal-report figures.

## Checks the script does (say them when they fire)

- **Days with impressions but no clicks.** It reads the dates table (Chart.csv, or the Chart sheet in Excel). If more than 5% of AI impressions come from days with no AI clicks, it warns and gives the date to re-export from, because older pages are understated more than new ones. Over 20%, it doesn't sort at all (brand pages only): ask for a fresh export from that date and rerun.
- **No clicks at all, or impressions only.** The report's first version had impressions only. It says to export again, because Google added clicks on 1 Dec 2026.
- **Mismatched dates.** If the two exports cover different dates, or have different date settings, it doesn't work out AI share and says to re-export. Both set to the same date preset (say "Last 3 months") counts as matching even if the AI report's data starts later.
- **AI clicks above total clicks** for a page, which can only happen when the files don't match. Those pages are kept out of Quoted and clicked and out of the site's average share.
- **The 1,000-row export limit** on either file.
- #fragments, utm_ tags (AI answers often add ?utm_source=) and trailing slashes are merged into one page.

## What this can't tell you (always in the report)

- Google's report doesn't split AI Overviews from AI Mode.
- It has no queries or positions. Position comes from the normal Performance report, for all searches to that page.
- Clicks were added on 1 Dec 2026. Google fills them in for past dates, but if a property shows impressions with no clicks on some days, those days understate the page.
- Search Console exports stop at 1,000 rows.
- "New-topic winners" is a pattern in the numbers. Whether the topic is actually new is the user's call; ask if it isn't obvious.
