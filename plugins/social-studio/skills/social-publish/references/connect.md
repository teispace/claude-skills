# Connect a network

The person does these steps themselves, in their own browser, and sets the variables in their own terminal or secret store. Do not ask for a key in the chat, do not open files that hold keys, and do not print variables. `social networks` shows which names are missing, never a value.

## Contents

- [Easy: minutes](#easy-minutes)
- [Medium: a developer app](#medium-a-developer-app)
- [Hard: an app review](#hard-an-app-review)
- [Keeping keys](#keeping-keys)

## Easy: minutes

| Network | Variables | Where |
| --- | --- | --- |
| Bluesky | `BLUESKY_HANDLE`, `BLUESKY_APP_PASSWORD` | Settings, Privacy and security, App passwords. Not the main password |
| Mastodon | `MASTODON_HOST`, `MASTODON_TOKEN` | Preferences, Development, New application. Scopes: `read`, `write:statuses`, `write:media` |
| Discord | `DISCORD_WEBHOOK_URL` | Channel settings, Integrations, Webhooks. The address itself is the key |
| Telegram | `TELEGRAM_BOT_TOKEN`, `TELEGRAM_CHAT_ID` | Make a bot with @BotFather, and let it post in the channel. The id is `@channelname` |

## Medium: a developer app

**X** (`X_ACCESS_TOKEN`): a paid developer account at [console.x.com](https://console.x.com), an app, and a user token by OAuth 2.0 with `tweet.read tweet.write users.read media.write offline.access`. The token lasts two hours unless it is renewed. An app-only token cannot post.

**YouTube** (`YOUTUBE_ACCESS_TOKEN`): a Google Cloud project with the YouTube Data API, and a token with `youtube.upload`; for comments also `youtube.force-ssl`. It lasts about an hour. Uploads from projects that Google has not audited stay private; the person can publish them in YouTube Studio.

**LinkedIn** (`LINKEDIN_ACCESS_TOKEN`, `LINKEDIN_AUTHOR`): an app with "Share on LinkedIn" gives `w_member_social` for one's own profile. Reading comments and posting as a company need the Community Management API, for which LinkedIn reviews the app. The author is `urn:li:person:ID` or `urn:li:organization:ID`.

## Hard: an app review

**Instagram** (`INSTAGRAM_ACCESS_TOKEN`, `INSTAGRAM_USER_ID`): a business or creator account and a Meta app with Instagram login. Permissions: `instagram_business_basic`, `instagram_business_content_publish`, `instagram_business_manage_comments`. For accounts you own yourself, standard access is enough; for other people's, Meta reviews the app.

**Threads** (`THREADS_ACCESS_TOKEN`, `THREADS_USER_ID`): the same kind of app with the Threads use case. Permissions: `threads_basic`, `threads_content_publish`, `threads_manage_replies`, `threads_read_replies`, `threads_manage_insights`.

**Facebook page** (`FACEBOOK_PAGE_TOKEN`, `FACEBOOK_PAGE_ID`): a page token with `pages_manage_posts`, `pages_read_engagement`, `pages_manage_engagement`, `pages_read_user_content`.

**TikTok** (`TIKTOK_ACCESS_TOKEN`): an app with the Content Posting API. `video.upload` puts films in the drafts, `video.publish` posts directly. Before TikTok's audit, direct posts can only be private.

If this is too much, a service such as Buffer has done the reviews already. That is often the right answer for one person with one account.

## Keeping keys

- On one computer: the system's keychain, or a file outside the project that only the owner can read, loaded by the shell.
- In GitHub Actions: repository secrets, one for each variable.
- Never in the queue files, in the repository, or in a command that stays in the shell's history.
- Tokens run out. `refused (401)` means: get a new one.
- If a key has leaked, withdraw it at the network first and look for damage after that.
