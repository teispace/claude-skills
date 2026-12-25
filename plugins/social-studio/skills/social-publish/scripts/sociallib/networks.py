"""One class for each network: its limits, how to send, what came back, and the numbers afterwards.

Written from the official pages named in references/networks.md, read on 26 December 2026.
"""

import datetime
import time
from pathlib import Path
from urllib.parse import quote

from .net import SocialError, call, kind, secret
from .text import facets, linkedin, signs, x_length

IMAGES, VIDEOS = {".jpg", ".jpeg", ".png", ".webp", ".gif"}, {".mp4", ".mov"}


def is_video(m):
    return Path((m.get("file") or m.get("url", "")).split("?")[0]).suffix.lower() in VIDEOS


def now():
    return datetime.datetime.now(datetime.timezone.utc).isoformat(timespec="seconds").replace("+00:00", "Z")


class Network:
    name, needs, letters, media, count = "", (), 500, 4, staticmethod(signs)
    video, public_media, must_have_media, threads, cost, can_reply = True, False, False, False, "", True
    limits, note = "", ""

    def missing(self):
        import os
        return [n for n in self.needs if not os.environ.get(n, "").strip()]

    def send(self, part, post, before=None):
        """Makes one post public. `before` is what the earlier part of a thread, or the comment replied to, gave back."""
        raise NotImplementedError

    def inbox(self, sent):
        raise SocialError(f"{self.name} gives no comments through this tool.")

    def numbers(self, sent):
        raise SocialError(f"{self.name} gives no numbers through this tool.")


class Bluesky(Network):
    name, needs, letters, media, threads, video = "bluesky", ("BLUESKY_HANDLE", "BLUESKY_APP_PASSWORD"), 300, 4, True, False
    limits = "300 letters, 4 pictures of up to 1 MB; about 1,600 posts an hour"
    note = "Uses an app password, never the main one. Video is not supported by this tool."
    session = None

    def api(self, method, path, **kw):
        if not self.session:
            self.session = call("POST", "https://bsky.social/xrpc/com.atproto.server.createSession",
                                body={"identifier": secret("BLUESKY_HANDLE"), "password": secret("BLUESKY_APP_PASSWORD")})[0]
        head = {"Authorization": f"Bearer {self.session['accessJwt']}", **kw.pop("headers", {})}
        return call(method, f"https://bsky.social/xrpc/{path}", headers=head, **kw)[0]

    def send(self, part, post, before=None):
        marks, names = facets(part["text"])
        for place, name in names:
            try:
                did = self.api("GET", "com.atproto.identity.resolveHandle", query={"handle": name})["did"]
                marks.append({"index": place, "features": [{"$type": "app.bsky.richtext.facet#mention", "did": did}]})
            except SocialError:
                pass  # not a real name: leave it as text
        record = {"$type": "app.bsky.feed.post", "text": part["text"], "createdAt": now()}
        if marks:
            record["facets"] = marks
        if post.get("language"):
            record["langs"] = [post["language"]]
        pictures = []
        for m in part.get("media", []):
            blob = self.api("POST", "com.atproto.repo.uploadBlob", data=Path(m["path"]).read_bytes(), headers={"Content-Type": kind(m["path"])})["blob"]
            pictures.append({"image": blob, "alt": m.get("alt", "")})
        if pictures:
            record["embed"] = {"$type": "app.bsky.embed.images", "images": pictures}
        elif part.get("link"):
            card = part.get("card", {})
            record["embed"] = {"$type": "app.bsky.embed.external", "external": {"uri": part["link"], "title": card.get("title", part["link"]), "description": card.get("description", "")}}
        if before:
            here = {"uri": before["id"], "cid": before["cid"]}
            record["reply"] = {"root": before.get("root") or here, "parent": here}
        self.api("GET", "app.bsky.actor.getProfile", query={"actor": secret("BLUESKY_HANDLE")})  # a last check that the session works
        done = self.api("POST", "com.atproto.repo.createRecord", body={"repo": self.session["did"], "collection": "app.bsky.feed.post", "record": record}, sends=True)
        root = record["reply"]["root"] if before else {"uri": done["uri"], "cid": done["cid"]}
        return {"id": done["uri"], "cid": done["cid"], "root": root, "url": f"https://bsky.app/profile/{self.session['handle']}/post/{done['uri'].rsplit('/', 1)[1]}"}

    def inbox(self, sent):
        for n in self.api("GET", "app.bsky.notification.listNotifications", query={"limit": 50}).get("notifications", []):
            if n["reason"] in ("reply", "mention", "quote"):
                yield {"id": n["uri"], "kind": n["reason"], "author": n["author"]["handle"], "text": n["record"].get("text", ""), "at": n["indexedAt"],
                       "url": f"https://bsky.app/profile/{n['author']['handle']}/post/{n['uri'].rsplit('/', 1)[1]}",
                       "keys": {"id": n["uri"], "cid": n["cid"], "root": n["record"].get("reply", {}).get("root")}}

    def numbers(self, sent):
        p = self.api("GET", "app.bsky.feed.getPosts", query={"uris": sent["id"]})["posts"][0]
        return {"likes": p.get("likeCount"), "replies": p.get("replyCount"), "shares": (p.get("repostCount") or 0) + (p.get("quoteCount") or 0)}


class Mastodon(Network):
    name, needs, letters, media, threads = "mastodon", ("MASTODON_HOST", "MASTODON_TOKEN"), 500, 4, True
    limits, note = "500 letters on most servers, 4 pictures or 1 video", "MASTODON_HOST is the server's name, such as mastodon.social."

    def api(self, method, path, **kw):
        host = secret("MASTODON_HOST").replace("https://", "").strip("/")
        head = {"Authorization": f"Bearer {secret('MASTODON_TOKEN')}", **kw.pop("headers", {})}
        return call(method, f"https://{host}/api/{path}", headers=head, **kw)[0]

    def send(self, part, post, before=None):
        ids = []
        for m in part.get("media", []):
            item = self.api("POST", "v2/media", files={"file": m["path"]}, form={"description": m.get("alt", "")}, timeout=600)
            for _ in range(60):
                if item.get("url"):
                    break
                time.sleep(2)
                item = {**item, **self.api("GET", f"v1/media/{item['id']}")}
            ids.append(item["id"])
        body = {"status": part["text"], "media_ids": ids, "visibility": post.get("visibility", "public"), "language": post.get("language")}
        if before:
            body["in_reply_to_id"] = before["id"]
        done = self.api("POST", "v1/statuses", body={k: v for k, v in body.items() if v}, headers={"Idempotency-Key": part["key"]}, sends=True)
        return {"id": done["id"], "url": done["url"]}

    def inbox(self, sent):
        import html
        import re
        for n in self.api("GET", "v1/notifications", query={"types[]": "mention", "limit": 40}):
            s = n["status"]
            yield {"id": s["id"], "kind": "mention", "author": n["account"]["acct"], "text": html.unescape(re.sub(r"<[^>]+>", " ", s["content"])).strip(), "at": n["created_at"],
                   "url": s["url"], "keys": {"id": s["id"]}}

    def numbers(self, sent):
        s = self.api("GET", f"v1/statuses/{sent['id']}")
        return {"likes": s["favourites_count"], "replies": s["replies_count"], "shares": s["reblogs_count"]}


class X(Network):
    name, needs, letters, media, threads, count = "x", ("X_ACCESS_TOKEN",), 280, 20, True, staticmethod(x_length)
    limits = "280 letters without Premium (a link counts 23), 20 pictures or 1 video"
    cost = "X charges for each request: $0.015 a post, $0.20 when it holds a link"
    note = "Replies only to people who addressed the account first, and one for each."

    def api(self, method, path, **kw):
        return call(method, f"https://api.x.com/2/{path}", headers={"Authorization": f"Bearer {secret('X_ACCESS_TOKEN')}"}, **kw)[0]

    def upload(self, m):
        size, path = Path(m["path"]).stat().st_size, Path(m["path"])
        made = self.api("POST", "media/upload/initialize", body={"media_type": kind(path), "total_bytes": size, "media_category": "tweet_video" if is_video(m) else "tweet_image"})
        number = made.get("data", made)["id"]
        import tempfile
        with path.open("rb") as f, tempfile.TemporaryDirectory() as temp:
            for i in range(0, max(1, -(-size // 4_000_000))):
                piece = Path(temp) / "piece.bin"
                piece.write_bytes(f.read(4_000_000))
                self.api("POST", f"media/upload/{number}/append", form={"segment_index": i}, files={"media": piece}, timeout=300)
        state = self.api("POST", f"media/upload/{number}/finalize")
        for _ in range(90):
            info = state.get("data", state).get("processing_info")
            if not info or info["state"] == "succeeded":
                break
            if info["state"] == "failed":
                raise SocialError(f"X could not use {path.name}.")
            time.sleep(min(20, info.get("check_after_secs", 5)))
            state = self.api("GET", "media/upload", query={"command": "STATUS", "media_id": number})
        if m.get("alt") and not is_video(m):
            self.api("POST", "media/metadata", body={"id": number, "metadata": {"alt_text": {"text": m["alt"]}}})
        return number

    def send(self, part, post, before=None):
        body = {"text": part["text"]}
        ids = [self.upload(m) for m in part.get("media", [])]
        if ids:
            body["media"] = {"media_ids": ids}
        if before:
            body["reply"] = {"in_reply_to_tweet_id": before["id"]}
        if post.get("ai_media"):
            body["made_with_ai"] = True
        if post.get("paid"):
            body["paid_partnership"] = True
        done = self.api("POST", "tweets", body=body, sends=True)["data"]
        return {"id": done["id"], "url": f"https://x.com/i/status/{done['id']}"}

    def inbox(self, sent):
        me = self.api("GET", "users/me")["data"]["id"]
        found = self.api("GET", f"users/{me}/mentions", query={"max_results": 20, "expansions": "author_id", "tweet.fields": "created_at"})
        people = {u["id"]: u["username"] for u in found.get("includes", {}).get("users", [])}
        for t in found.get("data", []):
            yield {"id": t["id"], "kind": "mention", "author": people.get(t["author_id"], t["author_id"]), "text": t["text"], "at": t.get("created_at"),
                   "url": f"https://x.com/i/status/{t['id']}", "keys": {"id": t["id"]}}

    def numbers(self, sent):
        m = self.api("GET", f"tweets/{sent['id']}", query={"tweet.fields": "public_metrics"})["data"]["public_metrics"]
        return {"likes": m.get("like_count"), "replies": m.get("reply_count"), "shares": m.get("retweet_count", 0) + m.get("quote_count", 0), "views": m.get("impression_count")}


class LinkedIn(Network):
    name, needs, letters, media, video = "linkedin", ("LINKEDIN_ACCESS_TOKEN", "LINKEDIN_AUTHOR"), 3000, 20, False
    limits, note = "3,000 letters, pictures or a link card", "LINKEDIN_AUTHOR is urn:li:person:ID or urn:li:organization:ID. A company page needs LinkedIn's approval of the app. No video here."
    version = "202611"

    def api(self, method, path, **kw):
        head = {"Authorization": f"Bearer {secret('LINKEDIN_ACCESS_TOKEN')}", "Linkedin-Version": self.version, "X-Restli-Protocol-Version": "2.0.0"}
        return call(method, f"https://api.linkedin.com/rest/{path}", headers=head, **kw)

    def send(self, part, post, before=None):
        author = secret("LINKEDIN_AUTHOR")
        if before:
            body = {"actor": author, "object": before["object"], "message": {"text": part["text"]}, "parentComment": before["id"]}
            done, head = self.api("POST", f"socialActions/{quote(before['id'], safe='')}/comments", body=body, sends=True)
            return {"id": done.get("commentUrn") or head.get("x-restli-id"), "url": f"https://www.linkedin.com/feed/update/{before['object']}/"}
        pictures = []
        for m in part.get("media", []):
            place = self.api("POST", "images?action=initializeUpload", body={"initializeUploadRequest": {"owner": author}})[0]["value"]
            call("PUT", place["uploadUrl"], data=Path(m["path"]).read_bytes(), headers={"Authorization": f"Bearer {secret('LINKEDIN_ACCESS_TOKEN')}", "Content-Type": kind(m["path"])}, timeout=300)
            pictures.append({"id": place["image"], "altText": m.get("alt", "")})
        body = {"author": author, "commentary": linkedin(part["text"]), "visibility": "PUBLIC", "lifecycleState": "PUBLISHED", "isReshareDisabledByAuthor": False,
                "distribution": {"feedDistribution": "MAIN_FEED", "targetEntities": [], "thirdPartyDistributionChannels": []}}
        if len(pictures) == 1:
            body["content"] = {"media": pictures[0]}
        elif pictures:
            body["content"] = {"multiImage": {"images": pictures}}
        elif part.get("link"):
            card = part.get("card", {})
            body["content"] = {"article": {"source": part["link"], "title": card.get("title", part["link"]), "description": card.get("description", "")}}
        number = self.api("POST", "posts", body=body, sends=True)[1].get("x-restli-id")
        return {"id": number, "url": f"https://www.linkedin.com/feed/update/{number}/"}

    def inbox(self, sent):
        for s in sent:
            for c in self.api("GET", f"socialActions/{quote(s['id'], safe='')}/comments")[0].get("elements", []):
                at = datetime.datetime.fromtimestamp(c["created"]["time"] / 1000, datetime.timezone.utc).isoformat()
                yield {"id": c["commentUrn"], "kind": "comment", "author": c["actor"], "text": c["message"]["text"], "at": at, "url": s["url"], "keys": {"id": c["commentUrn"], "object": c["object"]}}

    def numbers(self, sent):
        d = self.api("GET", f"socialActions/{quote(sent['id'], safe='')}")[0]
        return {"likes": d.get("likesSummary", {}).get("totalLikes"), "replies": d.get("commentsSummary", {}).get("aggregatedTotalComments")}


class Meta(Network):
    """What Instagram and Threads share: a container is made, then published."""
    public_media, host, token, user = True, "", "", ""

    def api(self, method, path, **values):
        values["access_token"] = secret(self.token)
        sends = values.pop("sends", False)
        return call(method, f"https://{self.host}/{path}", **({"query": values} if method == "GET" else {"form": values}), sends=sends)[0]

    def wait(self, number, field):
        for _ in range(60):
            state = self.api("GET", number, fields=field).get(field)
            if state in ("FINISHED", "PUBLISHED"):
                return
            if state in ("ERROR", "EXPIRED"):
                raise SocialError(f"{self.name} could not use the picture or video ({state}). It has to be at a public https address, in a form the network takes.")
            time.sleep(5)
        raise SocialError(f"{self.name} is still working on the file. Nothing was published; try again later.")


class Threads(Meta):
    name, needs, letters, media, threads = "threads", ("THREADS_ACCESS_TOKEN", "THREADS_USER_ID"), 500, 1, True
    host, token, user = "graph.threads.net/v1.0", "THREADS_ACCESS_TOKEN", "THREADS_USER_ID"
    limits, note = "500 letters, 1 picture or video by public address; 250 posts and 1,000 replies in 24 hours", "The token lasts 60 days and can be renewed."

    def send(self, part, post, before=None):
        body = {"text": part["text"], "media_type": "TEXT"}
        for m in part.get("media", []):
            body.update({"media_type": "VIDEO", "video_url": m["url"]} if is_video(m) else {"media_type": "IMAGE", "image_url": m["url"]})
            if m.get("alt"):
                body["alt_text"] = m["alt"]
        if before:
            body["reply_to_id"] = before["id"]
        box = self.api("POST", f"{secret(self.user)}/threads", **body)["id"]
        self.wait(box, "status")
        number = self.api("POST", f"{secret(self.user)}/threads_publish", creation_id=box, sends=True)["id"]
        return {"id": number, "url": self.api("GET", number, fields="permalink").get("permalink", "")}

    def inbox(self, sent):
        for s in sent:
            for c in self.api("GET", f"{s['id']}/replies", fields="id,text,username,timestamp,permalink").get("data", []):
                yield {"id": c["id"], "kind": "reply", "author": c.get("username"), "text": c.get("text", ""), "at": c.get("timestamp"), "url": c.get("permalink"), "keys": {"id": c["id"]}}

    def numbers(self, sent):
        rows = self.api("GET", f"{sent['id']}/insights", metric="views,likes,replies,reposts,quotes")["data"]
        n = {r["name"]: r["values"][0]["value"] for r in rows}
        return {"likes": n.get("likes"), "replies": n.get("replies"), "shares": n.get("reposts", 0) + n.get("quotes", 0), "views": n.get("views")}


class Instagram(Meta):
    name, needs, letters, media, must_have_media = "instagram", ("INSTAGRAM_ACCESS_TOKEN", "INSTAGRAM_USER_ID"), 2200, 20, True
    host, token, user = "graph.instagram.com/v27.0", "INSTAGRAM_ACCESS_TOKEN", "INSTAGRAM_USER_ID"
    limits, note = "2,200 letters, 30 tags, 1 to 20 pictures (JPEG) or videos by public address; 50 to 100 posts in 24 hours", "Business or creator accounts only."

    def box(self, m, **more):
        body = {"video_url": m["url"], "media_type": more.pop("video_as", "REELS")} if is_video(m) else {"image_url": m["url"], **({"alt_text": m["alt"]} if m.get("alt") else {})}
        number = self.api("POST", f"{secret(self.user)}/media", **body, **more)["id"]
        self.wait(number, "status_code")
        return number

    def send(self, part, post, before=None):
        if before:
            done = self.api("POST", f"{before['id']}/replies", message=part["text"], sends=True)
            return {"id": done["id"], "url": before.get("url", "")}
        media = part["media"]
        if post.get("kind") == "story":
            m = media[0]
            box = self.box(m, video_as="STORIES") if is_video(m) else self.box(m, media_type="STORIES")
        elif len(media) == 1:
            box = self.box(media[0], caption=part["text"])
        else:
            children = [self.box(m, is_carousel_item="true", **({"video_as": "VIDEO"} if is_video(m) else {})) for m in media]
            box = self.api("POST", f"{secret(self.user)}/media", media_type="CAROUSEL", children=",".join(children), caption=part["text"])["id"]
            self.wait(box, "status_code")
        number = self.api("POST", f"{secret(self.user)}/media_publish", creation_id=box, sends=True)["id"]
        return {"id": number, "url": self.api("GET", number, fields="permalink").get("permalink", "")}

    def inbox(self, sent):
        for post in self.api("GET", f"{secret(self.user)}/media", fields="id,permalink,comments{id,text,username,timestamp}", limit=20).get("data", []):
            for c in post.get("comments", {}).get("data", []):
                yield {"id": c["id"], "kind": "comment", "author": c.get("username"), "text": c.get("text", ""), "at": c.get("timestamp"), "url": post.get("permalink"),
                       "keys": {"id": c["id"], "url": post.get("permalink")}}

    def numbers(self, sent):
        d = self.api("GET", sent["id"], fields="like_count,comments_count")
        return {"likes": d.get("like_count"), "replies": d.get("comments_count")}


class Facebook(Meta):
    name, needs, letters, media = "facebook", ("FACEBOOK_PAGE_TOKEN", "FACEBOOK_PAGE_ID"), 5000, 1
    host, token, user = "graph.facebook.com/v27.0", "FACEBOOK_PAGE_TOKEN", "FACEBOOK_PAGE_ID"
    limits, note = "one picture or video by public address, or a link", "Pages only. No network lets a program post to a personal profile here."

    def send(self, part, post, before=None):
        page = secret(self.user)
        if before:
            done = self.api("POST", f"{before['id']}/comments", message=part["text"], sends=True)
            return {"id": done["id"], "url": before.get("url", "")}
        media = part.get("media", [])
        if media and is_video(media[0]):
            done = self.api("POST", f"{page}/videos", file_url=media[0]["url"], description=part["text"], sends=True)
        elif media:
            done = self.api("POST", f"{page}/photos", url=media[0]["url"], message=part["text"], alt_text_custom=media[0].get("alt", ""), sends=True)
        else:
            done = self.api("POST", f"{page}/feed", message=part["text"], **({"link": part["link"]} if part.get("link") else {}), sends=True)
        number = done.get("post_id") or done["id"]
        return {"id": number, "url": f"https://www.facebook.com/{number}"}

    def inbox(self, sent):
        for post in self.api("GET", f"{secret(self.user)}/feed", fields="id,permalink_url,comments{id,message,from,created_time,permalink_url}", limit=20).get("data", []):
            for c in post.get("comments", {}).get("data", []):
                yield {"id": c["id"], "kind": "comment", "author": c.get("from", {}).get("name", ""), "text": c.get("message", ""), "at": c.get("created_time"), "url": c.get("permalink_url"),
                       "keys": {"id": c["id"], "url": c.get("permalink_url")}}

    def numbers(self, sent):
        d = self.api("GET", sent["id"], fields="reactions.summary(total_count),comments.summary(total_count),shares")
        return {"likes": d.get("reactions", {}).get("summary", {}).get("total_count"), "replies": d.get("comments", {}).get("summary", {}).get("total_count"), "shares": d.get("shares", {}).get("count", 0)}


class YouTube(Network):
    name, needs, letters, media, must_have_media = "youtube", ("YOUTUBE_ACCESS_TOKEN",), 5000, 1, True
    limits = "title of 100 letters, description of 5,000, one video; 100 uploads a day for each project"
    note = "Uploads are private unless `privacy` says otherwise. Uploads through an app Google has not audited stay private. The token lasts about an hour."

    def api(self, method, path, **kw):
        return call(method, f"https://www.googleapis.com/youtube/v3/{path}", headers={"Authorization": f"Bearer {secret('YOUTUBE_ACCESS_TOKEN')}"}, **kw)[0]

    def send(self, part, post, before=None):
        if before:
            done = self.api("POST", "comments", query={"part": "snippet"}, body={"snippet": {"parentId": before["id"], "textOriginal": part["text"]}}, sends=True)
            return {"id": done["id"], "url": before.get("url", "")}
        path = Path(part["media"][0]["path"])
        status = {"privacyStatus": post.get("privacy", "private"), "selfDeclaredMadeForKids": bool(post.get("made_for_kids")), "containsSyntheticMedia": bool(post.get("ai_media"))}
        body = {"snippet": {"title": post["title"], "description": part["text"], "tags": post.get("tags", []), "categoryId": str(post.get("category", 22))}, "status": status}
        head = {"Authorization": f"Bearer {secret('YOUTUBE_ACCESS_TOKEN')}", "X-Upload-Content-Length": str(path.stat().st_size), "X-Upload-Content-Type": kind(path)}
        place = call("POST", "https://www.googleapis.com/upload/youtube/v3/videos", query={"uploadType": "resumable", "part": "snippet,status"}, body=body, headers=head)[1]["location"]
        with path.open("rb") as f:
            done = call("PUT", place, data=f, headers={"Content-Length": str(path.stat().st_size), "Content-Type": kind(path)}, sends=True, timeout=7200)[0]
        return {"id": done["id"], "url": f"https://youtu.be/{done['id']}"}

    def inbox(self, sent):
        me = self.api("GET", "channels", query={"part": "id", "mine": "true"})["items"][0]["id"]
        for t in self.api("GET", "commentThreads", query={"part": "snippet", "allThreadsRelatedToChannelId": me, "maxResults": 50, "textFormat": "plainText"}).get("items", []):
            c, s = t["snippet"]["topLevelComment"], t["snippet"]["topLevelComment"]["snippet"]
            url = f"https://www.youtube.com/watch?v={t['snippet'].get('videoId', '')}&lc={c['id']}"
            yield {"id": c["id"], "kind": "comment", "author": s["authorDisplayName"], "text": s["textDisplay"], "at": s["publishedAt"], "url": url, "keys": {"id": c["id"], "url": url}}

    def numbers(self, sent):
        s = self.api("GET", "videos", query={"part": "statistics", "id": sent["id"]})["items"][0]["statistics"]
        return {"likes": int(s.get("likeCount", 0)), "replies": int(s.get("commentCount", 0)), "views": int(s.get("viewCount", 0))}


class TikTok(Network):
    name, needs, letters, media, must_have_media, can_reply = "tiktok", ("TIKTOK_ACCESS_TOKEN",), 2200, 1, True, False
    limits = "2,200 letters, one video; 6 requests a minute"
    note = "By default the video goes into the app's drafts, and the person finishes it there. `kind: direct` publishes; apps without TikTok's audit can only do that privately."

    def api(self, path, body=None):
        d = call("POST", f"https://open.tiktokapis.com/v2/post/publish/{path}", headers={"Authorization": f"Bearer {secret('TIKTOK_ACCESS_TOKEN')}"}, body=body or {})[0]
        if d.get("error", {}).get("code", "ok") != "ok":
            raise SocialError(f"TikTok refused: {d['error']['code']}. {d['error'].get('message', '')}")
        return d["data"]

    def send(self, part, post, before=None):
        path = Path(part["media"][0]["path"])
        size = path.stat().st_size
        chunk = size if size < 20_000_000 else 10_000_000
        body = {"source_info": {"source": "FILE_UPLOAD", "video_size": size, "chunk_size": chunk, "total_chunk_count": size // chunk}}
        direct = post.get("kind") == "direct"
        if direct:
            allowed = self.api("creator_info/query/")["privacy_level_options"]
            privacy = post.get("privacy", "SELF_ONLY")
            if privacy not in allowed:
                raise SocialError(f"This account may use: {', '.join(allowed)}. The post asks for {privacy}.")
            body["post_info"] = {"title": part["text"], "privacy_level": privacy, "is_aigc": bool(post.get("ai_media")), "brand_content_toggle": bool(post.get("paid")),
                                 "brand_organic_toggle": bool(post.get("own_brand")), "disable_comment": False, "disable_duet": False, "disable_stitch": False}
        place = self.api("video/init/" if direct else "inbox/video/init/", body)
        with path.open("rb") as f:
            for i in range(size // chunk):
                first = i * chunk
                last = size if i == size // chunk - 1 else first + chunk
                call("PUT", place["upload_url"], data=f.read(last - first), headers={"Content-Type": kind(path), "Content-Range": f"bytes {first}-{last - 1}/{size}"}, sends=True, timeout=1800)
        return {"id": place["publish_id"], "url": "", "state": "sent to TikTok" if direct else "in the app's drafts: open TikTok and finish it"}


class Telegram(Network):
    name, needs, letters, media, can_reply = "telegram", ("TELEGRAM_BOT_TOKEN", "TELEGRAM_CHAT_ID"), 4096, 1, False
    limits, note = "4,096 letters, 1,024 under a picture or video", "The bot must be an administrator of the channel."

    def send(self, part, post, before=None):
        root, form = f"https://api.telegram.org/bot{secret('TELEGRAM_BOT_TOKEN')}", {"chat_id": secret("TELEGRAM_CHAT_ID")}
        if part.get("media"):
            m = part["media"][0]
            way = "video" if is_video(m) else "photo"
            done = call("POST", f"{root}/send{way.title()}", form={**form, "caption": part["text"]}, files={way: m["path"]}, sends=True, timeout=600)[0]
        else:
            done = call("POST", f"{root}/sendMessage", body={**form, "text": part["text"]}, sends=True)[0]
        chat = done["result"]["chat"].get("username")
        number = done["result"]["message_id"]
        return {"id": str(number), "url": f"https://t.me/{chat}/{number}" if chat else ""}


class Discord(Network):
    name, needs, letters, media, can_reply = "discord", ("DISCORD_WEBHOOK_URL",), 2000, 1, False
    limits, note = "2,000 letters, one file", "Never calls everyone: mentions are switched off."

    def send(self, part, post, before=None):
        import json
        url = secret("DISCORD_WEBHOOK_URL")
        if not url.startswith(("https://discord.com/api/webhooks/", "https://discordapp.com/api/webhooks/")):
            raise SocialError("DISCORD_WEBHOOK_URL is not a Discord webhook address.")
        body = {"content": part["text"], "allowed_mentions": {"parse": []}}
        if part.get("media"):
            done = call("POST", url, query={"wait": "true"}, form={"payload_json": json.dumps(body)}, files={"files[0]": part["media"][0]["path"]}, sends=True, timeout=300)[0]
        else:
            done = call("POST", url, query={"wait": "true"}, body=body, sends=True)[0]
        return {"id": done["id"], "url": ""}


NETWORKS = {n.name: n for n in (Bluesky(), Mastodon(), X(), LinkedIn(), Threads(), Instagram(), Facebook(), YouTube(), TikTok(), Telegram(), Discord())}
