#!/usr/bin/env python3
"""Search Everywhere Gaps - scorer and report writer.

  python score.py findings.json [--out DIR]

Reads findings.json (schema in references/data-format.md), applies the one
scoring rule, and writes report.md and report.html (self-contained, no external
assets) next to it or into --out. Standard library only.

Report order: "Make this next" (fix 1's asset: title, opening shot, three
things to show) first, then the score, the platform table, fixes 2 and 3, and
how each place was checked.

Scoring rule (kept here so the maths is always the same):
  presence levels: 100 own a top-3 spot | 60 own a top-10 spot or named in the AI answer
                   30 others feature you in the top 10 | 15 you're on the platform but
                   not for this intent | 0 not there
  score = sum(weight x presence) / sum(weight of platforms actually checked)
  platforms marked couldnt_check are left out of both sums (never guessed).
  gap points (what a platform is costing you) = weight x (100 - presence) / 100
"""
import argparse, html, json, os, sys

LEVELS = {100: "Owns a top-3 spot", 60: "In the top 10", 30: "Featured by others",
          15: "On the platform, not for this intent", 0: "Not there"}
DASHES = (chr(0x2014), chr(0x2013))  # em and en dash


def nodash(s):
    s = str(s)
    for d in DASHES:
        s = s.replace(d, " - ")
    return s


def esc(s):
    return html.escape(nodash(s))


def compute(f):
    checked = [p for p in f["platforms"] if p.get("status") == "checked"]
    skipped = [p for p in f["platforms"] if p.get("status") != "checked"]
    for p in f["platforms"]:
        lv = int(p.get("presence", 0)) if p.get("status") == "checked" else None
        if lv is not None and lv not in LEVELS:
            sys.exit(f"presence for {p['name']} must be one of {sorted(LEVELS)}")
        p["_level"] = lv
    wsum = sum(float(p["weight"]) for p in checked)
    raw = sum(float(p["weight"]) * p["_level"] for p in checked)
    score = round(raw / wsum) if wsum else 0
    for p in checked:
        p["_share"] = float(p["weight"]) / wsum * 100
        p["_points"] = float(p["weight"]) * p["_level"] / wsum
        p["_gap"] = float(p["weight"]) * (100 - p["_level"]) / wsum
    return score, checked, skipped, wsum


def formula_line(checked, wsum):
    parts = " + ".join(f"{p['weight']:g}x{p['_level']}" for p in checked)
    return f"({parts}) / {wsum:g}"


def make_next_md(f):
    x = f["fixes"][0]
    L = ["## Make this next", "", f"**{x['title']}** ({x['platform']})", ""]
    if x.get("opening_shot"):
        L += [f"**Opening shot:** {x['opening_shot']}", ""]
    if x.get("show"):
        L += ["**Show these three things:**", ""]
        L += [f"{i}. {t}" for i, t in enumerate(x["show"][:3], 1)]
        L.append("")
    else:
        L += [x["action"], ""]
    if f["brand"].get("can_show"):
        L += [f"**Built around what you can show:** {f['brand']['can_show']}", ""]
    L += [f"**Why this first:** {x['because']}", ""]
    return L


def write_md(f, score, checked, skipped, wsum, path):
    b = f["brand"]
    L = [f"# Search Everywhere Gaps: {b['name']}", "",
         f"**Intent:** \"{f['intent']}\"  ", f"**Market:** {f['market']}  ",
         f"**Checked:** {f['date']}", ""]
    L += make_next_md(f)
    L += [f"## Search Everywhere score: {score} / 100", "",
         f"Each place is weighted by how much of this intent's conversation happens there, "
         f"times how present {b['name']} is. Formula: {formula_line(checked, wsum)} = {score}.", ""]
    if skipped:
        L.append("Left out of the score (couldn't check): " +
                 ", ".join(f"{p['name']} ({p.get('why','')})" for p in skipped) + ".")
        L.append("")
    L += ["## Where the conversation happens", "",
          "| Place | Weight | Who shows up | You | Gap |", "|---|---|---|---|---|"]
    for p in f["platforms"]:
        who = "; ".join(f"[{w['name']}]({w['url']})" for w in p.get("who_shows_up", [])[:5]) or "-"
        you = LEVELS[p["_level"]] if p["_level"] is not None else "Couldn't check"
        L.append(f"| {p['name']} | {p['weight']:g} | {who} | {you} | {p.get('gap','')} |")
    L += ["", "## Then fixes 2 and 3", ""]
    for i, x in enumerate(f["fixes"][1:3], 2):
        L.append(f"{i}. **{x['title']}** ({x['platform']}). {x['action']} Because {x['because']}")
    L += ["", "## How it was checked", ""]
    for p in f["platforms"]:
        L.append(f"- {p['name']}: {p.get('method','')}")
    with open(path, "w", encoding="utf-8") as fh:
        fh.write(nodash("\n".join(L)) + "\n")


CSS = """
:root{--bg:#f4f5f7;--card:#fff;--ink:#14161b;--ink2:#4a4f5c;--mute:#7b8090;--line:#e4e6eb;
--acc:#1b5cff;--acc-soft:#e6edff;--good:#16803c;--warn:#b26b00;--crit:#c8322a;--na:#8a8f9c}
*{box-sizing:border-box}html,body{margin:0}
body{background:var(--bg);color:var(--ink);font:15px/1.5 "Segoe UI",Inter,system-ui,-apple-system,Roboto,Arial,sans-serif}
.wrap{max-width:1280px;margin:0 auto;padding:36px 40px 56px}
header{display:flex;justify-content:space-between;align-items:flex-end;gap:24px;margin-bottom:22px}
.kicker{font-size:13px;font-weight:700;letter-spacing:.12em;text-transform:uppercase;color:var(--acc)}
h1{font-size:40px;line-height:1.1;margin:6px 0 8px;letter-spacing:-.02em}
.meta{color:var(--ink2);font-size:16px}.meta b{color:var(--ink)}
.intent{display:inline-block;background:var(--ink);color:#fff;border-radius:8px;padding:4px 12px;font-weight:600}
.stamp{font-size:13px;color:var(--mute);text-align:right;white-space:nowrap}
.hero{display:grid;grid-template-columns:330px 1fr;gap:22px;margin-bottom:22px}
.card{background:var(--card);border:1px solid var(--line);border-radius:16px;padding:24px 26px}
.score{display:flex;flex-direction:column;justify-content:center}
.score .lab{font-size:14px;font-weight:700;color:var(--ink2);text-transform:uppercase;letter-spacing:.08em}
.score .num{font-size:96px;font-weight:800;line-height:1;letter-spacing:-.04em;margin:8px 0 2px}
.score .num small{font-size:32px;color:var(--mute);font-weight:700;letter-spacing:0}
.meter{height:10px;background:var(--line);border-radius:6px;overflow:hidden;margin:10px 0 12px}
.meter i{display:block;height:100%;background:var(--acc);border-radius:0 4px 4px 0}
.formula{font:12.5px/1.45 Consolas,"JetBrains Mono",monospace;color:var(--ink2);background:var(--bg);border-radius:8px;padding:8px 10px}
.summary h2{margin:0 0 10px;font-size:22px}.summary p{margin:0 0 10px;color:var(--ink2);font-size:16px}
.bars{display:grid;grid-template-columns:150px 1fr 64px;gap:7px 12px;align-items:center;margin-top:12px;font-size:14px}
.bars .t{height:14px;background:var(--bg);border-radius:4px;position:relative;overflow:hidden}
.bars .t i{position:absolute;left:0;top:0;bottom:0;background:var(--acc);border-radius:0 4px 4px 0}
.bars .t s{position:absolute;left:0;top:0;bottom:0;background:var(--acc-soft);text-decoration:none}
.bars .v{color:var(--ink2);text-align:right;font-variant-numeric:tabular-nums}
.bars .na{color:var(--na);font-style:italic}
h2.sec{font-size:22px;margin:30px 0 12px;letter-spacing:-.01em}
table{width:100%;border-collapse:separate;border-spacing:0;background:var(--card);border:1px solid var(--line);border-radius:16px;overflow:hidden}
th{text-align:left;font-size:12px;letter-spacing:.08em;text-transform:uppercase;color:var(--mute);background:#fafbfc;padding:12px 14px;border-bottom:1px solid var(--line)}
td{padding:14px;border-bottom:1px solid var(--line);vertical-align:top;font-size:14.5px}
tr:last-child td{border-bottom:0}
td.pl{font-weight:700;font-size:15.5px;white-space:nowrap}td.pl span{display:block;font-weight:500;font-size:12.5px;color:var(--mute)}
td.w{font-variant-numeric:tabular-nums;font-weight:700;text-align:center}
.who a{color:var(--ink);text-decoration:none;border-bottom:1px solid var(--line)}
.who .ty{color:var(--mute);font-size:12.5px}
.who ul{margin:0;padding-left:18px}.who li{margin:1px 0}
.pill{display:inline-flex;align-items:center;gap:6px;font-weight:700;font-size:13px;border-radius:999px;padding:3px 10px;white-space:nowrap}
.pill.p0{background:#fdecea;color:var(--crit)}.pill.p15{background:#fff4e0;color:var(--warn)}
.pill.p30{background:#fff4e0;color:var(--warn)}.pill.p60,.pill.p100{background:#e5f5ea;color:var(--good)}
.pill.pna{background:#eef0f3;color:var(--na)}
.gap{color:var(--ink2)}
.fixes{display:grid;grid-template-columns:repeat(3,1fr);gap:18px}
.fix{background:var(--card);border:1px solid var(--line);border-radius:16px;padding:22px;position:relative}
.fix .n{font-size:13px;font-weight:800;color:#fff;background:var(--acc);border-radius:8px;padding:3px 9px;display:inline-block}
.fix .plat{font-size:12.5px;font-weight:700;color:var(--mute);text-transform:uppercase;letter-spacing:.08em;margin-left:8px}
.fix h3{font-size:19px;line-height:1.3;margin:12px 0 8px}
.fix p{margin:0 0 8px;color:var(--ink2);font-size:14.5px}.fix p b{color:var(--ink)}
.foot{margin-top:28px;color:var(--mute);font-size:13px}.foot li{margin:2px 0}
.next{background:var(--ink);color:#fff;border-radius:18px;padding:26px 30px;margin-bottom:22px;display:grid;grid-template-columns:minmax(0,1.15fr) minmax(0,1fr);gap:18px 34px}
.next .kicker{color:#8fb0ff}
.next h2{font-size:30px;line-height:1.2;margin:8px 0 12px;letter-spacing:-.01em}
.next .plat{display:inline-block;font-size:12.5px;font-weight:700;letter-spacing:.08em;text-transform:uppercase;background:var(--acc);border-radius:6px;padding:2px 9px}
.next .lab{font-size:12.5px;font-weight:700;letter-spacing:.1em;text-transform:uppercase;color:#9aa3b8;margin:0 0 6px}
.next .open{font-size:18px;line-height:1.45;margin:0 0 14px}
.next ol{margin:0;padding-left:22px;font-size:16.5px;line-height:1.45}.next li{margin:0 0 8px}
.next .why{font-size:14.5px;color:#c9cfdc;margin:0}.next .can{font-size:14.5px;color:#c9cfdc;margin:0 0 8px}
.fixes.two{grid-template-columns:repeat(2,1fr)}
"""


def pill(p):
    if p["_level"] is None:
        return '<span class="pill pna">Couldn\'t check</span>'
    return f'<span class="pill p{p["_level"]}">{esc(LEVELS[p["_level"]])}</span>'


def write_html(f, score, checked, skipped, wsum, path):
    b = f["brand"]
    rows = []
    for p in f["platforms"]:
        items = "".join(
            f'<li><a href="{esc(w["url"])}">{esc(w["name"])}</a>'
            + (f' <span class="ty">{esc(w.get("detail", w.get("type", "")))}</span>' if (w.get("detail") or w.get("type")) else "")
            + "</li>" for w in p.get("who_shows_up", [])[:5])
        who = f"<ul>{items}</ul>" if items else '<span class="ty">-</span>'
        wcell = f'{p["weight"]:g}' if p["_level"] is not None else f'<span style="color:var(--na)">({p["weight"]:g})</span>'
        rows.append(f"""<tr><td class="pl">{esc(p['name'])}<span>{esc(p.get('short_method',''))}</span></td>
<td class="w">{wcell}</td><td class="who">{who}</td><td>{pill(p)}</td><td class="gap">{esc(p.get('gap',''))}</td></tr>""")
    bars = []
    for p in f["platforms"]:
        if p["_level"] is None:
            bars.append(f'<div>{esc(p["name"])}</div><div class="t"></div><div class="v na">n/a</div>')
        else:
            bars.append(f'<div>{esc(p["name"])}</div><div class="t"><s style="width:{p["_share"]:.1f}%"></s>'
                        f'<i style="width:{p["_points"]:.1f}%"></i></div><div class="v">{p["_points"]:.1f}/{p["_share"]:.0f}</div>')
    fixes = "".join(f"""<div class="fix"><span class="n">Fix {i}</span><span class="plat">{esc(x['platform'])}</span>
<h3>{esc(x['title'])}</h3><p>{esc(x['action'])}</p><p><b>Why:</b> {esc(x['because'])}</p></div>"""
                    for i, x in enumerate(f["fixes"][1:3], 2))
    x1 = f["fixes"][0]
    if x1.get("show"):
        shows = '<div class="lab">Show these three things</div><ol>' + "".join(
            f"<li>{esc(t)}</li>" for t in x1["show"][:3]) + "</ol>"
    else:
        shows = f'<div class="lab">What goes in it</div><p class="open">{esc(x1["action"])}</p>'
    opening = (f'<div class="lab">Opening shot</div><p class="open">{esc(x1["opening_shot"])}</p>'
               if x1.get("opening_shot") else "")
    can = (f'<p class="can"><b>Built around what you can show:</b> {esc(b["can_show"])}</p>'
           if b.get("can_show") else "")
    make_next = f"""<section class="next" id="make-next"><div><div class="kicker">Make this next &middot; Fix 1</div>
<h2>{esc(x1['title'])}</h2><span class="plat">{esc(x1['platform'])}</span></div>
<div>{opening}{shows}</div>
<div style="grid-column:1 / -1">{can}<p class="why"><b>Why this first:</b> {esc(x1['because'])}</p></div></section>"""
    skipped_txt = ("<li>Couldn't check (left out of the score, not guessed): " +
                   "; ".join(f"{esc(p['name'])}: {esc(p.get('why',''))}" for p in skipped) + "</li>") if skipped else ""
    methods = "".join(f"<li><b>{esc(p['name'])}:</b> {esc(p.get('method',''))}</li>" for p in f["platforms"])
    worst = sorted(checked, key=lambda p: -p["_gap"])[:2]
    biggest = " and ".join(esc(p["name"]) for p in worst)
    doc = f"""<!DOCTYPE html><html lang="en-AU"><head><meta charset="utf-8">
<meta name="viewport" content="width=device-width, initial-scale=1">
<title>Search Everywhere Gaps - {esc(b['name'])}</title><style>{CSS}</style></head><body><div class="wrap">
<header><div><div class="kicker">Search Everywhere Gaps</div>
<h1>{esc(b['name'])}</h1>
<div class="meta">Intent <span class="intent">{esc(f['intent'])}</span> &nbsp; Market <b>{esc(f['market'])}</b></div></div>
<div class="stamp">Checked {esc(f['date'])}<br>{len(checked)} of {len(f['platforms'])} places checked</div></header>
{make_next}
<section class="hero"><div class="card score" id="score"><div class="lab">Search Everywhere score</div>
<div class="num">{score}<small> / 100</small></div><div class="meter"><i style="width:{score}%"></i></div>
<div class="formula">score = sum(weight x presence) / {wsum:g}<br>{esc(formula_line(checked, wsum))}</div></div>
<div class="card summary"><h2>{esc(f.get('headline',''))}</h2><p>{esc(f.get('summary',''))}</p>
<p style="font-size:14px;margin-top:4px">Biggest gaps by weight: <b>{biggest}</b>. Light bar = share of the conversation, dark bar = what you capture.</p>
<div class="bars">{''.join(bars)}</div></div></section>
<h2 class="sec" id="platforms">Where the conversation happens, and who owns it</h2>
<table><thead><tr><th style="width:160px">Place</th><th style="width:70px">Weight</th><th>Who shows up (real results)</th><th style="width:170px">{esc(b['name'].split(' ')[0])}</th><th style="width:300px">The gap</th></tr></thead>
<tbody>{''.join(rows)}</tbody></table>
<h2 class="sec" id="fixes">Then fixes 2 and 3</h2><div class="fixes two">{fixes}</div>
<ul class="foot"><li><b>Presence levels:</b> 100 owns a top-3 spot, 60 in the top 10 or named in the AI answer, 30 featured by others, 15 on the platform but not for this intent, 0 not there.</li>
<li><b>Weights</b> are how much of this intent's conversation happens in each place ({esc(f.get('weight_basis',''))}).</li>{skipped_txt}{methods}</ul>
</div></body></html>"""
    with open(path, "w", encoding="utf-8") as fh:
        fh.write(nodash(doc))


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("findings")
    ap.add_argument("--out", default=None)
    a = ap.parse_args()
    with open(a.findings, encoding="utf-8") as fh:
        f = json.load(fh)
    out = a.out or os.path.dirname(os.path.abspath(a.findings))
    os.makedirs(out, exist_ok=True)
    score, checked, skipped, wsum = compute(f)
    write_md(f, score, checked, skipped, wsum, os.path.join(out, "report.md"))
    write_html(f, score, checked, skipped, wsum, os.path.join(out, "report.html"))
    for p in f["platforms"]:
        lv = "couldn't check" if p["_level"] is None else f"presence {p['_level']}"
        print(f"  {p['name']:<22} weight {p['weight']:>4g}  {lv}")
    print(f"Search Everywhere score: {score} / 100  ({formula_line(checked, wsum)})")
    print(f"Wrote {os.path.join(out, 'report.md')} and report.html")


if __name__ == "__main__":
    main()
