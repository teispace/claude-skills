# Places

The networks' own pages were read on 26 December 2026. What suits a place is experience, not a rule. When a post matters, check the current page.

| Place | Text | Pictures and film | What suits it | Source |
| --- | --- | --- | --- | --- |
| Instagram | 2,200 letters, 30 tags | JPEG through the API; up to 20 in a carousel through the API; 4:5 or 9:16 | A picture that works without the text | [API](https://developers.facebook.com/docs/instagram-platform/content-publishing/) for media; text limit is widely stated, and not on that page |
| TikTok | 2,200 letters | 9:16 film | One thing shown well; people talking plainly | [API](https://developers.tiktok.com/doc/content-posting-api-reference-direct-post) |
| YouTube | Title 100, description 5,000 | Shorts: square or upright, up to 3 minutes | A title that says what one gets; description for search | [API](https://developers.google.com/youtube/v3/docs/videos) |
| LinkedIn | 3,000 letters | Pictures, film, PDF pages | Work experience told exactly; the first two lines show | [API](https://learn.microsoft.com/en-us/linkedin/marketing/community-management/shares/posts-api) for media |
| X | 280 without Premium; a link counts 23; Chinese, Japanese, Korean and emoji count 2 | Up to 4 pictures in the app | One sharp thought; threads for steps | [Counting](https://docs.x.com/fundamentals/counting-characters) |
| Threads | 500 letters | Picture or film up to 5 minutes | Talk, questions, first thoughts | [API](https://developers.facebook.com/docs/threads/) |
| Bluesky | 300 letters | 4 pictures | Talk among people who know a field; links are fine | [Lexicon](https://github.com/bluesky-social/atproto/tree/main/lexicons/app/bsky) |
| Mastodon | 500 on most servers | 4 pictures | Alt text is expected; tags in CamelCase | [API](https://docs.joinmastodon.org/methods/statuses/) |
| Facebook page | Long | Pictures, film, links | Local news, events, groups | [API](https://developers.facebook.com/docs/pages-api/posts/) |

`social.py check` in `social-publish` counts letters the way each network does.

## First lines that carry weight

These are kinds, not templates to fill in.

- A result with a number and a time: what changed, and by how much.
- A mistake and what it cost.
- Something most people in the field do, and why you stopped.
- The odd detail in the middle of the story.
- What a customer said, word for word, with permission.
- A plain answer to a question people type into a search box.
