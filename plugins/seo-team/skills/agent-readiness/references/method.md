# Method

## Fetch raw, before JavaScript

    curl -sSL -o raw.html -w 'status=%{http_code} ttfb=%{time_starttransfer}s total=%{time_total}s bytes=%{size_download} redirects=%{num_redirects}\n' "<URL>"

Bare, no browser headers. That is what a plain agent fetch looks like. Then repeat with a browser
user agent. **A page that needs browser headers to return 200 is already a finding.**

## Fetch rendered

Use the browser tool, or any headless render. Compare the two. The question to answer is simple:
**is the target fact in `raw.html`?**

    grep -io "<the fact>" raw.html

If grep finds nothing, the six non-rendering assistants cannot see it. That is a 0 on the raw-HTML
anchor regardless of how the page looks.

## robots.txt

    curl -s "<origin>/robots.txt"

Check each by name: `GPTBot`, `OAI-SearchBot`, `ChatGPT-User`, `ClaudeBot`, `PerplexityBot`,
`Google-Extended`, `CCBot`, `Applebot-Extended`, `Bytespider`, `meta-externalagent`.

Note which are blocked and whether the block looks deliberate. Retrieval crawlers and training
crawlers are different agents, and blocking a retrieval crawler removes you from answers without
protecting anything.

## Measuring token cost

Bytes over the wire is the honest proxy. Roughly four characters per token for English HTML, so
divide the byte count by four for an order-of-magnitude estimate and say it is an estimate. Also
record the ratio of answer-bearing text to total page bytes, because that ratio is what an agent
actually pays for.

## Measuring time

Take `time_starttransfer` from the curl above for TTFB and `time_total` for the full retrieval.
Note whether a render pass was needed, since that adds a second round trip the assistant may not
make at all.

## Sandbox caveat

Some environments route outbound requests through an allowlist proxy. When that happens `curl`
returns `status=000` or a 403 from the proxy after CONNECT. **That is your network, not the target
page. Do not score the page as blocked.** Confirm with the browser tool before recording a
reachability failure, and say in the output which tool produced the measurement.

## What not to do

- Do not score from the rendered view alone. That is the failure this skill exists to catch.
- Do not accept "the price is on the page" without grepping for it in the raw HTML.
- Do not infer robots policy from the presence of a `robots.txt`. Read it.
- Do not report an estimate as a measurement. Label estimates.
