---
name: html-sitemap
description: Builds a prioritised HTML sitemap page for a website, ready to paste in, plus the footer link. Use when someone asks for an HTML sitemap, a sitemap page for visitors, a "sitemap" link for their footer, or wants their main pages listed in one place.
---

# HTML sitemap builder

An XML sitemap is for search engines. An HTML sitemap is one page of plain links for people, and search engines crawl those links too. Keep the XML sitemap as well: this page sits alongside it.

## 1. Get the pages

Ask for the site's XML sitemap URL (usually `/sitemap.xml` or `/sitemap_index.xml`). If you can fetch URLs, read it and any child sitemaps. If you can't, ask the user to paste the sitemap or a list of their page URLs.

## 2. Group them into sections

Group pages by what they are, using the URL folders and page titles: for example Services, Products or Categories, Locations, Guides or Blog, About and Contact. Use the site's own words for each section.

## 3. Prioritise the right pages

You don't need every page. Some websites are too big. Keep:

- every main section and category page
- every service, location and key landing page
- the guides and articles people actually look for

Leave out tag and archive pages, paginated and filtered URLs, thank-you, login and cart pages, near-duplicates, and individual products on large stores (link the category instead). Keep it to about 150 links. If the site is bigger, list the categories and the most important pages under each.

## 4. Name the links in plain words

Use the page's title or a short clear label, never the raw URL.

## 5. Output

Give the user four things:

1. A short list of what you kept, what you left out, and why.
2. A ready HTML block they can paste into a new page at `/sitemap/`:

```html
<nav aria-label="Sitemap">
  <h2>Services</h2>
  <ul>
    <li><a href="/services/example/">Example service</a></li>
  </ul>
  <!-- one h2 + ul per section -->
</nav>
```

Use relative links and no inline styles, so it takes on the site's own design.

3. The footer link: `<a href="/sitemap/">Sitemap</a>`, added to the site footer so every page links to it.
4. A reminder: keep the XML sitemap and submit that one in Search Console.

## 6. Check before handing over

Every link is a live page from the sitemap, nothing is listed twice, and no page marked noindex is included.
