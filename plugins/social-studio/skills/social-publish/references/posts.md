# The post file

One JSON file for each post in `social/queue`. Fields at the top count for every network. The same field under a network replaces it there.

| Field | Meaning |
| --- | --- |
| `id` | Small letters, digits, hyphens. The same as the file's name |
| `when` | Date and time with zone. `null`: only sent by hand |
| `text` | The words |
| `thread` | A list of texts, in place of `text`. X, Bluesky, Mastodon, Threads |
| `media` | A list of `{file, url, alt}`. `file` is seen from the `social` folder; `url` is a public https address |
| `link`, `card` | A link card on Bluesky, LinkedIn, Facebook: `card` has `title` and `description` |
| `language` | Such as `en` or `ne`. Bluesky and Mastodon |
| `ai_media` | `true` if pictures, voice or film were made or changed with AI. Sent to X, YouTube and TikTok, which have a field for it. Elsewhere say it in the text |
| `paid` | `true` for paid partnerships. X and TikTok have a field. Elsewhere mark it at the start of the text |
| `own_brand` | `true` if the film promotes the account's own business. TikTok |
| `title`, `tags`, `category`, `made_for_kids` | YouTube. The law asks for an honest answer about children |
| `privacy` | YouTube: `private` (default), `unlisted`, `public`. TikTok: one of what the account may use, `SELF_ONLY` by default |
| `visibility` | Mastodon: `public`, `unlisted`, `private` |
| `kind` | Instagram: `story`. TikTok: `direct` posts at once; without it the film goes to the app's drafts |
| `note` | For yourselves. Never sent |

The tool adds `approval` and `sent`. Do not write them by hand: `approval` holds a fingerprint of the text, the settings and the files, and `sent` keeps a post from going out twice.

Keep the folder in version control if the team works that way. It holds no keys. `inbox` holds other people's words and names, so leave that out of a public repository.
