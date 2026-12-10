---
name: agentic-search-checklist
description: Checks whether a website is ready for AI agents and agentic search. Runs 33 checks under six questions (can an AI get in, find your pages, read them, know who you are, pick you, finish a task), reports pass or fail with evidence for each, and gives the fix and a free Hawk Academy tool. Use when someone asks if their site is ready for AI agents, agentic search or AI shopping.
---

# Agentic Search Checklist

From Hawk Academy (https://hawkacademy.co/resources/agentic-search-checklist), by Lawrence Hitches, 10 December 2026.

## How to run it

1. Ask for the website address, and whether the business sells or books online. If it does not, skip question 6.
2. Fetch the homepage, robots.txt, the sitemap and two or three important pages. Read only public pages.
3. Work through the questions in order. For each check, report PASS, FAIL or CAN'T TELL, with the evidence you saw (a line from robots.txt, a status code, a missing tag). Never guess: if you could not see it, say CAN'T TELL and name the tool that can.
4. Finish with the failed "Do now" checks first, then "Do next", each with one plain fix.

## Rules

- Plain words. The reader is a business owner, so define any technical term in the sentence that uses it.
- AI agents acting for a person are still rare (Hawk Academy's logs: 7 verified requests out of 25,381 AI bot requests, 10 Sep to 9 Dec 2026). Put getting in, being found and being read ahead of checkout work.
- llms.txt is optional. Across 600+ websites studied, sites with one got the same AI visits as sites without.
- Do not tell anyone to block AI search bots. Blocking training bots is the owner's choice.

## 1. Can an AI get into your website?

An AI gets into your website only if your robots.txt, your firewall and your server all let it through.

- [Do now] **Robots.txt lets AI search bots in.** Test: open yoursite.com/robots.txt and look for a Disallow: / under any AI bot name. GPTBot is OpenAI's training bot, OAI-SearchBot is ChatGPT's search bot, ClaudeBot is Anthropic's bot and PerplexityBot is Perplexity's (AI crawlers explained). Tool: Robots.txt Tester (https://hawkacademy.co/seo-tools/robots-txt-tester/).
- [Do now] **Your firewall or CDN lets them through.** A CDN is the network that serves your site quickly around the world. Some CDNs and security plugins block AI bots without telling you. The checker requests your site as each bot does. Tool: AI Crawler Access Checker (https://hawkacademy.co/seo-tools/ai-crawler-access-checker/).
- [Do next] **You have decided on training bots and search bots separately.** A training bot collects pages to build AI models. A search bot fetches pages to answer a question now, often with a link back to you. You can block one and allow the other. Tool: AI crawlers explained (https://hawkacademy.co/glossary/ai-crawlers).
- [Do now] **Live pages return 200 and dead pages return 404.** These are status codes, the number a server sends back with every page. A page that says "not found" but sends 200 is a soft 404, and it wastes a bot's visit. Tool: Redirect Checker (https://hawkacademy.co/seo-tools/redirect-checker/).
- [Do next] **Bots can request pages at a normal pace.** In our logs, 1,527 requests got a 429, the code for "too many requests". Ask your host whether its rate limits treat verified AI bots differently. Tool: Is My Page Speed Really a Problem? (https://hawkacademy.co/seo-tools/is-my-page-speed-really-a-problem/).

## 2. Can it find your pages?

An AI finds your pages through your sitemap, your internal links and the absence of anything telling it to stay away.

- [Do now] **Your sitemap is listed in robots.txt and has real update dates.** Test: look for a Sitemap: line in robots.txt, then open the file and check the lastmod dates vary from page to page. Tool: Sitemap Generator (https://hawkacademy.co/seo-tools/sitemap-generator/).
- [Do now] **Every important page is linked from another page.** A page nothing links to is an orphan page, and bots rarely find it. Tool: Internal Link Checker (https://hawkacademy.co/seo-tools/internal-link-checker/).
- [Do now] **No important page carries a stray noindex.** Noindex is a tag that tells search engines to leave a page out. It often survives from a staging site. Tool: Noindex Checker (https://hawkacademy.co/seo-tools/noindex-checker/).
- [Do next] **Each page has one address.** The canonical tag names the main version of a page, and redirects send old addresses to new ones in one step. Tool: Redirect Checker (https://hawkacademy.co/seo-tools/redirect-checker/).
- [Optional] **You have weighed up llms.txt, a proposed file that lists your key pages for AI tools.** Across 600+ websites we studied, sites with one got the same AI visits as sites without. It does no harm, and it can wait. Tool: Is llms.txt worth it? (https://hawkacademy.co/seo-guides/is-llms-txt-worth-it).

## 3. Can it read them?

An AI reads your pages when the words are in the HTML, in order, and the answer comes first.

- [Do now] **Your main content shows up with JavaScript switched off.** The tool shows the page the way a bot that skips JavaScript sees it. Tool: Can AI See Your Page? (https://hawkacademy.co/seo-tools/can-ai-see-your-page/).
- [Do now] **Bots get the same page as people.** Some sites send bots a different, cut-down version. Tool: Pre-rendering Tester (https://hawkacademy.co/seo-tools/prerender-tester/).
- [Do next] **Each page answers its main question in the first lines.** AI tools lift short passages. A page that warms up for three paragraphs gives them nothing to lift. Tool: Is My Page Better? (https://hawkacademy.co/seo-tools/ai-search-page-audit/).
- [Do next] **Headings run in order, and the content sits in a main area.** One H1, then H2s, then H3s, with no skipped levels. The main tag marks where the real content starts. Tool: Is My Page Better? (https://hawkacademy.co/seo-tools/ai-search-page-audit/).
- [Do next] **Key facts are in text and tables.** Images, PDFs and closed tabs hide them. Prices, hours and specs locked in a picture are hard for a bot to read.
- [Do next] **Images have alt text, a short written description of each image.** Our own audit flagged pages under 90% coverage, so check your top templates first.

## 4. Does it know who you are?

An AI knows who you are when your site, your schema and the rest of the web all say the same thing about you.

- [Do now] **Organization schema names your business, logo and profiles.** Check it parses once it is live. Tool: Schema Generator (https://hawkacademy.co/seo-tools/schema-generator/).
- [Do next] **Each page type has schema that parses.** Article for articles, Product for products, LocalBusiness for a shopfront. Broken schema is worse than none, because it tells a machine something false. Tool: Schema Validator (https://hawkacademy.co/seo-tools/schema-validator/).
- [Do now] **Your name, address and phone match everywhere.** Your site, Google Business Profile and directories should agree exactly. Tool: Google Trust Scanner (https://hawkacademy.co/seo-tools/google-trust).
- [Do next] **Real people wrote your content, and say so.** A named author with a bio page is easier to trust than "Admin". Tool: Author Authority Builder (https://hawkacademy.co/claude-seo-skills/author-authority-builder).
- [Do next] **Pages show true published and updated dates.** A date tells an AI how current the answer is. Only change it when the content changes.
- [Do next] **Other sites mention you.** Reviews, press coverage and industry lists are how an AI checks you are real. The tester shows whether AI tools mention you today. Tool: AI Visibility Tester (https://hawkacademy.co/seo-tools/ai-visibility).

## 5. Can it pick you over a competitor?

An AI picks you when your pages state the facts it needs to compare you, in plain text.

- [Do now] **Prices, plans and inclusions are written on the page.** A range is better than "contact us".
- [Do next] **The page says who you are for, and who you are not for.** This is how an agent matches you to the person asking. Tool: Does My Page Match My ICP? (https://hawkacademy.co/claude-seo-skills/does-my-page-match-my-icp).
- [If you sell online] **Stock, delivery areas and lead times are stated.** 
- [Do next] **Your own comparison facts are on your site.** If you leave the comparison out, a competitor's page makes it for you. Tool: Decision Content Builder (https://hawkacademy.co/claude-seo-skills/decision-content-builder).
- [Do next] **Reviews and proof sit next to the decision.** Put them beside the price or the booking button. Tool: Review Proof Sorter (https://hawkacademy.co/claude-seo-skills/review-proof-sorter).

## 6. Can it finish the task?

An AI finishes a task on your site only if your buttons, forms and checkout work without a human guessing.

- [If you sell online] **Buttons and form fields say what they do.** "Add to cart" and a field labelled "Email" beat an icon and an unlabelled box.
- [If you sell online] **Browsing has no CAPTCHA.** A CAPTCHA is the "prove you are human" test. Keep it at checkout if you need it, and keep product pages open.
- [If you sell online] **Your product feed in Merchant Center is complete.** Merchant Center is where Google gets your product data, and AI shopping answers read it. Our Merchant Center for AI search guide shows the fields that matter. Tool: Merchant Center Optimizer (https://hawkacademy.co/claude-seo-skills/merchant-center-optimizer).
- [If you sell online] **Agent checkout is switched on where your platform offers it.** Google's Universal Cart lets people buy inside Google. Tool: Google Universal Cart setup (https://hawkacademy.co/resources/google-universal-cart-setup).
- [If you sell online] **Your product pages pass an agent audit.**  Tool: Agentic Product Page Auditor (https://hawkacademy.co/claude-seo-skills/agentic-product-page-auditor).
- [If you sell online] **The confirmation page and email state exactly what happened.** Order number, items, total and next steps, in text. An agent reports this back to the person.

