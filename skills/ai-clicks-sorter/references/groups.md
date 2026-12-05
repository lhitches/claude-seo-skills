# How the pages are sorted

Every number is relative to the site's own data. Nothing here is an industry benchmark.

## The averages

- **Site AI click rate** = all AI clicks / all AI impressions in the AI report.
- **Article AI click rate** = AI clicks / AI impressions across article pages (type content, plus "other" pages that match no pattern).
- **AI share of clicks** (only with the normal export) = a page's AI-report clicks / the same page's clicks in the normal Performance report, Search type Web, same dates. The site's share is the same sum across every page in both files. A page whose AI clicks come out above its Web clicks (only possible when the files don't match) is left out of the share, the site's share and Quoted and clicked.

## The floors

- **Impressions floor**: 0.1% of the site's AI impressions, at least 100 (change it with `--min-impressions`). Pages under it go in "too small to call".
- **"Shown a lot"**: at least the median AI impressions of the pages above the floor.
- **Minimum AI clicks**: 5, for New-topic winners and Quoted and clicked, so a single click can't make a winner.

If more than 20% of the AI impressions come from days before AI clicks were recorded, nothing is sorted except brand pages: the click rates would favour newer pages, so ask for a fresh export.

## The rules, in order

1. Home and brand pages (about, careers, jobs, team, case studies, our work, clients, testimonials, reviews, awards, press, contact, or the brand name in the URL) go to **Brand pages**.
2. Service, location and product pages: **Named, not clicked** if shown a lot and the AI click rate is below the site's. Otherwise "the rest".
3. Articles and other pages, first match wins:
   - **New-topic winners**: AI click rate at least 3 times the article rate, and at least 5 AI clicks.
   - **Quoted and clicked**: AI share of clicks at least twice the site's share and never under 15%, and at least 5 AI clicks. Needs the normal export.
   - **Answered in full**: shown a lot, and an AI click rate at half the article rate or less.
   - Otherwise "the rest".

## The pages to open

After the groups, the script lists pages for Claude to open and compare. Brand and home pages are left out of all three lists.

- **Most AI clicks**: the 10 pages above the floor with the most AI clicks.
- **Shown a lot, rarely clicked**: up to 10 other pages shown at least as often as the median page (the "shown a lot" cut) with an AI click rate below the site's, lowest first.
- **AI beats the rest of Google** (only with the normal export): pages with at least 5 AI clicks whose AI click rate is above their click rate in the normal report. The normal report already includes the AI clicks, so a page above it does better in AI answers than in normal results. Nothing is subtracted.

If the two lists hold mostly different page types, the script says so, and the comparison is done within each type.

## Page types from the URL

| Type | Matches |
|---|---|
| home | `/` |
| content | first folder is blog, news, articles, guides, resources, insights, learn, posts, knowledge, library, hub, tips, academy, wiki, glossary, faq and similar, or a /2026/ style date folder; or a long slug with question or guide words |
| brand | about, careers, jobs, team, case studies, our work, portfolio, clients, testimonials, reviews, awards, press, contact, results |
| location | a locations or areas folder, "near me", or a city, state or country in the slug |
| service | a services, solutions, pricing, plans or packages folder, or words like services, agency, consultant, company, specialist, repairs, quote in the slug |
| product | products, shop, store, collections or category folders |
| other | nothing matched (treated like an article for the averages) |

Fix any of these with `--map "PATTERN=TYPE"`, for example `--map "/solutions/*=service"` or `--map "/team-*=brand"`. A pattern without `*` matches anything starting with it.

## Why these groups

They come from Harry Sanders' read of StudioHawk's own report in Dec 2026: service and location pages got about 60% of AI impressions but 22% of AI clicks; a pricing post that averages position 31.7 got 29% of its clicks from AI; posts on newer topics (Claude SEO skills, Claude Code, claiming your business in ChatGPT) got a 1% to 2.2% AI click rate against 0.25% for the blog; the Search Console intro and indexing posts got 22 clicks from 37K AI impressions; careers got 5.5% and case studies 1.7%.
