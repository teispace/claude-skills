# Checks

Sources are Google's own pages where a link stands. The rest is common practice, and marked so.

## Stops the page from appearing

| Check | How | Source |
| --- | --- | --- |
| Answers with 200, not an error, and not a "not found" page with 200 | Script | [Technical requirements](https://developers.google.com/search/docs/essentials/technical) |
| No `noindex` in the page or the `X-Robots-Tag` header | Script | [Robots tag](https://developers.google.com/search/docs/crawling-indexing/robots-meta-tag) |
| Not blocked in `robots.txt`. A blocked page cannot show its `noindex` either | Script | [robots.txt](https://developers.google.com/search/docs/crawling-indexing/robots/intro) |
| `canonical` names the page itself, or the one that should show | Script | [Canonical](https://developers.google.com/search/docs/crawling-indexing/consolidate-duplicate-urls) |
| Main text is in the HTML or appears after rendering | Script, then browser | [JavaScript](https://developers.google.com/search/docs/crawling-indexing/javascript/javascript-seo-basics) |
| At least one real link leads to it | Search the site | [Links](https://developers.google.com/search/docs/crawling-indexing/links-crawlable) |

## Makes it weaker

| Check | Good |
| --- | --- |
| Title | Unique, says what is on the page, the important words first. Google sets no length; long ones are cut on screen. [Titles](https://developers.google.com/search/docs/appearance/title-link) |
| Description | Unique, one or two sentences that make someone choose it. Not a ranking factor; Google often writes its own. [Snippets](https://developers.google.com/search/docs/appearance/snippet) |
| Headings | They tell the outline when read alone. One main heading is practice, not a Google rule |
| Links | The words say where they lead. Not "here" |
| Pictures | `alt` that says what is seen; width and height set |
| Structured data | Valid, of a type Google shows, and the same as what is on the page. [Structured data](https://developers.google.com/search/docs/appearance/structured-data/intro-structured-data) |
| Languages | `hreflang` both ways between versions. [Languages](https://developers.google.com/search/docs/specialty/international/localized-versions) |
| Speed | At the 75th percentile of real visits: LCP within 2.5 s, INP within 200 ms, CLS within 0.1. [Core Web Vitals](https://web.dev/articles/vitals) |
| Phone | Everything that is on the large screen is on the small one |
| Sitemap | Only addresses that answer 200 and should show; true `lastmod` |

## Worth

Google's own [questions](https://developers.google.com/search/docs/fundamentals/creating-helpful-content) are the best list. In short: does it hold something first-hand? Does it answer fully? Is it clear who wrote it and why they know? Would you show it to a friend? And its rule on [AI-made content](https://developers.google.com/search/docs/fundamentals/using-gen-ai-content): many pages without added worth are spam, whoever wrote them.

## Moving a site

List all old addresses with visits or links. Send each with 301 to its nearest new page, not all to the front page. Keep the redirects for at least a year. Compare Search Console before and after. This is where most of the visits are lost, so do it before launch day.
