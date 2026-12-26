# The data file (findings.json)

`score.py` reads this file. Every name and URL in `who_shows_up` must come from a result you actually saw in this run.

```json
{
  "brand": {"name": "Acme Boots", "website": "acmeboots.com.au", "instagram": "@acmeboots", "youtube": null, "tiktok": null,
            "can_show": "Products in hand and a shop to film in"},
  "intent": "best hiking boots for wide feet",
  "market": "Australia",
  "date": "28 Nov 2026",
  "weight_basis": "default weights for a product research intent, no adjustment",
  "headline": "One line, the finding a busy owner needs.",
  "summary": "Two sentences on where the conversation is and where the brand is.",
  "platforms": [
    {
      "key": "youtube",
      "name": "YouTube",
      "short_method": "public results page, gl=AU",
      "status": "checked",
      "weight": 20,
      "presence": 0,
      "presence_note": "why that level",
      "method": "How it was checked, one or two sentences. Name the source.",
      "who_shows_up": [
        {"name": "Channel or site", "url": "https://...", "type": "creator", "detail": "5:22, 9.7k views, 1 yr"}
      ],
      "also_seen": [{"name": "...", "url": "https://..."}],
      "gap": "One or two short sentences: who owns it, what is missing."
    },
    {
      "key": "reddit", "name": "Reddit", "short_method": "blocked",
      "status": "couldnt_check", "why": "HTTP 403 on logged-out search", "weight": 12,
      "method": "What was tried.", "who_shows_up": [], "gap": "Couldn't check."
    }
  ],
  "fixes": [
    {"platform": "YouTube", "title": "Concrete asset with a working title", "action": "What to make, length, what goes in it.", "because": "The evidence from this run that makes it the right move.",
     "opening_shot": "Fix 1 only: the first shot, one sentence.", "show": ["Fix 1 only", "exactly three things", "to show on camera"]}
  ]
}
```

Field rules:

- `status`: `checked` or `couldnt_check`. A couldn't-check platform keeps its `weight` (shown greyed) but is left out of the score.
- `presence`: one of 100, 60, 30, 15, 0 (see SKILL.md). Only on checked platforms.
- `type`: creator, brand, competitor, publisher, community.
- `who_shows_up`: up to 5 shown on the report, in the order they ranked. Extra evidence goes in `also_seen`.
- `brand.can_show`: the intake answer (products in hand, a shop or showroom, services on site, online only). Shown on the report under "Make this next"; every fix must fit it.
- `fixes[0].opening_shot` and `fixes[0].show` feed the "Make this next" block at the top of both reports. If they're missing, the report shows fix 1's `action` instead.
- No em or en dashes anywhere. `score.py` replaces them with " - " if they slip in.
