#!/usr/bin/env python3
"""AI Clicks Sorter: sorts a site's pages by how AI answers treat them, from Search Console exports.

Reads the Generative AI performance report export (required) and, optionally, the normal Performance
report export (Search results, Web) for the same dates. Each can be the zip Search Console downloads,
a folder of its CSVs, loose CSV files, or the Excel download.

    python sort_pages.py --ai ai-export.zip [--web web-export.zip] [--brand "Acme"]
                         [--map "/solutions/*=service"] [--min-impressions 200] --out report

Writes report.md, report.html, pages.csv and summary.json into --out and prints the summary.
Standard library only (openpyxl is used for .xlsx if it is installed).
"""
import argparse
import csv
import datetime as dt
import fnmatch
import html
import io
import json
import os
import re
import statistics
import sys
import zipfile
from urllib.parse import unquote, urlsplit

# ---------------------------------------------------------------- reading the exports

PAGE_HEADERS = {"top pages", "page", "pages", "url", "landing page", "top page"}
CLICK_HEADERS = {"clicks", "klicks", "clics", "clic", "cliques", "clic."}
IMPR_HEADERS = {"impressions", "impressionen", "impresiones", "impressões", "impressioni"}
POS_HEADERS = {"position", "posición", "posizione", "posição"}
DATE_HEADERS = {"date", "dates", "datum", "fecha", "data"}


def num(v):
    s = ("" if v is None else str(v)).strip().replace(",", "").replace("%", "").replace(" ", "")
    if s in ("", "-", "--"):
        return None
    try:
        return float(s)
    except ValueError:
        return None


def csv_rows(text):
    text = (text or "").lstrip("﻿")
    try:
        return [r for r in csv.reader(io.StringIO(text))]
    except csv.Error:
        return []


def xlsx_tables(path):
    try:
        import openpyxl
    except ImportError:
        raise SystemExit("This is an Excel file and openpyxl isn't installed. Either run `pip install openpyxl`, "
                         "or in Search Console choose Export > Download CSV and use that zip instead.")
    wb = openpyxl.load_workbook(path, read_only=True, data_only=True)
    for ws in wb.worksheets:
        rows = []
        for r in ws.iter_rows(values_only=True):
            rows.append(["" if c is None else (c.isoformat()[:10] if isinstance(c, (dt.date, dt.datetime)) else str(c))
                         for c in r])
        yield "%s [%s]" % (os.path.basename(path), ws.title), rows


def tables(paths):
    """Yield (name, rows) for every table in the given zips, folders, CSVs or Excel files."""
    for path in paths:
        if os.path.isdir(path):
            for name in sorted(os.listdir(path)):
                full = os.path.join(path, name)
                if name.lower().endswith((".csv", ".xlsx", ".zip")):
                    yield from tables([full])
        elif path.lower().endswith(".zip"):
            with zipfile.ZipFile(path) as z:
                for name in sorted(z.namelist()):
                    if name.lower().endswith(".csv"):
                        yield "%s/%s" % (os.path.basename(path), name), csv_rows(z.read(name).decode("utf-8-sig", "replace"))
        elif path.lower().endswith((".xlsx", ".xlsm")):
            yield from xlsx_tables(path)
        elif os.path.exists(path):
            with open(path, "r", encoding="utf-8-sig", errors="replace") as f:
                yield os.path.basename(path), csv_rows(f.read())
        else:
            raise SystemExit("Can't find %s" % path)


def looks_like_url(v):
    v = (v or "").strip().lower()
    return v.startswith(("http://", "https://", "sc-domain:", "/"))


def kind_of(header, body):
    h = [str(c).strip().lower() for c in header]
    if len(h) >= 2 and h[0] == "filter" and h[1] == "value":
        return "filters"
    has_impr = any(c in IMPR_HEADERS for c in h)
    if not has_impr:  # the AI report's first version (2026) had impressions only, so clicks are optional
        return None
    if h[0] in DATE_HEADERS:
        return "dates"
    if h[0] in PAGE_HEADERS:
        return "pages"
    sample = [r[0] for r in body[:20] if r]
    if sample and sum(looks_like_url(s) for s in sample) >= max(1, len(sample) // 2):
        return "pages"
    return None


def load_export(paths, label):
    """Return {'pages': [...], 'dates': [...], 'filters': {...}, 'has_position': bool, 'sources': [...]}."""
    out = {"pages": [], "dates": [], "filters": {}, "has_position": False, "has_clicks": True, "sources": [],
           "page_rows": 0}
    for name, rows in tables(paths):
        rows = [r for r in rows if any(str(c).strip() for c in r)]
        if not rows:
            continue
        header, body = rows[0], rows[1:]
        kind = kind_of(header, body)
        if not kind:
            continue
        idx = {str(c).strip().lower(): i for i, c in enumerate(header)}

        def col(r, names):
            for n in names:
                if n in idx and idx[n] < len(r):
                    return r[idx[n]]
            return None

        if kind == "filters":
            for r in body:
                if len(r) >= 2:
                    out["filters"][str(r[0]).strip().lower()] = str(r[1]).strip()
            continue
        if kind == "pages":
            if out["pages"]:
                continue  # first Pages table wins (an Excel file and a zip of the same export would double up)
            out["has_clicks"] = any(c in CLICK_HEADERS for c in idx)
            pos_vals = [num(col(r, POS_HEADERS)) for r in body]
            out["has_position"] = any(v is not None for v in pos_vals)
            for r, pos in zip(body, pos_vals):
                url = str(r[0]).strip()
                if not url:
                    continue
                out["pages"].append({"url": url, "clicks": num(col(r, CLICK_HEADERS)) or 0.0,
                                     "impressions": num(col(r, IMPR_HEADERS)) or 0.0, "position": pos})
            out["page_rows"] = len(out["pages"])
            out["sources"].append(name)
        elif kind == "dates":
            if out["dates"]:
                continue
            for r in body:
                d = parse_date(r[0])
                if d:
                    out["dates"].append({"date": d, "clicks": num(col(r, CLICK_HEADERS)) or 0.0,
                                         "impressions": num(col(r, IMPR_HEADERS)) or 0.0})
            out["dates"].sort(key=lambda x: x["date"])
            out["sources"].append(name)
    if not out["pages"]:
        raise SystemExit("No Pages table found in the %s export (%s). In Search Console open the report, click "
                         "the Pages tab, then Export (Download CSV or Excel)." % (label, ", ".join(paths)))
    return out


def fmt_date(d):
    return "%d %s" % (d.day, d.strftime("%b %Y"))


def parse_date(v):
    s = str(v or "").strip()[:10]
    for fmt in ("%Y-%m-%d", "%d/%m/%Y", "%m/%d/%Y", "%Y/%m/%d"):
        try:
            return dt.datetime.strptime(s, fmt).date()
        except ValueError:
            pass
    return None


# ---------------------------------------------------------------- URLs and page types

def strip_tracking(u):
    """Drop #fragments and utm_ tags (AI answers often add ?utm_source=...), keep any other query."""
    u = u.strip().split("#")[0]
    if "?" in u:
        base, q = u.split("?", 1)
        keep = [x for x in q.split("&") if x and not x.lower().startswith("utm_")]
        u = base + ("?" + "&".join(keep) if keep else "")
    return u


def url_key(url):
    """Match key: lower-case host, no fragment, no utm_ tags, no trailing slash. Other query strings are kept."""
    u = strip_tracking(url)
    if u.startswith("/"):
        host, path, query = "", u.split("#")[0].split("?")[0], ("?" + u.split("#")[0].split("?", 1)[1]) if "?" in u.split("#")[0] else ""
    else:
        p = urlsplit(u)
        host, path, query = p.netloc.lower(), p.path or "/", ("?" + p.query) if p.query else ""
    path = unquote(path)
    if len(path) > 1:
        path = path.rstrip("/")
    return host + path + query


def display_path(url):
    u = strip_tracking(url)
    if u.startswith("/"):
        return u.split("#")[0]
    p = urlsplit(u)
    return unquote(p.path or "/") + (("?" + p.query) if p.query else "")


CONTENT_DIRS = {"blog", "blogs", "news", "articles", "article", "guides", "guide", "resources", "insights", "learn",
                "post", "posts", "knowledge", "knowledge-base", "kb", "library", "hub", "tips", "stories", "journal",
                "magazine", "academy", "wiki", "glossary", "faq", "faqs", "podcast", "videos", "webinars"}
BRAND_SEGMENTS = {"about", "about-us", "who-we-are", "our-story", "careers", "career", "jobs", "join-us", "join-our-team",
                  "work-with-us", "team", "our-team", "people", "case-studies", "case-study", "our-work", "work",
                  "portfolio", "clients", "testimonials", "reviews", "awards", "press", "media", "contact",
                  "contact-us", "results", "success-stories", "why-us", "why-choose-us"}
MONEY_DIRS = {"services": "service", "service": "service", "solutions": "service", "what-we-do": "service",
              "products": "product", "product": "product", "shop": "product", "store": "product",
              "collections": "product", "collection": "product", "category": "product", "categories": "product",
              "pricing": "service", "plans": "service", "packages": "service",
              "locations": "location", "location": "location", "areas": "location", "service-areas": "location",
              "areas-we-serve": "location", "near-me": "location"}
MONEY_TOKENS = {"services", "service", "agency", "agencies", "consultant", "consultants", "consulting", "consultancy",
                "company", "companies", "experts", "expert", "specialist", "specialists", "packages", "pricing",
                "hire", "freelancer", "firm", "contractor", "contractors", "installer", "installers", "repairs",
                "repair", "quote", "quotes"}
PLACES = set("""sydney melbourne brisbane perth adelaide canberra hobart darwin gold-coast sunshine-coast newcastle
wollongong geelong parramatta toowoomba cairns townsville ballarat bendigo launceston central-coast north-sydney
auckland wellington christchurch hamilton tauranga dunedin
london manchester birmingham leeds glasgow edinburgh liverpool bristol sheffield cardiff belfast nottingham leicester
new-york nyc los-angeles chicago houston phoenix philadelphia san-antonio san-diego dallas austin san-francisco
seattle denver boston atlanta miami las-vegas portland nashville orlando tampa charlotte detroit minneapolis
toronto vancouver montreal calgary ottawa edmonton
australia nsw qld victoria queensland tasmania western-australia south-australia uk united-kingdom england scotland usa texas california
florida new-zealand nz canada ireland dublin singapore dubai near-me""".split())
QUESTION_TOKENS = {"how", "what", "why", "when", "which", "who", "guide", "tips", "vs", "versus", "examples",
                   "checklist", "template", "ideas", "ways", "best", "explained", "meaning", "definition", "is",
                   "does", "do", "can", "should", "mistakes", "steps", "list", "review"}
BASICS_TOKENS = {"what", "definition", "meaning", "intro", "introduction", "explained", "basics", "beginners",
                 "beginner", "101", "overview", "glossary"}

TYPE_ALIASES = {"service": "service", "services": "service", "location": "location", "locations": "location",
                "product": "product", "products": "product", "category": "product", "money": "service",
                "content": "content", "blog": "content", "article": "content", "post": "content",
                "brand": "brand", "about": "brand", "home": "home", "other": "other"}
TYPE_LABEL = {"home": "Home", "brand": "Brand", "content": "Article", "service": "Service", "location": "Location",
              "product": "Product", "other": "Other"}
MONEY = {"service", "location", "product"}


def tokens_of(seg):
    toks = [t for t in re.split(r"[-_.\s]+", seg) if t]
    return toks, {"-".join(toks[i:i + 2]) for i in range(len(toks) - 1)}


def classify(path, brand_slug=None, overrides=()):
    """Page type from the URL path, unless a --map pattern says otherwise."""
    p = path.split("?")[0].lower()
    for pat, typ in overrides:
        if fnmatch.fnmatch(p, pat) or fnmatch.fnmatch(p.rstrip("/") + "/", pat) or (
                not any(ch in pat for ch in "*?[") and p.startswith(pat)):
            return typ, "your correction (%s)" % pat
    segs = [s for s in p.split("/") if s]
    if not segs or segs[0] in ("index.html", "index.php", "home"):
        return "home", "home page"
    if segs[0] in CONTENT_DIRS or (len(segs) >= 2 and re.fullmatch(r"(19|20)\d\d", segs[0])):
        return "content", "under /%s/" % segs[0]
    if len(segs) >= 2 and set(segs[0].split("-")) & CONTENT_DIRS:
        return "content", "under /%s/" % segs[0]
    if any(s in BRAND_SEGMENTS for s in segs[:2]) or (segs[0].split("-")[0] in {"about", "careers", "case"}):
        return "brand", "about, careers or case studies"
    if brand_slug and brand_slug in segs[-1].replace("_", "-"):
        return "brand", "has your brand name in it"
    for s in segs[:-1] + segs[-1:]:
        if s in MONEY_DIRS:
            return MONEY_DIRS[s], "under /%s/" % s
    toks, bigrams = tokens_of(segs[-1])
    tokset = set(toks)
    if tokset & PLACES or bigrams & PLACES:
        return "location", "names a place"
    if tokset & MONEY_TOKENS:
        return "service", "service word in the URL"
    if len(toks) >= 3 and tokset & QUESTION_TOKENS:
        return "content", "reads like an article"
    return "other", "no pattern matched"


def parse_maps(maps):
    out = []
    for m in maps or []:
        if "=" not in m:
            raise SystemExit('--map needs PATTERN=TYPE, for example --map "/solutions/*=service"')
        pat, typ = m.rsplit("=", 1)
        typ = TYPE_ALIASES.get(typ.strip().lower())
        if not typ:
            raise SystemExit("Unknown page type in --map %s. Use one of: %s" % (m, ", ".join(sorted(set(TYPE_ALIASES)))))
        pat = pat.strip().lower()
        if pat.startswith("http"):
            pat = urlsplit(pat).path or "/"
        out.append((pat, typ))
    return out


# ---------------------------------------------------------------- formatting

def fmt_n(n):
    n = float(n or 0)
    if n >= 1_000_000:
        return ("%.1fM" % (n / 1e6)).replace(".0M", "M")
    if n >= 10_000:
        return "%dK" % round(n / 1000)
    return "{:,}".format(int(round(n)))


def fmt_rate(r):
    if r is None:
        return "n/a"
    pct = r * 100
    if pct == 0:
        return "0%"
    if pct >= 1:
        s = "%.1f" % pct
    elif pct >= 0.1:
        s = "%.2f" % pct
    else:
        s = "%.2f" % pct if pct >= 0.01 else "%.3f" % pct
    if "." in s:
        s = s.rstrip("0").rstrip(".")
    return s + "%"


def fmt_share(r):
    return "n/a" if r is None else "%d%%" % round(r * 100)


def fmt_x(r):
    if r is None:
        return "n/a"
    return ("%.1fx" % r) if r < 10 else ("%dx" % round(r))


def short_name(path):
    segs = [s for s in path.split("?")[0].split("/") if s]
    return segs[-1] if segs else "home page"


def join_and(items):
    items = list(items)
    if len(items) <= 1:
        return "".join(items)
    return ", ".join(items[:-1]) + " and " + items[-1]


# ---------------------------------------------------------------- the sort

GROUPS = [
    ("named", "Named, not clicked",
     "Service and location pages that AI answers show a lot but rarely send a click to. An answer to "
     "\"best [service] in [city]\" lists businesses by name, and people act on the list without clicking.",
     "Being named is the win here, so work on getting named: reviews, mentions on other sites, and the same "
     "business details everywhere. Don't rewrite these pages to chase clicks."),
    ("quoted", "Quoted and clicked",
     "Pages where AI answers bring a big share of all their Google clicks, often while they rank badly in normal "
     "results. Each one has a concrete answer (prices, steps) that an AI answer can quote.",
     "Keep the concrete answer AI quotes (prices, steps, numbers) near the top and easy to lift, and add more "
     "answers like it."),
    ("newtopic", "New-topic winners",
     "Articles whose AI click rate is well above your articles overall. Usually newer topics that few other "
     "sources cover, so the answer cites you and readers still want the detail.",
     "Write more on these topics now, while few sources cover them."),
    ("answered", "Answered in full",
     "Articles AI answers show a lot but almost nobody clicks. Usually basic definitions the answer gives in full.",
     "Stop writing more basics. Add what an answer can't give: your own examples, data and tools."),
    ("brand", "Brand pages",
     "Careers, case studies, about and the home page. These readers are already asking about you.",
     "Keep them sharp: current facts, real results, clear next step."),
]
GROUP_TITLE = {g[0]: g[1] for g in GROUPS}


def sort_pages(ai, web=None, brand=None, maps=(), min_impr=None, today=None):
    warnings, notes = [], []
    brand_slug = re.sub(r"[^a-z0-9]+", "-", brand.lower()).strip("-") if brand else None
    if brand_slug:
        brand_slug = brand_slug.replace("-", "") if len(brand_slug.replace("-", "")) >= 4 else brand_slug

    # merge AI rows that are the same page (fragments, trailing slashes)
    pages, merged, junk = {}, 0, 0
    for r in ai["pages"]:
        if not r["url"].lower().startswith(("http://", "https://", "/")):
            junk += 1
            continue
        k = url_key(r["url"])
        if k in pages:
            merged += 1
            pages[k]["ai_clicks"] += r["clicks"]
            pages[k]["ai_impr"] += r["impressions"]
        else:
            pages[k] = {"url": strip_tracking(r["url"]), "path": display_path(r["url"]), "ai_clicks": r["clicks"],
                        "ai_impr": r["impressions"], "web_clicks": None, "web_impr": None, "position": None}
    if merged:
        notes.append("%d row%s the same page as another row apart from a #fragment, utm_ tag or trailing slash, so "
                     "they were added together." % (merged, " was" if merged == 1 else "s were"))
    if junk:
        notes.append("%d row%s page URLs, so %s skipped." % (junk, " wasn't a" if junk == 1 else "s weren't", "it was" if junk == 1 else "they were"))

    total_ai_clicks = sum(p["ai_clicks"] for p in pages.values())
    total_ai_impr = sum(p["ai_impr"] for p in pages.values())

    # dates: Google added clicks on 1 Dec 2026 and back-fills them, but check for days with impressions and no clicks
    date_info = {}
    if ai["dates"]:
        d = ai["dates"]
        date_info = {"start": d[0]["date"].isoformat(), "end": d[-1]["date"].isoformat(), "days": len(d)}
        first_click = next((x["date"] for x in d if x["clicks"] > 0), None)
        date_info["first_click"] = first_click.isoformat() if first_click else None
        if first_click and first_click > d[0]["date"]:
            pre = sum(x["impressions"] for x in d if x["date"] < first_click)
            all_imp = sum(x["impressions"] for x in d) or 1
            share = pre / all_imp
            date_info["pre_click_impr_share"] = share
            if share > 0.05:
                warnings.append(
                    "%s of the AI impressions in this export come from before %s, when no AI clicks were recorded "
                    "(Google added AI clicks on 1 Dec 2026). Every AI click rate below is "
                    "understated, and pages that got more of their impressions in those early days are understated "
                    "most, so the groups can shift. %s Set the date range to start on %s, export again and rerun." % (fmt_share(share), fmt_date(first_click),
                       "That's too much to sort on, so only brand pages are listed below." if share > 0.2 else
                       "Treat the groups as a first look.", fmt_date(first_click)))
    else:
        notes.append("No dates table (Chart.csv, or the Chart sheet in Excel) in the AI export, so I couldn't check for days with "
                     "impressions but no clicks. If your report shows any, the click rates here are understated.")
    if ai["page_rows"] >= 1000:
        warnings.append("The AI export has %d page rows, Search Console's export limit, so your smallest pages are cut "
                        "off. The totals and averages here only cover the pages in the file." % ai["page_rows"])

    if not ai["has_clicks"]:
        warnings.append("This AI export has impressions only, no Clicks column. That's the report's older format: "
                        "Google added AI clicks on 1 Dec 2026. Open the report again, check Total clicks is ticked, "
                        "export and rerun.")
    elif total_ai_clicks == 0:
        warnings.append("This export has no AI clicks at all, so there's nothing to sort by clicks yet. That usually "
                        "means the export is from before Google added AI clicks on 1 Dec 2026. "
                        "Export the report again and rerun.")

    # the normal Performance export (Web)
    web_ok = False
    web_info = {}
    if web:
        stype = web["filters"].get("search type")
        # Search Console labels the normal Web type "Web (text-based)" in exports since Dec 2026 ("Web (text)" on screen)
        st = stype.strip().lower() if stype else ""
        if st and st not in ("web", "web search") and not st.startswith("web (text"):
            raise SystemExit("The normal Performance export is filtered to Search type: %s. Set Search type to Web, "
                             "export again and rerun." % stype)
        if not web["has_position"]:
            notes.append("The second export has no Position column, which the normal Performance report always has. "
                         "Check it isn't a second copy of the AI report.")
        web_ok = True
        if web["dates"] and ai["dates"]:
            wa, wb = web["dates"][0]["date"], web["dates"][-1]["date"]
            aa, ab = ai["dates"][0]["date"], ai["dates"][-1]["date"]
            web_info = {"start": wa.isoformat(), "end": wb.isoformat()}
            fa, fw = ai["filters"].get("date"), web["filters"].get("date")
            ends_match = ab == wb
            same_filter = bool(fa) and fa == fw
            if same_filter and ends_match:
                if aa != wa:
                    notes.append("Both exports use the same date setting (%s); the AI report's data just starts later "
                                 "(%s), which is normal." % (fa, fmt_date(aa)))
            elif not (ends_match and aa == wa):
                web_ok = False
                warnings.append("The two exports cover different dates (AI report %s to %s, normal report %s to %s), so "
                                "I haven't worked out AI's share of each page's clicks. Set both to the same dates, "
                                "export again and rerun." % (fmt_date(aa), fmt_date(ab), fmt_date(wa), fmt_date(wb)))
        elif ai["filters"].get("date") and web["filters"].get("date") and ai["filters"]["date"] != web["filters"]["date"]:
            web_ok = False
            warnings.append("The two exports have different date settings (AI report: %s, normal report: %s), so I "
                            "haven't worked out AI's share of each page's clicks. Set both to the same dates, export "
                            "again and rerun." % (ai["filters"]["date"], web["filters"]["date"]))
        else:
            notes.append("One of the exports has no dates table (Chart.csv), so I couldn't confirm both cover the same dates. AI share "
                         "of clicks only means something if they do.")
    if web and web["page_rows"] >= 1000:
        warnings.append("The normal Performance export has %d page rows, Search Console's export limit, so some pages "
                        "have no AI share of clicks and the site's average share only covers the pages in it."
                        % web["page_rows"])
    if web_ok:
        wmap = {}
        for r in web["pages"]:
            k = url_key(r["url"])
            w = wmap.setdefault(k, {"clicks": 0.0, "impr": 0.0, "pos_w": 0.0})
            w["clicks"] += r["clicks"]
            w["impr"] += r["impressions"]
            if r["position"] is not None:
                w["pos_w"] += r["position"] * max(r["impressions"], 1)
        over = 0
        for k, p in pages.items():
            w = wmap.get(k)
            if not w:
                continue
            p["web_clicks"], p["web_impr"] = w["clicks"], w["impr"]
            p["position"] = (w["pos_w"] / max(w["impr"], 1)) if w["pos_w"] else None
            if p["ai_clicks"] > w["clicks"]:
                over += 1
        if over:
            warnings.append("%d page%s more AI clicks than total Web clicks, which can't happen if both exports "
                            "cover the same dates and property. Their AI share is shown as over 100%% and they're kept out "
                            "of Quoted and clicked and the site average; check the date ranges and property."
                            % (over, "s show" if over > 1 else " shows"))
        missing = sum(1 for p in pages.values() if p["web_clicks"] is None)
        if missing:
            notes.append("%d page%s in the AI report aren't in the normal export (often its 1,000-row limit), so their "
                         "AI share of clicks is blank." % (missing, "s" if missing > 1 else ""))

    # types
    for p in pages.values():
        p["type"], p["type_why"] = classify(p["path"], brand_slug, maps)
        p["ctr"] = (p["ai_clicks"] / p["ai_impr"]) if p["ai_impr"] else None
        p["share"] = (p["ai_clicks"] / p["web_clicks"]) if (web_ok and p["web_clicks"]) else None
        p["share_bad"] = p["share"] is not None and p["share"] > 1

    # averages and thresholds (relative to the site's own numbers)
    site_ctr = total_ai_clicks / total_ai_impr if total_ai_impr else 0.0
    content = [p for p in pages.values() if p["type"] in ("content", "other")]
    c_imp = sum(p["ai_impr"] for p in content)
    content_ctr = (sum(p["ai_clicks"] for p in content) / c_imp) if c_imp else 0.0
    floor = int(min_impr) if min_impr is not None else int(max(100, round(total_ai_impr * 0.001)))
    eligible = [p for p in pages.values() if p["ai_impr"] >= floor]
    small = [p for p in pages.values() if p["ai_impr"] < floor]
    big_cut = statistics.median([p["ai_impr"] for p in eligible]) if eligible else 0
    site_share = None
    if web_ok:
        both = [p for p in pages.values() if p["web_clicks"] and not p["share_bad"]]
        wc = sum(p["web_clicks"] for p in both)
        site_share = (sum(p["ai_clicks"] for p in both) / wc) if wc else None
    quote_cut = max(0.15, 2 * site_share) if site_share is not None else None
    MIN_CLICKS = 5

    pre = date_info.get("pre_click_impr_share") or 0
    withhold = pre > 0.2 or (not ai["has_clicks"]) or total_ai_clicks == 0
    for p in pages.values():
        p["group"] = "small" if p["ai_impr"] < floor else "rest"
        p["vs"] = None
    for p in eligible:
        ctr = p["ctr"] or 0.0
        if p["type"] in ("home", "brand"):
            p["group"], p["vs"] = "brand", (ctr / site_ctr if site_ctr else None)
        elif withhold:
            continue
        elif p["type"] in MONEY:
            p["vs"] = ctr / site_ctr if site_ctr else None
            if site_ctr and ctr < site_ctr and p["ai_impr"] >= big_cut:
                p["group"] = "named"
        else:
            p["vs"] = ctr / content_ctr if content_ctr else None
            if content_ctr and p["ai_clicks"] >= MIN_CLICKS and ctr >= 3 * content_ctr:
                p["group"] = "newtopic"
            elif (quote_cut is not None and p["share"] is not None and not p["share_bad"] and p["ai_clicks"] >= MIN_CLICKS
                  and p["share"] >= quote_cut):
                p["group"] = "quoted"
            elif content_ctr and p["ai_impr"] >= big_cut and ctr <= 0.5 * content_ctr:
                p["group"] = "answered"
        toks, _ = tokens_of(short_name(p["path"]))
        p["basics"] = bool(set(toks) & BASICS_TOKENS)

    groups = {g[0]: [] for g in GROUPS}
    for p in eligible:
        if p["group"] in groups:
            groups[p["group"]].append(p)
    groups["named"].sort(key=lambda p: -p["ai_impr"])
    groups["quoted"].sort(key=lambda p: -(p["share"] or 0))
    groups["newtopic"].sort(key=lambda p: -(p["ctr"] or 0))
    groups["answered"].sort(key=lambda p: -p["ai_impr"])
    groups["brand"].sort(key=lambda p: -(p["ctr"] or 0))
    rest = sorted([p for p in eligible if p["group"] == "rest"], key=lambda p: -p["ai_impr"])

    money = [p for p in pages.values() if p["type"] in MONEY]
    money_impr_share = (sum(p["ai_impr"] for p in money) / total_ai_impr) if total_ai_impr else 0
    money_click_share = (sum(p["ai_clicks"] for p in money) / total_ai_clicks) if total_ai_clicks else 0

    stats = {"total_ai_clicks": total_ai_clicks, "total_ai_impr": total_ai_impr, "site_ctr": site_ctr,
             "content_ctr": content_ctr, "floor": floor, "big_cut": big_cut, "site_share": site_share,
             "quote_cut": quote_cut, "min_clicks": MIN_CLICKS, "pages": len(pages), "eligible": len(eligible),
             "small": len(small), "money_pages": len(money), "money_impr_share": money_impr_share,
             "money_click_share": money_click_share,
             "money_types": sorted({p["type"] for p in money}), "has_web": web_ok, "dates": date_info, "web_dates": web_info}
    stats["withheld"] = withhold
    summary = write_summary(groups, stats, web_ok)
    compare = pick_compare(eligible, big_cut, site_ctr, web_ok, MIN_CLICKS) if not withhold else None
    return {"pages": pages, "groups": groups, "rest": rest, "small": small, "stats": stats, "summary": summary,
            "warnings": warnings, "notes": notes, "brand": brand, "compare": compare}


def pick_compare(eligible, big_cut, site_ctr, web_ok, min_clicks, n=10):
    """The pages to open next: the most-clicked pages, and pages shown as much that AI rarely sends clicks to.

    Brand pages are left out of both lists: people already looking for you click them whatever the page says.
    """
    pool = [p for p in eligible if p["type"] not in ("home", "brand")]
    top = sorted([p for p in pool if p["ai_clicks"] > 0], key=lambda p: (-p["ai_clicks"], -p["ai_impr"]))[:n]
    top_ids = {id(p) for p in top}
    low = sorted([p for p in pool if id(p) not in top_ids and p["ai_impr"] >= big_cut and (p["ctr"] or 0.0) < site_ctr],
                 key=lambda p: ((p["ctr"] or 0.0), -p["ai_impr"]))[:n]
    # AI click rate above the page's click rate across all of Google. The all-Google rate already includes the AI
    # clicks, so a page above it gets a better click rate from AI answers than from the rest of Google.
    beats = []
    if web_ok:
        for p in pool:
            if p["web_impr"] and p["web_clicks"] and not p["share_bad"] and p["ai_clicks"] >= min_clicks:
                g = p["web_clicks"] / p["web_impr"]
                if p["ctr"] and p["ctr"] > g:
                    beats.append((p, g))
        beats.sort(key=lambda t: -(t[0]["ctr"] / t[1]))
    def mix(ps):
        c = {}
        for p in ps:
            c[TYPE_LABEL[p["type"]]] = c.get(TYPE_LABEL[p["type"]], 0) + 1
        return c
    tm, lm = mix(top), mix(low)
    mismatch = bool(top and low) and max(tm, key=tm.get) != max(lm, key=lm.get)
    return {"top": top, "low": low, "beats": beats, "top_mix": tm, "low_mix": lm, "mismatch": mismatch}


def write_summary(groups, s, web_ok):
    lines = []
    if s["total_ai_clicks"] == 0:
        return ["No AI clicks in this export yet, so the pages can't be sorted by clicks. See the warning below."]
    if s.get("withheld"):
        return ["Most of the AI impressions in this export come from before Google recorded AI clicks, so the pages "
                "aren't sorted yet. Export again from the date in the warning below and rerun."]
    if s["money_pages"] and s["money_impr_share"] >= 0.05:
        joiner = "but only" if s["money_click_share"] < s["money_impr_share"] else "and"
        names = [{"service": "service", "location": "location", "product": "product"}[t] for t in s["money_types"]]
        label = (", ".join(names[:-1]) + " and " + names[-1]) if len(names) > 1 else names[0]
        lines.append("%s pages get %s of your AI impressions %s %s of your AI clicks."
                     % (label.capitalize(), fmt_share(s["money_impr_share"]), joiner,
                        fmt_share(s["money_click_share"])))
    g = groups["named"]
    if g:
        a = g[0]
        t = "%s gets %s clicks from %s AI impressions" % (a["path"], fmt_n(a["ai_clicks"]), fmt_n(a["ai_impr"]))
        if len(g) > 1:
            b = g[1]
            t += ", and %s %s from %s" % (b["path"], fmt_n(b["ai_clicks"]), fmt_n(b["ai_impr"]))
        lines.append("Named, not clicked: %s. Being named in the answer is the win for these." % t)
    g = groups["quoted"]
    if g:
        with_pos = [p for p in g if p["position"]]
        lead = max(with_pos, key=lambda p: p["position"]) if with_pos else g[0]
        t = "%s" % lead["path"]
        if lead["position"] and lead["position"] > 10:
            t += " averages position %.1f in normal results, yet %s of its clicks come from AI" % (lead["position"], fmt_share(lead["share"]))
        else:
            t += " gets %s of its clicks from AI" % fmt_share(lead["share"])
        others = [p for p in g if p is not lead][:3]
        if others:
            t += ". AI also brings %s" % join_and(["%s of the clicks to %s" % (fmt_share(p["share"]), short_name(p["path"]))
                                                   if i == 0 else "%s to %s" % (fmt_share(p["share"]), short_name(p["path"]))
                                                   for i, p in enumerate(others)])
        lines.append("Quoted and clicked: %s." % t)
    elif not web_ok:
        lines.append("Quoted and clicked: add the normal Performance export (Pages, same dates) to find these.")
    g = groups["newtopic"]
    if g:
        lo, hi = min(p["ctr"] for p in g), max(p["ctr"] for p in g)
        rng = fmt_rate(lo) if abs(hi - lo) < 1e-9 else "%s to %s" % (fmt_rate(lo), fmt_rate(hi))
        xlo, xhi = round(lo / s["content_ctr"]), round(hi / s["content_ctr"])
        xs = ("%d" % xlo) if xlo == xhi else "%d to %d" % (xlo, xhi)
        lines.append("New-topic winners: %s get a %s AI click rate, against %s for your articles overall (%s times)."
                     % (join_and([short_name(p["path"]) for p in g[:4]]) + (" and %d more" % (len(g) - 4) if len(g) > 4 else ""),
                        rng, fmt_rate(s["content_ctr"]), xs))
    g = groups["answered"]
    if g:
        c, i = sum(p["ai_clicks"] for p in g), sum(p["ai_impr"] for p in g)
        lines.append("Answered in full: %s got %s clicks from %s AI impressions. The answer gives the basics, so "
                     "nobody needs to click." % (join_and([short_name(p["path"]) for p in g[:4]]) +
                                                 (" and %d more" % (len(g) - 4) if len(g) > 4 else ""),
                                                 fmt_n(c), fmt_n(i)))
    g = groups["brand"]
    if g:
        lines.append("Brand pages: %s. These readers are already asking about you."
                     % join_and(["%s gets %s" % (short_name(p["path"]), fmt_rate(p["ctr"])) for p in g[:3]]))
    return lines


# ---------------------------------------------------------------- output

def page_row(p, web_ok):
    row = [p["path"], TYPE_LABEL[p["type"]], fmt_n(p["ai_clicks"]), fmt_n(p["ai_impr"]), fmt_rate(p["ctr"]), fmt_x(p["vs"])]
    if web_ok:
        row += [fmt_n(p["web_clicks"]) if p["web_clicks"] is not None else "n/a", fmt_share(p["share"]),
                ("%.1f" % p["position"]) if p["position"] else "n/a"]
    return row


def headers(web_ok, vs_label):
    h = ["Page", "Type", "AI clicks", "AI impressions", "AI click rate", vs_label]
    if web_ok:
        h += ["All Google clicks", "AI share of clicks", "Position"]
    return h


COMPARE_INTRO = ("Open these pages and compare them. The first list is the pages AI answers send the most clicks to. "
                 "The second is pages shown at least as often that AI rarely sends clicks to. Brand pages are left out "
                 "of both, because people already looking for you click them whatever the page says.")


def compare_sections(res):
    """[(title, intro, header, rows)] for the pages-to-open lists."""
    c = res.get("compare")
    if not c:
        return []
    web_ok = res["stats"]["has_web"]
    out = []
    h = ["Page", "Type", "AI clicks", "AI impressions", "AI click rate"]
    row = lambda p: [p["path"], TYPE_LABEL[p["type"]], fmt_n(p["ai_clicks"]), fmt_n(p["ai_impr"]), fmt_rate(p["ctr"])]
    out.append(("Most AI clicks (%d)" % len(c["top"]), COMPARE_INTRO, h, [row(p) for p in c["top"]]))
    note = ("Shown at least %s times in AI answers, with an AI click rate below your site average, lowest first." % fmt_n(res["stats"]["big_cut"]))
    if c["mismatch"]:
        note += (" The two lists hold mostly different page types, so compare pages of the same type with each "
                 "other, or the difference you find may just be the page type.")
    out.append(("Shown a lot, rarely clicked (%d)" % len(c["low"]), note, h, [row(p) for p in c["low"]]))
    if web_ok:
        hb = h + ["Click rate across all of Google"]
        out.append(("AI beats the rest of Google (%d)" % len(c["beats"]),
                    "Pages with at least %d AI clicks whose AI click rate is above their click rate across all of "
                    "Google. The all-Google rate already includes the AI clicks, so these pages get a better click "
                    "rate from AI answers than from normal results." % res["stats"]["min_clicks"],
                    hb, [row(p) + [fmt_rate(g)] for p, g in c["beats"][:15]]))
    return out


VS = {"named": "vs site average", "brand": "vs site average", "quoted": "vs article average",
      "newtopic": "vs article average", "answered": "vs article average", "rest": "vs its average"}


def how_text(s):
    t = [
        "Averages come from your own site: your AI click rate overall is %s, and %s for articles (blog posts and "
        "other non-service pages)." % (fmt_rate(s["site_ctr"]), fmt_rate(s["content_ctr"])),
        "Pages with fewer than %s AI impressions are left out of the groups so one or two clicks don't swing the result "
        "(%d pages)." % (fmt_n(s["floor"]), s["small"]),
        "\"Shown a lot\" means at least %s AI impressions, the middle page on your site." % fmt_n(s["big_cut"]),
        "Named, not clicked: a service, location or product page shown a lot, with an AI click rate below your site average.",
        "New-topic winners: an article with at least %d AI clicks and an AI click rate at least 3 times your article average." % s["min_clicks"],
    ]
    if s["quote_cut"] is not None:
        t.append("Quoted and clicked: an article where AI clicks are at least %s of all its Google clicks (twice your "
                 "site's %s, and never under 15%%), with at least %d AI clicks. AI share of clicks = clicks in the AI "
                 "report divided by clicks in the normal Performance report (Web) for the same page and dates, because "
                 "Google counts AI clicks in both." % (fmt_share(s["quote_cut"]), fmt_share(s["site_share"]), s["min_clicks"]))
    else:
        t.append("Quoted and clicked needs the normal Performance export for the same dates, so it's empty here.")
    t += ["Answered in full: an article shown a lot, with an AI click rate at half your article average or less.",
          "Brand pages: the home page, about, careers, case studies and contact, whatever their numbers.",
          "Page types come from the URL. If one is wrong, tell Claude in one line, for example \"/solutions/ pages are "
          "service pages\", and it reruns with --map \"/solutions/*=service\"."]
    return t


CAVEATS = [
    "Google's report doesn't split AI Overviews from AI Mode, so neither can this.",
    "It has no queries or positions. Position here comes from the normal Performance report, for all searches to "
    "that page, not just the ones with an AI answer.",
    "Google added AI clicks on 1 Dec 2026 and fills them in for past dates. If some days show impressions with no "
    "clicks, those days understate the click rates.",
    "Search Console exports stop at 1,000 rows, so a big site's smallest pages are left out.",
]


def md_table(h, rows):
    out = ["| " + " | ".join(h) + " |", "|" + "|".join(["---"] + ["---:"] * (len(h) - 1)) + "|"]
    for r in rows:
        out.append("| " + " | ".join(str(c).replace("|", "\\|") for c in r) + " |")
    return "\n".join(out)


def render_md(res, site_label):
    s, web_ok = res["stats"], res["stats"]["has_web"]
    o = ["# Which pages AI sends you clicks from", ""]
    o.append("%s. %s AI clicks from %s AI impressions across %d pages." % (
        site_label, fmt_n(s["total_ai_clicks"]), fmt_n(s["total_ai_impr"]), s["pages"]))
    o += ["", "## The short version", ""] + ["- " + l for l in res["summary"]]
    if res["warnings"]:
        o += ["", "## Check this first", ""] + ["- " + w for w in res["warnings"]]
    for key, title, what, do in GROUPS:
        g = res["groups"][key]
        o += ["", "## %s (%d)" % (title, len(g)), "", what, "", "**Do:** " + do, ""]
        o.append(md_table(headers(web_ok, VS[key]), [page_row(p, web_ok) for p in g]) if g else "_No pages in this group._")
    if res["rest"]:
        o += ["", "## The rest (%d)" % len(res["rest"]), "", "Pages above the floor that don't stand out either way.", ""]
        o.append(md_table(headers(web_ok, "vs its average"), [page_row(p, web_ok) for p in res["rest"][:50]]))
        if len(res["rest"]) > 50:
            o.append("\n%d more in pages.csv." % (len(res["rest"]) - 50))
    for title, intro, h, rows in compare_sections(res):
        o += ["", "## " + title, "", intro, ""]
        o.append(md_table(h, rows) if rows else "_No pages in this list._")
    o += ["", "## How the groups are worked out", ""] + ["- " + t for t in how_text(s)]
    o += ["", "## What this report can't tell you", ""] + ["- " + c for c in CAVEATS]
    if res["notes"]:
        o += ["", "## Notes on your files", ""] + ["- " + n for n in res["notes"]]
    return clean("\n".join(o) + "\n")


CSS = """
:root{--ink:#14123a;--muted:#5b5a78;--line:#e6e5f0;--bg:#f7f7fb;--accent:#4b3fe0;--warn:#fff4d6;--warnline:#e8c15a}
*{box-sizing:border-box}body{margin:0;font:16px/1.55 -apple-system,Segoe UI,Roboto,Helvetica,Arial,sans-serif;color:var(--ink);background:var(--bg)}
.wrap{max-width:1080px;margin:0 auto;padding:32px 20px 60px}
h1{font-size:30px;line-height:1.2;margin:0 0 6px}h2{font-size:21px;margin:0 0 6px}.sub{color:var(--muted);margin:0 0 24px}
.card{background:#fff;border:1px solid var(--line);border-radius:14px;padding:22px 24px;margin:0 0 18px}
.short li{margin:0 0 8px}.warn{background:var(--warn);border-color:var(--warnline)}
.do{background:#f1f0ff;border-radius:10px;padding:10px 14px;margin:10px 0 14px}.do b{color:var(--accent)}
.count{display:inline-block;background:var(--ink);color:#fff;border-radius:99px;padding:1px 10px;font-size:13px;margin-left:8px;vertical-align:3px}
.tbl{overflow-x:auto}table{border-collapse:collapse;width:100%;font-size:14px}
th,td{padding:8px 10px;border-bottom:1px solid var(--line);text-align:right;white-space:nowrap}
th{font-size:12px;text-transform:uppercase;letter-spacing:.04em;color:var(--muted);font-weight:600}
td:first-child,th:first-child,td:nth-child(2),th:nth-child(2){text-align:left}td:first-child{white-space:normal;word-break:break-all;font-weight:600}
.empty{color:var(--muted);font-style:italic}.small{font-size:14px;color:var(--muted)}ul{padding-left:20px}
@media(max-width:640px){h1{font-size:24px}.card{padding:16px}}
"""


def html_table(h, rows):
    t = ["<div class=tbl><table><thead><tr>"] + ["<th>%s</th>" % html.escape(c) for c in h] + ["</tr></thead><tbody>"]
    for r in rows:
        t.append("<tr>" + "".join("<td>%s</td>" % html.escape(str(c)) for c in r) + "</tr>")
    t.append("</tbody></table></div>")
    return "".join(t)


def render_html(res, site_label):
    s, web_ok = res["stats"], res["stats"]["has_web"]
    e = html.escape
    o = ["<!doctype html><html lang=en-AU><head><meta charset=utf-8><meta name=viewport content='width=device-width,initial-scale=1'>",
         "<title>Which pages AI sends you clicks from</title><style>%s</style></head><body><div class=wrap>" % CSS,
         "<h1>Which pages AI sends you clicks from</h1>",
         "<p class=sub>%s. %s AI clicks from %s AI impressions across %d pages.</p>" % (
             e(site_label), fmt_n(s["total_ai_clicks"]), fmt_n(s["total_ai_impr"]), s["pages"]),
         "<div class=card><h2>The short version</h2><ul class=short>%s</ul></div>" % "".join("<li>%s</li>" % e(l) for l in res["summary"])]
    if res["warnings"]:
        o.append("<div class='card warn'><h2>Check this first</h2><ul>%s</ul></div>" % "".join("<li>%s</li>" % e(w) for w in res["warnings"]))
    for key, title, what, do in GROUPS:
        g = res["groups"][key]
        o.append("<div class=card id=%s><h2>%s<span class=count>%d</span></h2><p>%s</p><div class=do><b>Do:</b> %s</div>%s</div>" % (
            key, e(title), len(g), e(what), e(do),
            html_table(headers(web_ok, VS[key]), [page_row(p, web_ok) for p in g]) if g else "<p class=empty>No pages in this group.</p>"))
    if res["rest"]:
        more = ("<p class=small>%d more in pages.csv.</p>" % (len(res["rest"]) - 50)) if len(res["rest"]) > 50 else ""
        o.append("<div class=card><h2>The rest<span class=count>%d</span></h2><p class=small>Pages above the floor that don't stand out either way.</p>%s%s</div>" % (
            len(res["rest"]), html_table(headers(web_ok, "vs its average"), [page_row(p, web_ok) for p in res["rest"][:50]]), more))
    for title, intro, h, rows in compare_sections(res):
        o.append("<div class=card><h2>%s</h2><p class=small>%s</p>%s</div>" % (
            e(title), e(intro), html_table(h, rows) if rows else "<p class=empty>No pages in this list.</p>"))
    o.append("<div class=card><h2>How the groups are worked out</h2><ul>%s</ul></div>" % "".join("<li>%s</li>" % e(t) for t in how_text(s)))
    o.append("<div class=card><h2>What this report can't tell you</h2><ul>%s</ul></div>" % "".join("<li>%s</li>" % e(c) for c in CAVEATS))
    if res["notes"]:
        o.append("<div class=card><h2>Notes on your files</h2><ul class=small>%s</ul></div>" % "".join("<li>%s</li>" % e(n) for n in res["notes"]))
    o.append("<p class=small>Made with the AI Clicks Sorter Claude skill from Hawk Academy.</p></div></body></html>")
    return clean("".join(o))


def clean(text):
    return text.replace("—", " - ").replace("–", " - ")


def write_outputs(res, out_dir, site_label):
    os.makedirs(out_dir, exist_ok=True)
    with open(os.path.join(out_dir, "report.md"), "w", encoding="utf-8") as f:
        f.write(render_md(res, site_label))
    with open(os.path.join(out_dir, "report.html"), "w", encoding="utf-8") as f:
        f.write(render_html(res, site_label))
    with open(os.path.join(out_dir, "pages.csv"), "w", encoding="utf-8", newline="") as f:
        w = csv.writer(f)
        w.writerow(["page", "type", "type_reason", "group", "ai_clicks", "ai_impressions", "ai_click_rate",
                    "all_google_clicks", "ai_share_of_clicks", "position"])
        for p in sorted(res["pages"].values(), key=lambda p: -p["ai_impr"]):
            w.writerow([p["url"], p["type"], p["type_why"], GROUP_TITLE.get(p["group"], p["group"]), int(p["ai_clicks"]),
                        int(p["ai_impr"]), "" if p["ctr"] is None else round(p["ctr"], 6),
                        "" if p["web_clicks"] is None else int(p["web_clicks"]),
                        "" if p["share"] is None else round(p["share"], 4),
                        "" if not p["position"] else round(p["position"], 1)])
    summ = {"summary": res["summary"], "warnings": res["warnings"], "notes": res["notes"],
            "stats": res["stats"],
            "groups": {k: [p["path"] for p in v] for k, v in res["groups"].items()},
            "rest": [p["path"] for p in res["rest"]], "small": [p["path"] for p in res["small"]],
            "types": {p["path"]: p["type"] for p in res["pages"].values()}}
    c = res.get("compare")
    if c:
        brief = lambda p: {"url": p["url"], "path": p["path"], "type": p["type"], "ai_clicks": int(p["ai_clicks"]),
                           "ai_impressions": int(p["ai_impr"]), "ai_click_rate": round(p["ctr"] or 0, 6)}
        summ["compare"] = {"top": [brief(p) for p in c["top"]], "low": [brief(p) for p in c["low"]],
                           "ai_beats_google": [dict(brief(p), all_google_click_rate=round(g, 6)) for p, g in c["beats"]],
                           "type_mix": {"top": c["top_mix"], "low": c["low_mix"]}, "mismatch": c["mismatch"]}
    with open(os.path.join(out_dir, "summary.json"), "w", encoding="utf-8") as f:
        json.dump(summ, f, indent=2, default=str)


def compare_print(res):
    c = res.get("compare")
    if not c:
        return []
    line = lambda p: "- %s (%s): %s AI clicks, %s AI impressions, %s" % (
        p["url"], TYPE_LABEL[p["type"]], fmt_n(p["ai_clicks"]), fmt_n(p["ai_impr"]), fmt_rate(p["ctr"]))
    out = ["", "PAGES TO OPEN: MOST AI CLICKS"] + [line(p) for p in c["top"]]
    out += ["", "PAGES TO OPEN: SHOWN A LOT, RARELY CLICKED"] + [line(p) for p in c["low"]]
    if c["mismatch"]:
        out.append("- Note: the two lists hold mostly different page types. Compare like with like.")
    if c["beats"]:
        out += ["", "AI BEATS THE REST OF GOOGLE: %d pages (see the report)" % len(c["beats"])]
    return out


def main(argv=None):
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument("--ai", nargs="+", required=True, help="Generative AI report export: zip, folder, CSVs or .xlsx")
    ap.add_argument("--web", nargs="+", help="Optional: the normal Performance report export (Web, same dates)")
    ap.add_argument("--brand", help="Brand name, to spot brand pages by URL")
    ap.add_argument("--site", help="Label for the report header, e.g. the domain")
    ap.add_argument("--map", action="append", default=[], help='Fix a page type: "/solutions/*=service" (repeatable)')
    ap.add_argument("--min-impressions", type=int, help="Floor for the groups (default: 0.1%% of AI impressions, min 100)")
    ap.add_argument("--force", action="store_true", help="Run even if the AI file looks like the normal report")
    ap.add_argument("--out", default="ai-clicks-report")
    a = ap.parse_args(argv)

    ai = load_export(a.ai, "AI")
    if ai["has_position"] and not a.force:
        raise SystemExit("The file passed as --ai has a Position column, so it looks like the normal Performance report, "
                         "not the Generative AI report (which has no positions). Pass it as --web, and export the "
                         "Generative AI report for --ai. Use --force if you're sure.")
    web = load_export(a.web, "normal Performance") if a.web else None
    res = sort_pages(ai, web, a.brand, parse_maps(a.map), a.min_impressions)
    site = a.site or (urlsplit(next(iter(res["pages"].values()))["url"]).netloc if res["pages"] else "Your site")
    d = res["stats"]["dates"]
    label = site or "Your site"
    if d:
        label += ", %s to %s" % (fmt_date(dt.date.fromisoformat(d["start"])), fmt_date(dt.date.fromisoformat(d["end"])))
    write_outputs(res, a.out, label)
    print(clean("\n".join(["SUMMARY"] + ["- " + l for l in res["summary"]] +
                          (["", "CHECK FIRST"] + ["- " + w for w in res["warnings"]] if res["warnings"] else []) +
                          ["", "GROUPS"] + ["- %s: %d" % (t, len(res["groups"][k])) for k, t, _, _ in GROUPS] +
                          ["- The rest: %d, too small to call: %d" % (len(res["rest"]), len(res["small"]))] +
                          compare_print(res) +
                          ["", "Wrote %s (report.html, report.md, pages.csv, summary.json)" % os.path.abspath(a.out)])))
    return res


if __name__ == "__main__":
    main()
