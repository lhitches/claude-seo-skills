#!/usr/bin/env python3
"""Dead-page audit: find the dead weight a site picked up while scaling content.

    python3 deadpage_audit.py --gsc gsc_query_page.csv [--pages crawl.csv|pages.json] [--out OUTDIR]
                              [--thin 300] [--year 2026]

Four checks, from the AI content loop:
  1. SAME KEYWORD   a query where two or more of your pages each take a real share of impressions
  2. SAME INTENT    page pairs whose query sets overlap heavily: one topic, split across pages
  3. OUTDATED       a past year in the title, H1 or URL, or a last-modified date over 18 months old
  4. THIN / REPEAT  under --thin words, or a title near-identical to another page's title
Plus NO PRESENCE: pages in the crawl that earned zero Search Console impressions in the window.

Inputs
  --gsc    Search Console export at QUERY x PAGE grain: columns query, page, clicks, impressions
           (position optional). The UI caps exports at 1,000 rows, so pull it from the API or
           Looker Studio for anything but a small site. Use 90 days or more.
  --pages  optional crawl. CSV (Screaming Frog 'Internal: HTML' works: Address, Title 1, H1-1,
           Word Count, Last Modified) or JSON list with url, title, h1, words, modified.

Writes OUTDIR/deadpage_actions.csv (one row per page with every flag and a suggested action) and
OUTDIR/deadpage_summary.md. It never deletes, redirects or edits anything: the actions are
suggestions for a person (or Claude, reading the pages) to check.
"""
import argparse, collections, csv, datetime, json, os, re, sys

STOP = set("a an and the of to for in on with how what why is are do does your you my best guide vs".split())


def norm(u):
    u = (u or "").strip()
    u = re.sub(r"[#?].*$", "", u)
    return u.rstrip("/").lower() or u


def toks(s):
    return {w for w in re.findall(r"[a-z0-9]+", (s or "").lower()) if w not in STOP and len(w) > 1}


def load_gsc(path):
    rows = list(csv.DictReader(open(path, encoding="utf-8-sig")))
    if not rows:
        sys.exit("GSC file is empty")
    keys = {k.lower().strip(): k for k in rows[0]}
    need = lambda *names: next((keys[n] for n in names if n in keys), None)
    kq, kp = need("query", "top queries", "keys"), need("page", "url", "landing page", "address")
    kc, ki = need("clicks"), need("impressions")
    if not (kq and kp and ki):
        sys.exit("GSC file needs query, page and impressions columns (QUERY x PAGE export). Found: %s" % list(rows[0]))
    out = []
    for r in rows:
        try:
            out.append((r[kq].strip().lower(), norm(r[kp]), float(r.get(kc) or 0), float(r[ki] or 0)))
        except ValueError:
            continue
    return out


def load_pages(path):
    if not path:
        return {}
    if path.endswith(".json"):
        data = json.load(open(path))
        rows = data if isinstance(data, list) else list(data.values())
    else:
        rows = list(csv.DictReader(open(path, encoding="utf-8-sig")))
    pages = {}
    for r in rows:
        k = {kk.lower().strip(): kk for kk in r}
        g = lambda *names: next((r[k[n]] for n in names if n in k and r[k[n]] not in (None, "")), "")
        url = norm(g("url", "address"))
        if not url:
            continue
        words = re.sub(r"[^\d]", "", str(g("words", "word count")))
        pages[url] = {"title": g("title", "title 1"), "h1": g("h1", "h1-1"),
                      "words": int(words) if words else None, "modified": str(g("modified", "last modified"))[:10]}
    return pages


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--gsc", required=True); ap.add_argument("--pages"); ap.add_argument("--out", default=".")
    ap.add_argument("--thin", type=int, default=300); ap.add_argument("--year", type=int, default=datetime.date.today().year)
    ap.add_argument("--min-imp", type=float, default=20, help="ignore queries below this many impressions in total")
    ap.add_argument("--gsc-pages", help="PAGE-level export (page, clicks, impressions). Use it: the query x page "
                    "export drops anonymised queries, so a page can be missing from it and still have impressions")
    ap.add_argument("--exclude", default="", help="regex of URLs to leave out, e.g. '/tag/|/category/|/author/'")
    a = ap.parse_args()
    gsc, pages = load_gsc(a.gsc), load_pages(a.pages)
    ex = re.compile(a.exclude) if a.exclude else None
    if ex:
        gsc = [g for g in gsc if not ex.search(g[1])]
        pages = {u: v for u, v in pages.items() if not ex.search(u)}
    os.makedirs(a.out, exist_ok=True)

    by_q = collections.defaultdict(lambda: collections.Counter())
    by_p_q = collections.defaultdict(lambda: collections.Counter())
    p_clicks, p_imp = collections.Counter(), collections.Counter()
    for q, p, c, i in gsc:
        by_q[q][p] += i; by_p_q[p][q] += i; p_clicks[p] += c; p_imp[p] += i
    if a.gsc_pages:                       # page-level totals are the truth for clicks and presence
        rows = list(csv.DictReader(open(a.gsc_pages, encoding="utf-8-sig")))
        k = {kk.lower().strip(): kk for kk in rows[0]}
        kp = next(k[n] for n in ("page", "url", "landing page", "address") if n in k)
        p_clicks, p_imp = collections.Counter(), collections.Counter()
        for r in rows:
            u = norm(r[kp])
            if ex and ex.search(u):
                continue
            p_clicks[u] += float(r.get(k.get("clicks", ""), 0) or 0); p_imp[u] += float(r[k["impressions"]] or 0)
    gsc_pages = {u for u, i in p_imp.items() if i > 0}

    flags = collections.defaultdict(list)

    # 1 SAME KEYWORD: a query with 2+ pages each holding >= 15% of its impressions
    cannibal = []
    for q, ctr in by_q.items():
        tot = sum(ctr.values())
        if tot < a.min_imp:
            continue
        shares = [(p, i / tot) for p, i in ctr.items() if i / tot >= 0.15]
        if len(shares) >= 2:
            cannibal.append((q, tot, sorted(shares, key=lambda s: -s[1])))
            for p, _ in shares:
                flags[p].append(("SAME_KEYWORD", q))
                for p2, _ in shares:
                    if p2 != p:
                        flags[p].append(("RIVAL", p2))
    cannibal.sort(key=lambda c: -c[1])

    # 2 SAME INTENT: weighted query overlap between page pairs
    pairs = []
    plist = [p for p in by_p_q if sum(by_p_q[p].values()) >= a.min_imp]
    for i in range(len(plist)):
        for j in range(i + 1, len(plist)):
            A, B = by_p_q[plist[i]], by_p_q[plist[j]]
            shared = set(A) & set(B)
            if len(shared) < 5:
                continue
            inter = sum(min(A[q], B[q]) for q in shared)
            union = sum((A | B).values())
            ov = inter / union if union else 0
            if ov >= 0.25:
                pairs.append((plist[i], plist[j], round(ov, 2), len(shared)))
                flags[plist[i]].append(("SAME_INTENT", plist[j])); flags[plist[j]].append(("SAME_INTENT", plist[i]))
    pairs.sort(key=lambda x: -x[2])

    # 3 OUTDATED and 4 THIN / REPEAT, from the crawl
    today = datetime.date.today()
    yr = re.compile(r"\b(20[12]\d)\b")
    for u, pg in pages.items():
        years = [int(y) for y in yr.findall(" ".join([pg["title"], pg["h1"], u]))]
        if years and max(years) < a.year:
            flags[u].append(("OUTDATED", "year %d in title/H1/URL" % max(years)))
        try:
            m = datetime.date.fromisoformat(pg["modified"])
            if (today - m).days > 548:
                flags[u].append(("OUTDATED", "last modified %s" % pg["modified"]))
        except ValueError:
            pass
        if pg["words"] is not None and pg["words"] < a.thin:
            flags[u].append(("THIN", "%d words" % pg["words"]))
    # compare titles WITHOUT the site-name suffix ("... | Brand"): it is shared by every page and made
    # unrelated titles look 70% alike on the first real run
    strip = lambda t: re.split(r"\s[|\u2013\u2014-]\s(?!.*\s[|\u2013\u2014-]\s)", t)[0] if t else t
    titles = [(u, toks(strip(p["h1"] or p["title"]))) for u, p in pages.items() if (p["title"] or p["h1"])]
    for i in range(len(titles)):
        for j in range(i + 1, len(titles)):
            (u1, t1), (u2, t2) = titles[i], titles[j]
            if len(t1) >= 3 and len(t2) >= 3 and len(t1 & t2) / len(t1 | t2) >= 0.7:
                flags[u1].append(("REPEAT_TITLE", u2)); flags[u2].append(("REPEAT_TITLE", u1))
    no_presence = sorted(u for u in pages if u not in gsc_pages)
    for u in no_presence:
        flags[u].append(("NO_PRESENCE", "0 impressions in the export window"))

    # suggested action per page (a suggestion, never an instruction)
    def action(u, fl):
        kinds = {k for k, _ in fl}
        c, i = p_clicks.get(u, 0), p_imp.get(u, 0)
        if kinds & {"SAME_KEYWORD", "SAME_INTENT"}:
            rivals = [v for k, v in fl if k in ("RIVAL", "SAME_INTENT") and v.startswith("http")]
            stronger = any(p_clicks.get(r, 0) > c for r in rivals)
            return "MERGE INTO STRONGER PAGE, THEN 301" if stronger else "KEEP AS THE PAGE TO MERGE INTO"
        if "NO_PRESENCE" in kinds and "THIN" in kinds:
            return "CUT OR 301 (check backlinks first)"
        if "OUTDATED" in kinds and i > 0:
            return "REFRESH"
        if "THIN" in kinds:
            return "EXPAND OR MERGE"
        if "REPEAT_TITLE" in kinds:
            return "DIFFERENTIATE OR MERGE"
        if "NO_PRESENCE" in kinds:
            return "REVIEW: NO SEARCH PRESENCE"
        return "REVIEW"

    allp = sorted(set(flags), key=lambda u: -p_imp.get(u, 0))
    with open(os.path.join(a.out, "deadpage_actions.csv"), "w", newline="", encoding="utf-8") as fh:
        w = csv.writer(fh)
        w.writerow(["page", "clicks", "impressions", "words", "flags", "suggested_action"])
        for u in allp:
            fl = flags[u]
            w.writerow([u, int(p_clicks.get(u, 0)), int(p_imp.get(u, 0)), (pages.get(u) or {}).get("words"),
                        "; ".join(sorted({"%s: %s" % (k, v.replace("https://", "").replace("http://", "")) for k, v in fl if k != "RIVAL"})),
                        action(u, fl)])
    cnt = collections.Counter(k for u in allp for k in {k for k, _ in flags[u]} if k != "RIVAL")
    acts = collections.Counter(action(u, flags[u]) for u in allp)
    L = ["# Dead-page audit", "",
         "Search Console rows: %d. Pages with impressions: %d. Pages in crawl: %d." % (len(gsc), len(gsc_pages), len(pages)),
         "", "| Check | Pages flagged |", "|---|---|"]
    for k in ("SAME_KEYWORD", "SAME_INTENT", "OUTDATED", "THIN", "REPEAT_TITLE", "NO_PRESENCE"):
        L.append("| %s | %d |" % (k, cnt.get(k, 0)))
    L += ["", "| Suggested action | Pages |", "|---|---|"] + ["| %s | %d |" % (k, v) for k, v in acts.most_common()]
    L += ["", "## Top same-keyword queries", ""]
    for q, tot, sh in cannibal[:15]:
        L.append("- **%s** (%d impressions): %s" % (q, tot, ", ".join("%s %d%%" % (p.split("/")[-1] or p, s * 100) for p, s in sh)))
    L += ["", "## Top same-intent page pairs", ""]
    for p1, p2, ov, n in pairs[:15]:
        L.append("- %s + %s: %d%% query overlap, %d shared queries" % (p1.split("/")[-1], p2.split("/")[-1], ov * 100, n))
    open(os.path.join(a.out, "deadpage_summary.md"), "w").write("\n".join(L) + "\n")
    print("\n".join(L[:24]))
    print("\nwrote deadpage_actions.csv and deadpage_summary.md to", a.out)


if __name__ == "__main__":
    main()
