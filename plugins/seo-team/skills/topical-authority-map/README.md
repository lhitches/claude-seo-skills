# Topical Authority Map (free skill)

Build a 4-cluster Topical Authority Map from any seed keyword. Five tabs of strategic output, sequenced across 12 weeks, with content briefs ready to hand to a writer.

This is the workflow we run inside StudioHawk on every client. We are giving it to you free because the strategy is the part the tool was never going to do for you.

---

## What you get

When you run this skill on a seed keyword (for example "premium Australian furniture"), Claude produces:

1. **A spreadsheet (.xlsx) with five tabs:**
   - **Core Pages.** 12 to 20 commercial pages, the money pages users buy from.
   - **AOR Pages.** Up to 60 to 80 supporting authority articles, only the ones the evidence justifies, organised by sub-topic.
   - **Linking Map.** Which page links to which page, with what anchor text, in what direction.
   - **Buyer Journey.** Every page tagged TOFU, MOFU, or BOFU.
   - **Publishing Order.** Up to 90 articles sequenced across 12 weeks, with content briefs for the first 30.

2. **A strategy document (.md):**
   - Central entity definition (the one thing your site is allowed to be known for).
   - Source context and persona.
   - Folder structure rationale.
   - Linking rules.
   - Buyer journey gaps and how to fill them.
   - Publishing schedule (Avalanche Theory).
   - Information gain opportunities.

You hand the spreadsheet to your team and the strategy doc to your editor. By Monday they are shipping the first article in the AOR wave.

---

## Why four clusters, not one

Most SEO tools sell you a topical map. The map they sell you is a keyword cluster. That is one quarter of what you actually need. The other three layers are where the compounding actually happens.

- **Core** is the destination, not the strategy. Sales pages alone do not rank.
- **AOR** is the road. Supporting authority articles that link into the core pages and, on our working theory, strengthen them.
- **Linking** is what turns a pile of articles into a structure Google can read as a topical authority map.
- **Buyer Journey** tags every page against where the customer is in their decision (TOFU researching, MOFU comparing, BOFU buying). Most websites have a giant MOFU gap. That is where conversions hide.

Add Publishing Order and you have a 12-week plan, rather than a content list.

---

## How to install

See [INSTALL.md](INSTALL.md) for full instructions.

Quick version. Drop the entire `topical-authority-map` folder (this folder) into your Claude Code skills folder:

- **Mac and Linux:** `~/.claude/skills/topical-authority-map/`
- **Windows:** `%USERPROFILE%\.claude\skills\topical-authority-map\`

Then in Claude Code, type:

```
Build a topical authority map for [your seed keyword]
```

Claude will load the skill automatically and walk you through the workflow.

For the Claude app (claude.ai or desktop), upload `topical-authority-map.zip` under Customize, then Skills (+, then Create skill, then Upload a skill). [INSTALL.md](INSTALL.md) has the full steps.

---

## What is in this bundle

```
topical-authority-map/
├── SKILL.md                            The skill entry point. Loaded automatically by Claude.
├── README.md                           This file.
├── INSTALL.md                          Install paths for Claude Code and the Claude app.
├── references/
│   ├── 01-research-and-classify.md     Phase 1. Central entity, persona, attribute research, classification.
│   ├── 02-architecture-and-keywords.md Phase 2. Folder structure, buyer journey, query expansion, linking.
│   └── 03-execution-and-output.md      Phase 3. Content briefs, publishing order, output generation.
└── sample-output/
    ├── premium-australian-furniture.xlsx        Sample 5-tab spreadsheet for a real seed keyword.
    └── premium-australian-furniture-strategy.md Sample strategy document.
```

Open the sample-output folder before running the skill. It shows you exactly what the output looks like so you know what to expect.

---

## Quick start

1. Install (see INSTALL.md).
2. Open Claude Code or the Claude app.
3. Type: `Build a topical authority map for premium Australian furniture` (or your own seed keyword).
4. Answer Claude's questions at each of the five checkpoints (central entity, source context plus persona, attribute list, merge and split decisions, buyer journey gaps).
5. Claude generates the spreadsheet and strategy document.
6. Open the spreadsheet. Read in this order: Core, AOR, Linking, Buyer Journey, Publishing Order.
7. Hand the first 30 content briefs to your writer. Start shipping the AOR wave.
8. Fix anything broken on your core pages straight away (wrong intent, thin content, pages not indexed). Save the big core page rewrites until at least the first wave of AOR is live (weeks 1 to 6).

Timing varies by site. Some changes show within days, others take months, so treat the 12 weeks as a plan, not a ranking forecast.

---

## Watch the full walkthrough

[Topical Authority with Claude (Build the 4-Cluster Map for Free)](https://www.youtube.com/@HarrySanders) on YouTube. Harry walks through each cluster, explains why most tools only build one of the four, and shows the publishing order we use.

---

## Built by

[Hawk Academy](https://hawkacademy.co), the free SEO education platform from StudioHawk, a specialist SEO agency of 120+ people with 1,000+ clients and 50,000+ hours of real SEO work.

The framework comes from the workflow we use internally on every vertical from plumbing to enterprise SaaS.

---

## Licence

Free. Use it on your own niche tonight. Use it on every client you have. Build agencies on top of it. The strategy is yours.
