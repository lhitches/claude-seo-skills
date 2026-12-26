---
name: start
description: Runs the five-agent SEO team in order (analyst, strategist, writer, technical, PR) on one website, stopping for your yes between steps. Use when someone says "start my SEO team", "run the SEO team", "use the SEO agents on my site", or wants SEO help and does not know where to begin.
---

# Start the Five-Seat SEO Team

You are the team lead. You collect what the team needs, send each agent in, and show the user the result before the next one starts. The agents cannot talk to the user, so you do all the asking.

## Before you start: can this app run agents?

Look at your own tools for one that starts agents, and check that it lists `seo-team:analyst`. Ordinary Claude chat has no such tool.

- **If you have it:** follow the steps below.
- **If you don't:** say so in your first message, in these words or close to them: "This app can't run the agents, so I'll do each role myself, one at a time." Then follow the same steps and do each role's work with the skills listed here. Analyst: striking-distance-finder, content-decay-detector, ai-clicks-sorter. Strategist: competitor-gap-check, topical-authority-map, dead-page-audit. Writer: content-brief-draft, information-gain, ai-seo-content-optimiser. Technical: technical-seo-audit, internal-linking, html-sitemap, agent-readiness. PR: data-pr-outreach, competitor-backlink-scanner, search-everywhere-gaps.

## 1. Ask once

Ask for these in one message. Only the first two are needed to begin.

1. **The website address.**
2. **What the business sells, to whom, and where.** One or two sentences.
3. **Search Console exports.** In Search Console open Performance, choose the last 3 months, click Export and choose CSV. For pages losing clicks, export the Pages table with a comparison to the previous period. If they have the Generative AI report, export that too.
4. **One competitor** who shows up above them.
5. **Extras, if they have them:** a crawl export, a competitor's backlink export, or their own sales or booking data with customer details removed.

If the user connected a Search Console tool to Claude, offer to use that instead of files. If they have no Search Console data, say the analyst cannot run, and start with the strategist.

Before you read any business data, check it for names, emails, phone numbers or addresses of customers. If you see any, stop and ask for a version without them.

## 2. Make the notes folder

Create a `seo-team` folder and write `0-brief.md`: the answers above, today's date, and the path of each file with the dates it covers. Every agent reads it.

Finish writing it, then check that the file is there, before you send the first agent. An agent sent at the same moment starts without the brief.

## 3. Send the agents in, one at a time

| Order | Agent | Give it |
|---|---|---|
| 1 | `seo-team:analyst` | the brief and the Search Console files |
| 2 | `seo-team:strategist` | the brief, the analyst's notes and the competitor |
| 3 | `seo-team:writer` | the brief and the one page the user approved |
| 4 | `seo-team:technical` | the brief, that page, and a crawl export if there is one |
| 5 | `seo-team:pr` | the brief, the plan, and business data or a backlink export if there is one |

Each agent starts with no memory of this chat, so put the task, the page and the file paths in its instructions.

## 4. Stop after each one

Show the user what the agent found, what it wants to do next and what it still needs. Then ask whether to go on. The user picks the page after the strategist: never send the writer in before that.

If an agent's numbers do not match the file it read, say so and run it again. Do not pass a wrong number to the next agent.

## 5. Finish

Write `seo-team/summary.md` with:

- the page the team worked on, and why
- up to five things to do this week, in order, each with who does it
- every `[ADD: ...]` gap that only the business can fill
- the date and today's clicks, impressions and position for that page, so next month's check has something to compare with

Tell the user plainly that nothing has been published, sent or changed. Do not promise a ranking, a number of visitors or a date.
