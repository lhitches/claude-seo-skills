# Install the AI Clicks Sorter skill

This skill runs a small Python script, so it needs **Claude Code** (the Code tab in Claude Desktop, or Claude Code in your terminal) and Python 3 on your computer. No extra packages (Excel exports need `openpyxl`; the CSV download works without it).

## Mac and Linux

```bash
mkdir -p ~/.claude/skills
mv ~/Downloads/ai-clicks-sorter ~/.claude/skills/
ls ~/.claude/skills/ai-clicks-sorter/SKILL.md
```

## Windows (PowerShell)

```powershell
New-Item -Path "$env:USERPROFILE\.claude\skills" -ItemType Directory -Force
Move-Item "$env:USERPROFILE\Downloads\ai-clicks-sorter" "$env:USERPROFILE\.claude\skills\"
Test-Path "$env:USERPROFILE\.claude\skills\ai-clicks-sorter\SKILL.md"
```

## Run it

In Claude Code, say: **"Sort my pages by AI clicks"**, then attach the Generative AI report export from Search Console (and the normal Performance report export for the same dates, if you have it).
