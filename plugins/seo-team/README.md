# The Five-Seat SEO Team

Five SEO agents for Claude, and a team lead that runs them in order on your website. Free from Hawk Academy.

An agent is a helper that Claude sends off to do one piece of work and report back. Each one here has a seat on the team, with its own role, skills and rules.

| Agent | What it does | Skills it uses |
|---|---|---|
| **Analyst** | Finds the pages losing clicks and the searches stuck just below the top results | striking-distance-finder, content-decay-detector, ai-clicks-sorter |
| **Strategist** | Decides which pages to fix, merge, add or leave alone, and in what order | competitor-gap-check, topical-authority-map, dead-page-audit |
| **Writer** | Writes the brief and first draft for one page, or edits a page you have | content-brief-draft, information-gain, ai-seo-content-optimiser |
| **Technical** | Checks that Google and AI assistants can reach and read the page | technical-seo-audit, internal-linking, html-sitemap, agent-readiness |
| **PR** | Finds a story in your data and drafts the pitch, or picks link prospects | data-pr-outreach, competitor-backlink-scanner, search-everywhere-gaps |

## Where it works

| Where you use Claude | What you get |
|---|---|
| Claude Code, or the Code tab in the Claude desktop app | All five agents and the team lead |
| Cowork in the Claude desktop app | All five agents and the team lead |
| Ordinary Claude chat | The skills only. Chat does not run agents, so the team lead does the work itself, one role at a time |

## Install

**Claude Code**, in one step (version 2.1.275 or later):

    /plugin install seo-team --marketplace lhitches/claude-seo-skills

Or unzip the download and start Claude Code with the folder:

    claude --plugin-dir ./seo-team

**Claude app (Cowork or chat):** go to Customize, then Plugins, click Add, then Upload plugin, and choose `seo-team-plugin.zip`. Do not unzip it first.

## Start

1. Export your Search Console data: open Performance, choose the last 3 months, compare with the previous period, then Export and CSV.
2. Put the files in a new folder and open that folder in Claude.
3. Type `/seo-team:start` and answer the questions.

The team lead sends in one agent at a time, shows you what came back and waits for your yes.

To use one agent on its own, ask for it by name: "Use the seo-team analyst on Queries.csv."

## What it will not do

- It does not publish, send, or change your website. You get files to check.
- It does not know your customers. The writer marks those gaps with `[ADD: ...]` for you to fill.
- It can be wrong. Open the page or the file behind a number before you act on it.
- Take out customer names, emails, phone numbers and addresses before you share business data.

## Licence

MIT. Free to use, change and share. Built by Lawrence Hitches at Hawk Academy: https://hawkacademy.co/claude-seo-skills/ai-seo-agents
