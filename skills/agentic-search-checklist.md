---
name: agentic-search-checklist
description: Checks whether a website is ready for AI agents and agentic search. Runs 44 checks under six questions (can an AI get in, find your pages, read them, trust you, pick you, finish a task), reports pass or fail with evidence for each, and gives the fix and a free Hawk Academy tool. Use when someone asks if their site is ready for AI agents, agentic search or AI shopping.
---

# Agentic Search Checklist

From Hawk Academy (https://hawkacademy.co/resources/agentic-search-checklist), by Lawrence Hitches, 10 December 2026.

## How to run it

1. Ask for the website address, and whether the business sells or books online. If it does not, skip every check marked "If you sell or book online".
2. Fetch the homepage, robots.txt, the sitemap and two or three important pages. Read only public pages.
3. Work through the questions in order. For each check, report PASS, FAIL or CAN'T TELL, with the evidence you saw (a line from robots.txt, a status code, a missing tag). Never guess: if you could not see it, say CAN'T TELL and name the tool that can.
4. Finish with the failed "Do now" checks first, then "Do next", each with one plain fix.

## Rules

- Plain words. The reader is a business owner, so define any technical term in the sentence that uses it.
- Put getting in, being found and being read ahead of checkout work.
- llms.txt is optional. In StudioHawk's analytics data, sites with one got the same AI assistant visits and search traffic as sites without one.
- Do not tell anyone to block AI search bots. Blocking training bots is the owner's choice.

## 1. Can an AI get into your website?

An AI gets into your website only if your robots.txt, your firewall and your server all let it through.

- [Do now] **Robots.txt lets AI search bots in.** Test: open yoursite.com/robots.txt. Look for Disallow: / under User-agent: *, which shuts out every bot, and under the search bots by name: OAI-SearchBot (ChatGPT search), Claude-SearchBot (Claude), PerplexityBot (Perplexity), Googlebot (Google) and Bingbot (Bing) (AI crawlers explained). Tool: Robots.txt Tester (https://hawkacademy.co/seo-tools/robots-txt-tester/).
- [Do now] **Your firewall or CDN lets them through.** A CDN is the network that serves your site quickly around the world. Since July 2025 Cloudflare asks every new domain whether to allow AI crawlers, and blocking is the default, so a site can shut them out without anyone deciding to. The checker requests your site as each bot does. Tool: AI Crawler Access Checker (https://hawkacademy.co/seo-tools/ai-crawler-access-checker/).
- [Do next] **You have decided on training bots and search bots separately.** A training bot collects pages to build AI models. A search bot fetches pages to answer a question now, often with a link back to you. You can block one and allow the other. Tool: AI crawlers explained (https://hawkacademy.co/glossary/ai-crawlers).
- [Do now] **Live pages return 200 and dead pages return 404.** These are status codes, the number a server sends back with every page. A page that says "not found" but sends 200 is a soft 404, and it wastes a bot's visit. Tool: Redirect Checker (https://hawkacademy.co/seo-tools/redirect-checker/).
- [Do next] **Bots can request pages at a normal pace.** Test: in your hosting or Cloudflare logs, look for 429 responses, the code for "too many requests", sent to AI bots. No logs? Ask your host whether its rate limits treat verified AI bots differently.

## 2. Can it find your pages?

An AI finds your pages through your sitemap, your internal links and the absence of anything telling it to stay away.

- [Do now] **Your sitemap is listed in robots.txt and has real update dates.** Test: look for a Sitemap: line in robots.txt, then open the file and check the lastmod dates vary from page to page.
- [Do now] **Every important page is linked from another page.** A page nothing links to is an orphan page, and bots rarely find it. Tool: Internal Link Checker (https://hawkacademy.co/seo-tools/internal-link-checker/).
- [Do now] **No important page carries a stray noindex.** Noindex is a tag that tells search engines to leave a page out. It often survives from a staging site. Look for nosnippet too, which stops your words being quoted. Tool: Noindex Checker (https://hawkacademy.co/seo-tools/noindex-checker/).
- [Do now] **Your key pages are indexed in Google and Bing.** Test: paste each key page into URL Inspection in Google Search Console, Google's free report on your site, and in Bing Webmaster Tools, Bing's version of it. Copilot answers from Bing's index, so Bing has to index a page before Copilot can show it. Tool: Indexability explained (https://hawkacademy.co/glossary/indexability).
- [Do next] **Each page has one address.** The canonical tag names the main version of a page, and redirects send old addresses to new ones in one step. Tool: Redirect Checker (https://hawkacademy.co/seo-tools/redirect-checker/).
- [Optional] **You have weighed up llms.txt, a proposed file that lists your key pages for AI tools.** In our analytics data, sites with one got the same AI assistant visits and search traffic as sites without one. It does no harm, and it can wait. Tool: Is llms.txt worth it? (https://hawkacademy.co/seo-guides/is-llms-txt-worth-it).

## 3. Can it read them?

An AI reads your pages when the words are in the HTML, in order, and the answer comes first.

- [Do now] **Your main content shows up with JavaScript switched off.** The tool shows the page the way a bot that skips JavaScript sees it. Tool: Can AI See Your Page? (https://hawkacademy.co/seo-tools/can-ai-see-your-page/).
- [Do now] **Bots get the same page as people.** Some sites send bots a different, cut-down version. Tool: Pre-rendering Tester (https://hawkacademy.co/seo-tools/prerender-tester/).
- [Do next] **Each page answers its main question in the first lines.** AI tools lift short passages. A page that warms up for three paragraphs gives them nothing to lift. Tool: Is My Page Better? (https://hawkacademy.co/seo-tools/ai-search-page-audit/).
- [Do next] **Headings run in order, and the content sits in a main area.** One H1, then H2s, then H3s, with no skipped levels. The main tag marks where the real content starts. Tool: Is My Page Better? (https://hawkacademy.co/seo-tools/ai-search-page-audit/).
- [Do next] **Key facts are in text and tables.** Test: select all the text on a page, paste it into a plain note, and check every price, opening hour and spec came across. Anything missing is locked in an image or a file a bot may skip.
- [Do next] **Images have alt text, a short written description of each image.** Test: right-click an image, choose Inspect, and look for an alt attribute with real words in it. Check your top templates first, because one template can cover hundreds of pages.

## 4. Can it trust you?

An AI trusts you when your site, your schema code and the rest of the web all say the same thing about you.

- [Do now] **Organization schema names your business, logo and profiles.** Check it parses once it is live. Tool: Schema Generator (https://hawkacademy.co/seo-tools/schema-generator/).
- [Do next] **Each page type has schema that parses.** Article for articles, Product for products, LocalBusiness for a shopfront. Schema that fails to parse is ignored. Schema that disagrees with the page is worse, because it tells a machine something false. Tool: Schema Validator (https://hawkacademy.co/seo-tools/schema-validator/).
- [Do now] **Your name, address and phone match everywhere.** Your site, Google Business Profile and directories should agree exactly. Tool: Local SEO Audit (https://hawkacademy.co/claude-seo-skills/local-seo-audit).
- [Do next] **Real people wrote your content, and say so.** A named author with a bio page is easier to trust than "Admin". Tool: Author Authority Builder (https://hawkacademy.co/claude-seo-skills/author-authority-builder).
- [Do next] **Pages show true published and updated dates.** Test: compare the date on a page with the last time its content really changed. A date tells an AI how current the answer is, so only change it when the content changes.
- [Do next] **Other sites mention you.** Reviews, press coverage and industry lists are how an AI checks you are real. The tester shows whether AI tools mention you today. Tool: AI Visibility Tester (https://hawkacademy.co/seo-tools/ai-visibility).

## 5. Can it pick you over a competitor?

An AI picks you when your pages state the facts it needs to compare you, in plain text.

- [Do now] **Prices, plans and inclusions are written on the page.** Test: give a friend 30 seconds to find your starting price without contacting you. A range is better than "contact us".
- [Do next] **The page says who you are for, and who you are not for.** Test: ask ChatGPT who your business is best for. A vague or wrong answer means your page needs to say it plainly, because that is how an agent matches you to the person asking. Tool: Does My Page Match My ICP? (https://hawkacademy.co/claude-seo-skills/does-my-page-match-my-icp).
- [If you sell or book online] **Stock, delivery areas and lead times are stated.** Test: pick one product and answer, from the page alone, "can I get this delivered to my postcode by Friday?"
- [Do next] **Your own comparison facts are on your site.** If you leave the comparison out, a competitor's page makes it for you. Tool: Decision Content Builder (https://hawkacademy.co/claude-seo-skills/decision-content-builder).
- [Do next] **Reviews and proof sit next to the decision.** Put them beside the price or the booking button. Tool: Review Proof Sorter (https://hawkacademy.co/claude-seo-skills/review-proof-sorter).

## 6. Can it finish the task?

An AI finishes a task on your site only if your buttons, forms and checkout work without a human guessing.

- [Do now] **Every action visible, no hover-only buttons.** Test: without moving your mouse, check you can see every button you need to buy, book or enquire. Google says every action a person or agent must take should be clear in the interface. A button that only appears on hover is easy for an agent to miss.
- [Do next] **Same layout on every page.** Test: open three product or service pages. The main button should sit in the same place on each. Google warns that agents get confused when a layout keeps shifting, such as an Add to cart button that moves between categories.
- [Do now] **No see-through pop-ups over buttons.** Test: load the page fresh in a private window. If a pop-up, cookie bar or invisible layer sits over a button, an agent may skip it. Google says an agent can ignore a button that something covers, even when the cover is transparent.
- [Do now] **Use real buttons and links.** Test: right-click your main button, choose Inspect, and read the tag. It should be a <button> or an <a>. A <div> or <span> made clickable with code fails this check, because agents treat only real buttons and links as clickable by default.
- [Do next] **role and tabindex when you can't.** If a button has to be a <div>, give it role="button" and tabindex="0". Role tells an agent what the element is, and tabindex lets a keyboard reach it. Test: find it in your accessibility tree (see the Chrome check below). It should show as "button".
- [Do next] **Pointer cursor on anything clickable.** Test: hover over every button and link. The cursor should turn into a hand. Google calls this pointer cursor a strong signal that something can be clicked.
- [Do now] **Every form label linked to its field.** Test: click the words beside a form field. If the cursor jumps into the field, the label is linked. In the code, that is a for attribute on the label that matches the field's id. It tells an agent which words belong to which field.
- [Do next] **No tiny click targets.** Google says anything an agent must click should be visible and larger than 8 square pixels, or the agent's visual check can throw it out as noise. Test: on your phone, tap every button on your contact or checkout page with your thumb. Each one should be easy to hit.
- [Do now] **Check your accessibility tree in Chrome.** The accessibility tree is the browser's plain list of every button, link and field on a page, with a name and a role for each. Agents read your site through it. Test: open your page in Chrome, right-click, choose Inspect, then open the Accessibility pane. Click your main button and check it shows a role (button or link) and a name that says what it does. Tool: Chrome's accessibility tree guide (https://developer.chrome.com/docs/devtools/accessibility/reference#tree).
- [Do next] **Watch WebMCP (Google's new agent standard).** WebMCP is a proposed web standard from Google's Chrome team. It lets a site tell agents exactly which actions it offers, such as booking a table. It is in an early preview, so most sites have nothing to switch on yet. Test: ask your developer or website platform whether they plan to support it. Tool: Chrome's WebMCP early preview (https://developer.chrome.com/blog/webmcp-epp).
- [If you sell or book online] **Buttons and form fields say what they do.** Test: tab through your form with the keyboard. Every field and button should make sense with the design stripped away, because that is how an agent sees it.
- [If you sell or book online] **Browsing has no CAPTCHA.** Test: open a product page in a private window. A CAPTCHA is the "prove you are human" test, and if one appears before you can browse, move it to checkout.
- [If you sell or book online] **Your product feed in Merchant Center is complete.** Merchant Center is where Google gets your product data, and its AI shopping answers are built from that feed. Our Merchant Center for AI search guide shows the fields that matter. Tool: Merchant Center Optimizer (https://hawkacademy.co/claude-seo-skills/merchant-center-optimizer).
- [If you sell or book online] **Agent checkout is switched on where your platform offers it.** Agent checkout lets an AI assistant complete a purchase for a person without leaving the AI tool. Google's Universal Cart is one version. Test: check your shop platform's settings for it, then read the setup guide. Tool: Google Universal Cart setup (https://hawkacademy.co/resources/google-universal-cart-setup).
- [If you sell or book online] **Your product pages pass an agent audit.** The skill reads one product page the way a shopping agent does and lists what is missing, worst first. Tool: Agentic Product Page Auditor (https://hawkacademy.co/claude-seo-skills/agentic-product-page-auditor).
- [If you sell or book online] **The confirmation page and email state exactly what happened.** Test: place a test order and read only the confirmation email. An agent reports this back to the person, so it should say what was bought and when it arrives.

