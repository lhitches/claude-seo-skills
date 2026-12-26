# Scoring anchors

Score each item 0, 1 or 2 against the anchor, then weight to the dimension total. Untested scores 0
and is listed as unverified.

## Retrievability, 25 points

| Item | 0 | 1 | 2 |
|---|---|---|---|
| Plain fetch | Blocked, challenged or 4xx | 200 only with browser headers | 200 to a bare fetch |
| robots.txt | Major AI crawlers disallowed | Some allowed, some blocked without reason | All allowed deliberately |
| Gates over the answer | Login or paywall | Cookie or interstitial that delays it | Nothing between fetch and fact |
| Canonical | Conflicting or self-referencing wrongly | Present but points oddly | Clean and correct |
| HTTP 499 in logs | Present on this page | Present on the site | None |

## Machine readability, 25 points

| Item | 0 | 1 | 2 |
|---|---|---|---|
| Answer in raw HTML | Absent from raw HTML | Partial or fragmented | Present as plain text |
| Format | Image, PDF, canvas or calculator only | Text but unstructured | Text plus table or structured data |
| Interaction required | Behind a modal or calculator | Behind a tab or accordion | In the document flow |
| Headings | Internal labels | Topic labels | Literal buyer questions |
| Consistency | Three numbers that disagree | Two, one clearly current | One unambiguous statement |

## First-party sufficiency, 20 points

| Item | 0 | 1 | 2 |
|---|---|---|---|
| Present | "Contact sales" or absent | Partial, one tier only | The actual answer, stated |
| Complete | A fragment | Most tiers or cases | All tiers, limits and exceptions |
| Current | Undated and stale | Dated but old | Current, legacy marked as legacy |
| Self-contained | Assembled across pages | Two pages | One page holds it |

## Token cost, 15 points

| Item | 0 | 1 | 2 |
|---|---|---|---|
| Answer position | Bottom third | Middle | First 30% |
| Content to boilerplate | Boilerplate dominates | Roughly even | Content dominates |
| Fetches to reach it | Three or more | Two | One |

## Time, 15 points

| Item | 0 | 1 | 2 |
|---|---|---|---|
| Time to first byte | Over 1s | 0.5s to 1s | Under 0.5s |
| Render pass needed | Required | Partial hydration | None |
| Redirect hops | Two or more | One | None |

## Bands

| Score | Verdict |
|---|---|
| 85 to 100 | Agent ready |
| 65 to 84 | Mostly ready |
| 40 to 64 | At risk |
| Under 40 | Not agent ready |

Gate failures cap the verdict: reachability caps at "Not agent ready, blocked", answer presence
caps at "At risk".

## Sources

- **Failure modes, the 79% pricing first-party rate against 92 to 93% for integrations and
  security, and the 4.4x cost / 4.7x token / 2.0x time spread:** benchmark of 1,500 Claude Sonnet
  agent runs across 100 B2B products, Growth Memo with Siteline.
- **JavaScript rendering across twelve assistants, June 2026:** ChatGPT, Claude, Gemini,
  Perplexity, Meta AI and Copilot execute no JavaScript. DeepSeek, ERNIE, Qwen, Kimi and Mistral
  render. Grok executes but ignores the result. Andre Alpar, presented at Search SEOul 2026,
  published on Search Engine Land.
- **HTTP 499 as a real-time fetch failure:** Mike King, iPullRank. 499 is an nginx status adopted
  by most CDNs, meaning the client disconnected before the response completed.
- **44% of AI citations from the first 30% of a page, 10 to 20% band reading hardest:** Growth Memo
  and Gauge, 1.2 million search results and 18,012 verified citations.
- **Citation rot, 64 of 365 cited URLs dead or redirected, taking 203 citations with them:** Growth
  Memo analysis of the Gauge cited-URL dataset.

Every figure carries a date and a source because an undated statistic ages into a liability. Check
for a newer measurement before putting any of these in a client deliverable.
