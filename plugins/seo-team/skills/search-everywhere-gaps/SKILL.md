---
name: search-everywhere-gaps
description: Shows where the conversation for one buyer search intent actually happens (Google, AI answers, YouTube, Instagram, TikTok, Reddit, forums), who really shows up in each place with real names and URLs, whether a brand is there, the gap, one transparent Search Everywhere score out of 100 and the top 3 concrete fixes, as a short markdown report plus a clean report.html. Use when someone asks for "search everywhere", "social search gaps", "where does this conversation happen", "YouTube / Instagram / TikTok / Reddit gaps for a search intent", "who owns this search on YouTube", "should we make videos for this keyword", or wants to know which platforms a brand or category is missing for a query. Works with no paid keys.
---

# Search Everywhere Gaps

People search for the same thing in many places: Google, an AI answer, YouTube, TikTok, Instagram, Reddit, a forum. This skill takes ONE buyer intent and shows, place by place, who owns that conversation and where the brand is missing, then turns it into one score and three fixes.

## Inputs (ask once if missing, then go)

- **Brand**: name + website, plus its own YouTube, Instagram and TikTok handles if known. Or a **category** instead of a brand: run the same steps with every presence at 0, read the gap column as the open lanes, and leave the score out of your reply.
- **Intent**: one buyer search, in the words a buyer types ("best hiking boots for wide feet").
- **Market**: default Australia. Use the market's spelling and local communities.
- **What they can show on camera** (the intake, one question): what does the business sell, and what can it actually film? Products in hand, a shop or showroom, services on site, or online only. Save the answer as `brand.can_show`.
- **Their own channels** (Google position, follower counts) if they offer them. Anything they tell you that you can't see publicly is input, not a finding: say so on the report.

Tailor every fix to the intake answer. An online-only store gets a desk, flat-lay or unboxing brief, never an in-store filming brief. A service business films on site, not a product try-on.

## Hard rules

- Real data only. Every name and URL on the report comes from a result you saw in this run. Never fill a platform from memory.
- If a place can't be checked (blocked, CAPTCHA, login wall, junk results), mark it `couldnt_check`, say why, and leave it out of the score. Never guess.
- Never log in, never get around a CAPTCHA or consent wall, never use someone's browser session. One request per source, a short pause between them.
- Optional keys (`YOUTUBE_API_KEY`) are used if set, never required.
- Write in the market's English, no em or en dashes.

## Steps

Work in a fresh folder (such as `./search-everywhere/<brand-slug>/`). Keep a `transcript.md` of each step as you go.

**1. Run the collector** (YouTube is the one public source that reliably works from a script):

```
python <skill>/scripts/collect.py --intent "<intent>" --market AU \
  --brand "<name>" --domain <domain> --handles <ig/yt/tt handles> --out raw
```

It writes `raw/<platform>.json` and `raw/collect-log.txt`. It also tries Bing, DuckDuckGo and Reddit, and rejects anything blocked or unrelated (search engines often serve junk to scripts). Every place it marks "couldn't check" goes to step 2.

**2. Fill the gaps with Claude's own tools.** For each place, run the search below. Use `allowed_domains`: WebSearch ignores `site:` in the query.

| Place | How to check |
|---|---|
| Google results | WebSearch `<intent> <market name>`. This is a proxy for Google (Google blocks scripts), so label it that way. Record the top 10 in order. |
| AI answers | WebSearch the intent as a full buyer question ("What are the best ... and where can I buy them in Australia?"). Record which brands and stores the answer names and which sources it cites. Google AI Overview and ChatGPT need a browser or login: mark them not checked in the method line. |
| YouTube | `raw/youtube.json`. If blocked, WebSearch with `allowed_domains: ["youtube.com"]`. |
| Instagram | WebSearch `allowed_domains: ["instagram.com"]` with the intent's core words. Logged-out search isn't possible, so this shows accounts, not single reels. Say so. |
| TikTok | WebSearch `allowed_domains: ["tiktok.com"]`. Discover pages and TikTok Shop listings count as who shows up. |
| Reddit | `raw/reddit.json` if it worked. Claude's search can't read reddit.com, so if the script got a 403, Reddit is `couldnt_check`. |
| Forums | WebSearch `allowed_domains` set to the market's communities (AU: bushwalk.com, whirlpool.net.au, productreview.com.au, ozbargain.com.au, or the niche's own forum). |

**3. Check the brand's own presence.** Look for the brand's domain and handles in each place's results. If the user gave you facts you can't see publicly (their own Search Console rank, follower count), use them and note the source in the run notes. If a handle is unknown, search for it once; if nothing turns up, treat it as no account.

**4. Write `findings.json`** in the format in `references/data-format.md`: per place the status, weight, presence level, up to 5 real `who_shows_up` entries (name, URL, type, one short detail like views or age), and a one-line gap. Then the headline, a two-sentence summary and the top 3 fixes.

**5. Score and render**:

```
python <skill>/scripts/score.py findings.json
```

It prints the score line and writes `report.md` and `report.html` next to the JSON. Open the HTML and check it reads well at laptop width.

## The scoring rule (one rule, always the same)

Weights: how much of this intent's conversation happens in each place. Start from the intent type's row in `references/weights.md` (they add to 100). Only adjust in steps of 5 with a stated reason from this run's evidence.

Presence: how present the brand is in that place for this intent. Pick the highest level that's true:

| Level | Meaning |
|---|---|
| 100 | Brand owns a top-3 result (or is the first brand the AI answer names) |
| 60 | Brand owns a result in the top 10 (or is named anywhere in the AI answer) |
| 30 | Others feature the brand in the top 10 (a creator video, a thread, a list) |
| 15 | Brand has a page or account there, but nothing that shows up for this intent |
| 0 | Not there |

```
Search Everywhere score = sum(weight x presence) / sum(weight of the places actually checked)
gap points for a place  = weight x (100 - presence) / sum(checked weights)
```

Couldn't-check places are left out of both sums and listed under the score.

## Top 3 fixes

Aim them at the places with the most gap points. Each fix is one concrete asset, not advice:

- **Fit what they can show** (`brand.can_show`). Never brief a shoot they can't do.
- **Name it**: a working title, length and format ("An 8-minute YouTube video titled 'Best Hiking Boots for Wide Feet in Australia (2026): 5 Pairs Tried On In Store'").
- **Say what goes in it**, using what the winners do and what they all miss (local prices, local stock, a real try-on, a question nobody answers).
- **Because**: the evidence from this run ("every top 10 video is a creator or reviewer, none is a store, and Keen is in 3 of the 10 titles").
- Prefer one asset that feeds several places (a video cut into reels, a page that AI answers can cite).
- Forum or Reddit fixes: a named, disclosed reply where the community's rules allow. Never astroturf.
- Fix 1 is the "Make this next" asset. Give it an `opening_shot` (one sentence) and `show` (exactly three things to show on camera) in findings.json.

## Output

Both reports use the same order, so the next thing to make is the first thing the owner reads:

1. **Make this next**: fix 1's asset, its title, opening shot and the three things to show, plus what it's built around (`can_show`) and why it comes first.
2. **The score** with its formula and per-place bars.
3. **The platform table**: who shows up in each place, the brand's presence, the gap.
4. **Fixes 2 and 3.**
5. **How each place was checked.**

`report.md` and `report.html` (self-contained, no external assets, laptop-friendly) are both written by score.py in that order. In chat, lead with the video to make next (title and opening shot), then the score line, the biggest two gaps, fixes 2 and 3 in one line each, and which places couldn't be checked.

## Known limits (say them when relevant)

- Google results come from Claude's web index, not google.com.au itself, so positions are indicative.
- One AI engine is checked (Claude with web search). AI Overviews and ChatGPT answers vary by user and need a browser or login.
- Instagram and TikTok are seen through the public web index: accounts and pages, not the in-app search feed.
- Weights are a transparent starting judgement, not measured traffic shares.
