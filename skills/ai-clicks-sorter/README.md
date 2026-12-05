# ai-clicks-sorter: which pages Google's AI answers send clicks to (Claude Skill)

A Claude skill that reads the Search Console Generative AI report export (AI Overviews and AI Mode)
and sorts every page into five groups, with one thing to do for each: Named not clicked, Quoted and
clicked, New-topic winners, Answered in full, and Brand pages. Then it opens the pages AI clicks most
and the pages it shows but rarely clicks, and compares what is on them.

## What it does
1. Takes the Generative AI report export (zip, CSVs or Excel), plus the normal Performance report
   export for the same dates if you have it.
2. The script works out each page's AI click rate and AI's share of its clicks, against your own
   site's averages, and sorts the pages into the five groups.
3. Claude opens the most-clicked and rarely clicked pages and gives the patterns as hypotheses,
   with 5 things to do.
4. Hands back `report.html`, `report.md`, `pages.csv` and `summary.json`.

## How to use
Ask Claude: **"Sort my pages by AI clicks"** and attach your Search Console export.

## What's inside
```
ai-clicks-sorter/
├── SKILL.md                 # instructions Claude follows
├── INSTALL.md               # how to install it
├── scripts/sort_pages.py    # reads the exports, sorts the pages, writes the reports (Python 3, no extra packages; Excel needs openpyxl)
└── references/groups.md     # the full rules for the five groups
```

## Notes
- AI clicks are already counted in your normal Search Console clicks. The skill divides them, it never adds them.
- Google's report doesn't split AI Overviews from AI Mode, and has no queries or positions.
- Guide: [How to see your AI Overview and AI Mode clicks in Search Console](https://hawkacademy.co/seo-guides/ai-overview-clicks-search-console).
