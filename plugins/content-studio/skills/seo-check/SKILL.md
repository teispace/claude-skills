---
name: seo-check
description: Checks web pages for search engines and AI answers - titles, descriptions, headings, links, structured data, indexing, sitemaps, speed and content quality - and gives fixes in order of worth. Use when someone asks for an SEO audit, why a page does not rank or appear in Google, for metadata or schema markup, or how to be found by AI search. Not for ads.
---

# Can this page be found, and does it deserve to be?

Search engines need three things in this order: they can reach the page, they understand it, it is worth showing. Check in that order, because the third does not matter without the first.

## Steps

1. **Scope.** Which pages, which country and language, what someone would type to find them. Is there Search Console? Its data beats every guess: ask for an export.
2. **Reach.** Run the script on the main pages, and look at what the server sends before any JavaScript runs:

   ```bash
   python3 "${CLAUDE_SKILL_DIR}/scripts/page_audit.py" https://yoursite.com/ https://yoursite.com/pricing
   python3 "${CLAUDE_SKILL_DIR}/scripts/page_audit.py" dist/index.html --json
   ```

   It reads only the addresses you give it, plus each site's robots.txt. It does not run JavaScript. If the words are missing in its result and there in a browser, that is a finding.
3. **Understand.** Title, one main heading, words that people use, links with meaning, structured data that matches what is seen.
4. **Worth.** Search for the phrase yourself, if you can, and look at what is shown. What do these pages answer that this one does not? What could this site say from its own work that nobody else can?
5. **Report** as below. Offer to make the changes in the code.

What to check, with sources, is in [references/checks.md](references/checks.md).

## Report

| Order | Problem | Where | Proof | Fix |
| --- | --- | --- | --- | --- |

Three groups: **stops the page from appearing**; **makes it weaker**; **nice to have**. At most ten rows. Then what is good and should stay, and what you could not check.

Do not give a score out of 100. Do not promise a place or a date. Say "Google says", with a link, or "experience says"; do not mix them.

## Say no to

Pages made in bulk for search phrases, by hand or with AI, with nothing of their own; bought links; hidden text; invented reviews or stars in structured data; copied texts with changed words. Google calls these spam and removes sites for them. AI may help to write. What counts is whether the page is of use, and whether someone who knows the subject checked it.

## AI answers

Google says that no special file or markup is needed for its AI answers beyond normal search work. For other engines there is little proof of anything. What makes sense everywhere: the text is there without JavaScript, crawlers you want are not blocked, each question is answered in the first sentences below its heading, facts have a date, an author and a source. Whether to allow AI crawlers is the owner's decision; show what `robots.txt` says today and ask.
