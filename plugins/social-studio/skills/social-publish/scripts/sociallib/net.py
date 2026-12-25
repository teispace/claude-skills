"""Web requests with the standard library. Secrets are taken out of every message, and redirects are refused."""

import json
import mimetypes
import os
import re
import time
import urllib.error
import urllib.parse
import urllib.request
import uuid
from pathlib import Path


class SocialError(Exception):
    """A problem that can be explained in one line."""


class Unsure(SocialError):
    """The request may or may not have arrived. It must not be sent again without looking."""


SECRET = re.compile(r"(TOKEN|PASSWORD|WEBHOOK|SECRET)")


def clean(text):
    """Text without anything secret, for messages and files."""
    for name, value in os.environ.items():
        if SECRET.search(name) and len(value) > 5:
            text = text.replace(value, f"[{name}]").replace(urllib.parse.quote(value, safe=""), f"[{name}]")
    return re.sub(r"(access_token=|Bearer )[^&\s\"']+", r"\1[hidden]", text)


class Stay(urllib.request.HTTPRedirectHandler):
    def redirect_request(self, *_args):
        return None


OPEN = urllib.request.build_opener(Stay)


def base(url):
    """For tests, SOCIAL_TEST_SERVER sends everything to this computer. No other address is accepted."""
    test = os.environ.get("SOCIAL_TEST_SERVER")
    if not test:
        return url
    if not re.fullmatch(r"http://127\.0\.0\.1:\d+", test):
        raise SocialError("SOCIAL_TEST_SERVER may only be http://127.0.0.1:PORT.")
    parts = urllib.parse.urlsplit(url)
    return f"{test}/{parts.netloc}{parts.path}" + (f"?{parts.query}" if parts.query else "")


def call(method, url, *, query=None, body=None, form=None, files=None, data=None, headers=None, sends=False, timeout=60):
    """One request. Returns (answer, headers). `sends` marks the one that makes something public."""
    if query:
        url += ("&" if "?" in url else "?") + urllib.parse.urlencode(query)
    head = {"User-Agent": "social-studio/0.1", "Accept": "application/json", **(headers or {})}
    if body is not None:
        data, head["Content-Type"] = json.dumps(body).encode(), "application/json; charset=UTF-8"
    elif files:
        mark = uuid.uuid4().hex
        parts = [f'--{mark}\r\nContent-Disposition: form-data; name="{k}"\r\n\r\n{v}\r\n'.encode() for k, v in (form or {}).items()]
        for field, path in files.items():
            name = re.sub(r'[\r\n"]', "_", Path(path).name)
            parts += [f'--{mark}\r\nContent-Disposition: form-data; name="{field}"; filename="{name}"\r\nContent-Type: {kind(path)}\r\n\r\n'.encode(), Path(path).read_bytes(), b"\r\n"]
        data, head["Content-Type"] = b"".join([*parts, f"--{mark}--\r\n".encode()]), f"multipart/form-data; boundary={mark}"
    elif form is not None:
        data, head["Content-Type"] = urllib.parse.urlencode(form).encode(), "application/x-www-form-urlencoded"
    request = urllib.request.Request(base(url), data=data, headers=head, method=method)
    for attempt in range(3):
        try:
            with OPEN.open(request, timeout=timeout) as answer:
                raw = answer.read()
                return parsed(raw), dict((k.lower(), v) for k, v in answer.headers.items())
        except urllib.error.HTTPError as e:
            text = clean(e.read().decode("utf-8", "replace"))[:500]
            if e.code >= 500 and sends:
                raise Unsure(f"{urllib.parse.urlsplit(url).netloc} had a fault ({e.code}) while posting: {text}") from None
            wait = min(60, int(e.headers.get("Retry-After") or 0) if str(e.headers.get("Retry-After") or "0").isdigit() else 0)
            if e.code >= 500 and attempt < 2 and method == "GET" or e.code == 429 and 0 < wait and attempt < 2:
                time.sleep(max(wait, 2 ** attempt))
                continue
            hint = {401: " The access token is wrong or has run out.", 403: " The token lacks a permission, or the account may not do this.", 429: " Too many requests; try later."}.get(e.code, "")
            raise SocialError(f"{urllib.parse.urlsplit(url).netloc} refused ({e.code}).{hint} {text}") from None
        except (urllib.error.URLError, TimeoutError, ConnectionError) as e:
            if sends:
                raise Unsure(f"The connection broke while posting: {clean(str(e))}") from None
            if attempt == 2:
                raise SocialError(f"{urllib.parse.urlsplit(url).netloc} could not be reached: {clean(str(e))}") from None
            time.sleep(2 ** attempt)
    raise SocialError("Too many requests; try later.")


def parsed(raw):
    try:
        return json.loads(raw) if raw else {}
    except ValueError:
        return {"text": raw.decode("utf-8", "replace")}


def kind(path):
    return mimetypes.guess_type(str(path))[0] or "application/octet-stream"


def secret(name):
    value = os.environ.get(name, "").strip()
    if not value:
        raise SocialError(f"{name} is not set in this terminal.")
    return value
