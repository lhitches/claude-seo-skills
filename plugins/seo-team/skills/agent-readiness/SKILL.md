---
name: agent-readiness
description: >
  Audit whether an AI assistant can retrieve, read and cite the answer on one web page, and what
  that costs it. Use when someone asks "can ChatGPT read my page", "why does AI get our pricing
  wrong", "why is AI citing a directory instead of us", "is this page AI friendly", "run an agent
  readiness check", or shares a pricing, integrations, security or docs URL and asks how well an
  assistant answers from it. Returns a 0 to 100 score across retrievability, machine readability,
  first-party sufficiency, token cost and time, the single point where the agent gives up, and a
  fix list ranked by points recovered per hour. Audits ONE page. Ask which page if unclear.
---

# Agent readiness

An assistant does not browse your page. It is given a task, fetches once, tries to lift one exact
fact, and cites whatever it used. A page can rank, look good and convert humans, and still fail,
because the fact is hard to reach, hard to parse, or simply absent. When that happens the assistant
reconstructs the answer from directories, comparison sites and forums, and you lose control of how
your own product is described.

This skill simulates that and tells you where it breaks.

## The rule that makes this work: measure, never infer

Every score rests on something fetched in this session. Not the URL, not the title, not the topic,
not memory of the site. Pages that obviously "have pricing" routinely do not once you read the raw
HTML, which is the entire point.

If the page cannot be fetched, that is the most important finding available. Report it. Do not
route around it.

## Fetch it twice, always

1. **Raw HTML**, before any script runs. This is what six of the twelve major assistants see.
2. **Rendered**, after JavaScript.

The difference between the two is the single most common cause of a page failing this audit. Say
explicitly whether the target fact appears in raw HTML, rendered only, or neither.

## Two gates

Check before scoring. Either one caps the verdict regardless of the total.

- **Reachability.** Can an unauthenticated, browser-header-free fetch retrieve the body? A 403,
  429, bot challenge, WAF block or login wall over the answer means the assistant never gets
  first-party data. Cap at "Not agent ready, blocked", score retrievability, mark the rest
  unverified, and lead with the block.
- **Answer presence.** Is the specific answer on this page in first-party form? "Contact sales",
  or an answer that lives on another URL, means the page structurally cannot be the source. Cap at
  "At risk" and name the third party that will answer instead.

## The five dimensions, 100 points

| Dimension | Points | What it measures |
|---|---|---|
| Retrievability | 25 | Can it be fetched at all |
| Machine readability | 25 | Can the fact be lifted once fetched |
| First-party sufficiency | 20 | Is the answer here, complete and current |
| Token cost | 15 | How much must be ingested to reach it |
| Time | 15 | How long retrieval takes |

Retrievability and machine readability carry the most weight because they are binary in practice:
a page that cannot be fetched or parsed scores zero on everything downstream regardless of how good
the content is. Token cost and time are the agent tax, and they decide whether an assistant keeps
coming back.

Anchors for each dimension are in `references/rubric.md`. Fetch commands, what to measure, and the
crawler list are in `references/method.md`. Read both before the first run.

## Workflow

1. Confirm the URL and the buyer question. One page, one question. If the user gives a domain, ask
   which page. If they give no question, infer it from the page type and say which you chose.
2. Fetch raw, fetch rendered, record status, headers, byte size and timing.
3. Fetch `robots.txt` and check the AI crawler list.
4. Run both gates.
5. Score the five dimensions against the anchors, quoting what you observed for each.
6. Name the single stopping point: the one reason an agent gives up on this page.
7. Write the fix list, ranked by points recovered per hour.
8. Close with the one-thing line.

## The example rule

Every fix ships with a before and after, written against the actual page. "Add structured data" is
not a recommendation, it is a category. If you cannot write the corrected passage, you do not
understand the fix well enough to prescribe it.

## Scoring discipline

- Default low. Most pages fail this, including good ones.
- Anything not tested this session scores 0 and is listed as unverified. Never "probably fine".
- A rendered-only answer scores 0 on the raw-HTML check regardless of how clean the rendered
  version looks.
- Do not soften a gate failure because the rest of the page is strong. The gate is the finding.

## Output

```
## Agent readiness: [URL]
**Buyer question tested:** [question]
**Score: [n]/100. [Agent ready | Mostly ready | At risk | Not agent ready]**
**Gates:** reachability [pass/fail], answer presence [pass/fail]
**Raw HTML carries the answer:** [yes / no, rendered only / no, absent]

| Dimension | Score | What I observed |
|---|---|---|
| Retrievability | n/25 | [status, robots, gates] |
| Machine readability | n/25 | [where the fact lives] |
| First-party sufficiency | n/20 | [complete? current? self-contained?] |
| Token cost | n/15 | [KB, approx tokens, fetches needed] |
| Time | n/15 | [TTFB, render pass, hops] |

### Where the agent gives up
[One paragraph. The single stopping point, and who answers instead.]

### Fix list
1. [Move]. Recovers ~n points, [effort].
   Before: [actual text from the page]
   After: [the rewritten version]

### If you fix one thing
[One sentence.]
```

## Evidence behind the weighting

The failure modes and the cost of a hard-to-reach page come from a benchmark of 1,500 agent runs
across 100 B2B products: pricing answers were fully first-party only 79% of the time against 92 to
93% for integrations and security, and the spread between a cheap run and an expensive one was 4.4x
cost, 4.7x tokens and 2.0x time. The raw-HTML emphasis comes from a June 2026 test of twelve
assistants in which ChatGPT, Claude, Gemini, Perplexity, Meta AI and Copilot ran no JavaScript at
all. Full citations in `references/rubric.md`.
