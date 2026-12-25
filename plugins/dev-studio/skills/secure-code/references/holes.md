# Holes, by door

The groups follow the [OWASP Top 10 of 2025](https://owasp.org/Top10/2025/). Details for each defence are in the [OWASP cheat sheets](https://cheatsheetseries.owasp.org/).

## Contents

- [Rights](#rights)
- [Input that acts](#input-that-acts)
- [Sign-in and sessions](#sign-in-and-sessions)
- [Secrets and encryption](#secrets-and-encryption)
- [Packages and builds](#packages-and-builds)
- [Settings](#settings)
- [Errors and logs](#errors-and-logs)
- [AI features](#ai-features)

## Rights

| Look for | Fix |
| --- | --- |
| `findById(params.id)` with no owner in the query | Put owner or tenant into every query, or use row rules in the database |
| Rights checked only in the page or the middleware | Check in the function that reads or changes the data |
| `role`, `price`, `userId` accepted from the body | List of fields that may be set |
| Forgotten doors: old versions, exports, websockets, jobs, file addresses | List all routes from the framework, and tick each |
| Lists that count or name what one may not see | Filter before counting |

## Input that acts

| Look for | Fix |
| --- | --- |
| Text joined into SQL or NoSQL queries, also sort columns | Parameters; allowed names for columns |
| `exec`, `shell=True`, `system` with input | Call without a shell, arguments as a list; `--` before input |
| `innerHTML`, `dangerouslySetInnerHTML`, `v-html`, `| safe`, Markdown to HTML | Text by default; a maintained cleaner; a content security policy as second line |
| File names from users | Own names; resolve the path and check that it is still in the folder |
| Uploads | Size limit, check the content, store outside the web folder or on another domain, serve as download. SVG and HTML run scripts |
| The server fetches an address from a user | Allowed hosts; refuse private addresses after name resolution; no redirects |
| `pickle`, `yaml.load`, unpacking archives | Safe readers; check paths, count and unpacked size |
| Changes by GET, or cookies without protection against foreign sites | `SameSite`, token, check the origin |
| Redirect to `?next=` | Only own paths; `//evil` is not one |
| Webhooks | Check the signature on the raw body, and the time |

## Sign-in and sessions

- Passwords with argon2id, scrypt or bcrypt. At least eight characters, no strange rules, compare with known leaks.
- Limits on tries for each account and each address, also for codes and reset.
- Reset links: random, used once, short-lived, stored as a hash. Same answer whether the address exists or not.
- New session after sign-in; all sessions end after a new password.
- Cookies: `HttpOnly`, `Secure`, `SameSite`.
- JWT: fix the method, check issuer, audience and end. Do not keep them where scripts read.
- OAuth: `state`, PKCE, exact return address.

## Secrets and encryption

Keys only from the environment or a secret store. Everything that begins with `NEXT_PUBLIC_`, `VITE_` or `EXPO_PUBLIC_` is public. Search the history too. Random values for safety from `crypto` or `secrets`, never `Math.random`. TLS everywhere, never switched off "for the test". Compare secrets in constant time.

## Packages and builds

Lock file in the repository and `npm ci`. Look at a new package before adding it: spelling of the name, age, who maintains it, install scripts. In GitHub Actions: `permissions` as small as possible, actions fixed to a commit, no `${{ github.event... }}` inside `run`, no `pull_request_target` that runs foreign code.

## Settings

Debug off, no default accounts, admin and database not open to the internet, storage closed, CORS with named origins, headers for HSTS, frame and content type. Cloud roles without `*`.

## Errors and logs

Fail closed: if the check itself breaks, the answer is no. No stack traces to users. No passwords, tokens or card data in logs. Log sign-ins, refusals and changes of rights, and have someone look.

## AI features

Everything the model reads can hold instructions by strangers: web pages, mails, documents, tool results. The dangerous mix is private data, foreign text and a way out in one place; take one away. Tools of the model run with the **user's** rights, checked in code. What cannot be undone needs a person's yes. The model's output is input: clean it before it goes into a page, query or shell. Limit cost for each user.
