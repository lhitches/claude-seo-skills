#!/usr/bin/env python3
"""Search Everywhere Gaps - public data collector.

Pulls who shows up for ONE search intent on each platform, using only public,
logged-out pages. No paid keys needed. Optional: YOUTUBE_API_KEY.

Rules baked in:
  - never logs in, never sends cookies from a browser profile
  - if a page answers with a CAPTCHA, consent wall, login wall or error,
    that platform is marked "couldnt_check" and we move on (no retries around it)
  - one request per source, short pause between requests

Usage:
  python collect.py --intent "best hiking boots for wide feet" --market AU \
      --brand "Tarnwood Outdoor Co." --domain tarnwoodoutdoor.com.au \
      --handles tarnwoodoutdoor --out raw/

Writes one JSON file per platform plus collect-log.txt into --out.
Python 3.8+, standard library only (uses requests if installed).
"""
import argparse, base64, html, json, os, re, sys, time, urllib.parse

try:
    import requests  # optional
except Exception:  # pragma: no cover
    requests = None
import urllib.request

UA = ("Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36 "
      "(KHTML, like Gecko) Chrome/124.0 Safari/537.36")
MARKETS = {  # market code -> (bing mkt, ddg kl, youtube gl, reddit/geo hint)
    "AU": ("en-AU", "au-en", "AU"), "UK": ("en-GB", "uk-en", "GB"),
    "US": ("en-US", "us-en", "US"), "NZ": ("en-NZ", "nz-en", "NZ"),
    "CA": ("en-CA", "ca-en", "CA"),
}
BLOCK_MARKERS = ["captcha", "unusual traffic", "are you a robot", "verify you are human",
                 "consent.youtube.com", "before you continue", "cf-challenge",
                 "please log in", "log in to continue", "anomaly-modal"]
LOG = []


def log(msg):
    line = time.strftime("%H:%M:%S ") + msg
    LOG.append(line)
    print(line, flush=True)


def get(url, accept_json=False):
    headers = {"User-Agent": UA, "Accept-Language": "en-AU,en;q=0.9",
               "Accept": "application/json" if accept_json else "text/html,*/*"}
    try:
        if requests:
            r = requests.get(url, headers=headers, timeout=20)
            return r.status_code, r.text
        req = urllib.request.Request(url, headers=headers)
        with urllib.request.urlopen(req, timeout=20) as resp:
            return resp.status, resp.read().decode("utf-8", "replace")
    except Exception as e:  # network error, HTTP error
        code = getattr(e, "code", 0)
        return code, str(e)


def blocked(status, body):
    if status != 200:
        return f"HTTP {status}"
    low = body[:200000].lower()
    for m in BLOCK_MARKERS:
        if m in low:
            return f"block marker '{m}'"
    return None


STOP = {"best", "for", "the", "a", "an", "in", "of", "to", "top", "and", "with", "how", "what",
        "is", "are", "my", "near", "me", "vs", "on", "site", "australia", "uk", "nz"}


def looks_unrelated(query, results):
    """Search engines sometimes serve junk to automated clients (seen on Bing, Nov 2026:
    dictionary pages for 'best ...'). If under half the results share 2+ content words
    with the query, treat the platform as couldn't check rather than trust it."""
    words = [w for w in re.findall(r"[a-z0-9]+", query.lower().split(" site:")[0]) if w not in STOP]
    if not words or not results:
        return False
    need = min(2, len(words))
    good = 0
    for x in results:
        blob = (x.get("title", "") + " " + x.get("snippet", "") + " " + x.get("url", "")).lower()
        if sum(1 for w in words if w.rstrip("s") in blob) >= need:
            good += 1
    return good < max(1, len(results) // 2)


def strip(s):
    return html.unescape(re.sub(r"<[^>]+>", "", s or "")).strip()


def host(url):
    try:
        h = urllib.parse.urlparse(url).netloc.lower()
        return h[4:] if h.startswith("www.") else h
    except Exception:
        return ""


# ---------------------------------------------------------------- web search
def bing(query, market, n=10):
    mkt = MARKETS.get(market, MARKETS["AU"])[0]
    cc = market if market in MARKETS else "AU"
    url = ("https://www.bing.com/search?" +
           urllib.parse.urlencode({"q": query, "mkt": mkt, "cc": cc, "setlang": "en"}))
    st, body = get(url)
    why = blocked(st, body)
    if why:
        return {"status": "couldnt_check", "reason": why, "source_url": url, "results": []}
    out = []
    for block in re.findall(r'<li class="b_algo".*?</li>', body, re.S):
        m = re.search(r'<h2[^>]*>\s*<a[^>]+href="([^"]+)"[^>]*>(.*?)</a>', block, re.S)
        if not m:
            continue
        href = html.unescape(m.group(1))
        if "bing.com/ck/a" in href:  # decode Bing redirect wrapper
            q = urllib.parse.parse_qs(urllib.parse.urlparse(href).query)
            u = (q.get("u") or [""])[0]
            if u.startswith("a1"):
                try:
                    pad = u[2:] + "=" * (-len(u[2:]) % 4)
                    href = base64.urlsafe_b64decode(pad).decode("utf-8", "replace")
                except Exception:
                    pass
        snip = re.search(r'<p[^>]*>(.*?)</p>', block, re.S)
        out.append({"rank": len(out) + 1, "title": strip(m.group(2)), "url": href,
                    "site": host(href), "snippet": strip(snip.group(1))[:220] if snip else ""})
        if len(out) >= n:
            break
    if not out:
        return {"status": "couldnt_check", "reason": "no parsable results", "source_url": url, "results": []}
    if looks_unrelated(query, out):
        return {"status": "couldnt_check", "reason": "results unrelated to the query (engine served junk to a script)",
                "source_url": url, "results": [], "discarded": out}
    return {"status": "ok", "engine": "bing", "source_url": url, "results": out}


def ddg(query, market, n=10):
    kl = MARKETS.get(market, MARKETS["AU"])[1]
    url = "https://html.duckduckgo.com/html/?" + urllib.parse.urlencode({"q": query, "kl": kl})
    st, body = get(url)
    why = blocked(st, body)
    if why:
        return {"status": "couldnt_check", "reason": why, "source_url": url, "results": []}
    out = []
    for m in re.finditer(r'<a[^>]+class="result__a"[^>]+href="([^"]+)"[^>]*>(.*?)</a>', body, re.S):
        href = html.unescape(m.group(1))
        if "uddg=" in href:
            href = urllib.parse.parse_qs(urllib.parse.urlparse(href).query).get("uddg", [href])[0]
        if "duckduckgo.com/y.js" in href:  # ads
            continue
        out.append({"rank": len(out) + 1, "title": strip(m.group(2)), "url": href, "site": host(href)})
        if len(out) >= n:
            break
    if not out:
        return {"status": "couldnt_check", "reason": "no parsable results", "source_url": url, "results": []}
    if looks_unrelated(query, out):
        return {"status": "couldnt_check", "reason": "results unrelated to the query", "source_url": url,
                "results": [], "discarded": out}
    return {"status": "ok", "engine": "duckduckgo", "source_url": url, "results": out}


def web(query, market, n=10):
    """Bing first, DuckDuckGo as fallback."""
    r = bing(query, market, n)
    if r["status"] != "ok":
        log(f"  Bing couldn't be checked ({r['reason']}), trying DuckDuckGo")
        time.sleep(1.5)
        r2 = ddg(query, market, n)
        r2["fallback_from"] = r
        return r2
    return r


# ---------------------------------------------------------------- YouTube
def youtube(query, market, n=10):
    key = os.environ.get("YOUTUBE_API_KEY")
    gl = MARKETS.get(market, MARKETS["AU"])[2]
    if key:
        url = ("https://www.googleapis.com/youtube/v3/search?" + urllib.parse.urlencode(
            {"part": "snippet", "q": query, "type": "video", "maxResults": n, "regionCode": gl, "key": key}))
        st, body = get(url, accept_json=True)
        if st == 200:
            items = json.loads(body).get("items", [])
            res = [{"rank": i + 1, "title": it["snippet"]["title"],
                    "url": "https://www.youtube.com/watch?v=" + it["id"]["videoId"],
                    "channel": it["snippet"]["channelTitle"],
                    "published": it["snippet"]["publishedAt"][:10]} for i, it in enumerate(items)]
            return {"status": "ok", "engine": "youtube-data-api",
                    "source_url": url.split("&key=")[0], "results": res}
        log(f"  YouTube API key failed (HTTP {st}), falling back to public results page")
    url = "https://www.youtube.com/results?" + urllib.parse.urlencode(
        {"search_query": query, "gl": gl, "hl": "en"})
    st, body = get(url)
    why = blocked(st, body)
    if why:
        return {"status": "couldnt_check", "reason": why, "source_url": url, "results": []}
    m = re.search(r"var ytInitialData\s*=\s*(\{.*?\});\s*</script>", body, re.S)
    if not m:
        return {"status": "couldnt_check", "reason": "no ytInitialData on page", "source_url": url, "results": []}
    try:
        data = json.loads(m.group(1))
    except Exception as e:
        return {"status": "couldnt_check", "reason": f"bad JSON {e}", "source_url": url, "results": []}
    out = []

    def walk(o):
        if len(out) >= n:
            return
        if isinstance(o, dict):
            if "videoRenderer" in o:
                v = o["videoRenderer"]
                title = "".join(r.get("text", "") for r in v.get("title", {}).get("runs", []))
                chan = "".join(r.get("text", "") for r in v.get("ownerText", {}).get("runs", []))
                views = v.get("viewCountText", {}).get("simpleText", "")
                pub = v.get("publishedTimeText", {}).get("simpleText", "")
                length = v.get("lengthText", {}).get("simpleText", "")
                out.append({"rank": len(out) + 1, "title": title,
                            "url": "https://www.youtube.com/watch?v=" + v.get("videoId", ""),
                            "channel": chan, "views": views, "published": pub, "length": length})
                return
            for val in o.values():
                walk(val)
        elif isinstance(o, list):
            for val in o:
                walk(val)

    walk(data)
    if not out:
        return {"status": "couldnt_check", "reason": "no videos parsed", "source_url": url, "results": []}
    return {"status": "ok", "engine": "youtube-public-results", "source_url": url, "results": out}


# ---------------------------------------------------------------- Reddit
def reddit(query, market, n=10):
    url = "https://www.reddit.com/search.json?" + urllib.parse.urlencode(
        {"q": query, "sort": "relevance", "t": "all", "limit": n, "type": "link"})
    st, body = get(url, accept_json=True)
    if st == 200 and body.lstrip().startswith("{"):
        try:
            kids = json.loads(body)["data"]["children"]
            res = [{"rank": i + 1, "title": k["data"]["title"],
                    "url": "https://www.reddit.com" + k["data"]["permalink"],
                    "subreddit": "r/" + k["data"]["subreddit"],
                    "comments": k["data"].get("num_comments"), "score": k["data"].get("score")}
                   for i, k in enumerate(kids)]
            if res:
                return {"status": "ok", "engine": "reddit-public-json", "source_url": url, "results": res}
        except Exception:
            pass
    log(f"  Reddit public search couldn't be checked (HTTP {st}), using site:reddit.com web search")
    time.sleep(1.5)
    r = web(f"{query} site:reddit.com", market, n)
    r["engine"] = r.get("engine", "") + " site:reddit.com"
    r["direct_attempt"] = {"source_url": url, "http": st}
    return r


# ---------------------------------------------------------------- site: searches
def site_search(query, market, site, n=10):
    r = web(f"{query} site:{site}", market, n)
    if r["status"] == "ok":
        r["results"] = [x for x in r["results"] if site.split("/")[0] in x["site"]]
        r["engine"] = r.get("engine", "") + f" site:{site}"
        if not r["results"]:
            r["status"] = "couldnt_check"
            r["reason"] = f"no {site} results came back, so absence can't be confirmed"
    return r


def brand_hits(res, brand, domain, handles):
    keys = [k.lower() for k in [brand, domain] + handles if k]
    short = brand.lower().replace(" co.", "").replace(" pty ltd", "").strip() if brand else ""
    if short:
        keys.append(short)
    hits = []
    for x in res.get("results", []):
        blob = json.dumps(x).lower()
        if any(k and k in blob for k in keys):
            hits.append(x.get("rank"))
    return hits


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--intent", required=True)
    ap.add_argument("--market", default="AU")
    ap.add_argument("--brand", default="")
    ap.add_argument("--domain", default="")
    ap.add_argument("--handles", nargs="*", default=[])
    ap.add_argument("--forums", nargs="*",
                    default=["whirlpool.net.au", "bushwalk.com", "productreview.com.au"],
                    help="forum/community sites to check with site: searches")
    ap.add_argument("--out", default="raw")
    ap.add_argument("--only", nargs="*", default=[], help="limit to these platforms")
    a = ap.parse_args()
    os.makedirs(a.out, exist_ok=True)
    q = a.intent
    geo = {"AU": "australia", "UK": "uk", "NZ": "nz", "CA": "canada"}.get(a.market, "")
    plan = [
        ("web", "Web results (Bing, Google proxy)", lambda: web(q, a.market)),
        ("youtube", "YouTube", lambda: youtube(q, a.market)),
        ("reddit", "Reddit", lambda: reddit(q, a.market)),
        ("instagram", "Instagram (site: search)", lambda: site_search(q, a.market, "instagram.com")),
        ("tiktok", "TikTok (site: search)", lambda: site_search(q, a.market, "tiktok.com")),
    ]
    for f in a.forums:
        plan.append((f"forum_{f.split('.')[0]}", f"Forum: {f}",
                     (lambda f=f: site_search(f"{q} {geo}".strip() if "whirlpool" not in f else q, a.market, f))))
    for key, label, fn in plan:
        if a.only and key not in a.only and not any(key.startswith(o) for o in a.only):
            continue
        log(f"Checking {label} for '{q}' ({a.market})...")
        res = fn()
        res["platform"] = key
        res["label"] = label
        res["query"] = q
        res["checked_at"] = time.strftime("%Y-%m-%dT%H:%M:%S%z")
        res["brand_hit_ranks"] = brand_hits(res, a.brand, a.domain, a.handles)
        with open(os.path.join(a.out, f"{key}.json"), "w", encoding="utf-8") as fh:
            json.dump(res, fh, indent=2, ensure_ascii=False)
        if res["status"] == "ok":
            top = res["results"][:10]
            who = ", ".join((x.get("channel") or x.get("subreddit") or x.get("site") or "?") for x in top[:5])
            log(f"  ok: {len(top)} results. Top: {who}. Brand in results: "
                f"{res['brand_hit_ranks'] or 'none'}")
        else:
            log(f"  couldn't check: {res.get('reason')}. Use Claude's WebSearch for this one.")
        time.sleep(2)
    with open(os.path.join(a.out, "collect-log.txt"), "w", encoding="utf-8") as fh:
        fh.write("\n".join(LOG) + "\n")


if __name__ == "__main__":
    main()
