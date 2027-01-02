#!/usr/bin/env python3
"""AG HQ publisher: puts the founder-approved queue on Instagram and the Facebook Page at the set time.

Queue: /var/lib/ag-hq/publish/queue.json (root only), videos beside it in media/. Cron runs this every 5 minutes.
  publisher.py            post what is due           publisher.py --list   show the queue
  publisher.py --dry      check files and captions, post nothing
Only a person working for the founder adds items; the cloud office and the chat cannot.
A post can never go out twice: the item is marked "sending" on disk before the one call that publishes. If the answer
to that call is lost, the item becomes "check" and is left for a person. Only the upload before it is tried again (3 times).
An item more than 6 hours late is not posted ("late"). Off switch: rm /etc/ag-hq/publish.enabled
"""
import json, os, secrets, shutil, sys, time, urllib.error, urllib.parse, urllib.request
from datetime import datetime, timedelta, timezone

BASE = os.environ.get("AGHQ_PUB", "/var/lib/ag-hq/publish")
SAY = os.environ.get("AGHQ_SAY", "/var/lib/ag-hq/say")
ON = os.environ.get("AGHQ_PUB_ON", "/etc/ag-hq/publish.enabled")
TOKEN_FILE = "/etc/ag-hq/meta.token"
V = "v23.0"
API = "https://graph.facebook.com/" + V
WEB = os.environ.get("AGHQ_PUB_WEB", "/var/www/azanguru_com/htdocs/wp-content/uploads/hq-publish")
WEB_URL = "https://azanguru.com/wp-content/uploads/hq-publish/"
IG, PAGE = "17841459777919927", "100499822903436"
IST = timezone(timedelta(hours=5, minutes=30))
LATE, TRIES = 6 * 3600, 3


class Api(Exception): pass
class Lost(Exception): "no clear answer: it may have worked"


def call(url, token, data=None, headers=None, method=None, timeout=90):
    h = {"Authorization": "Bearer " + token}
    h.update(headers or {})
    if isinstance(data, dict): data = urllib.parse.urlencode(data).encode()
    try:
        with urllib.request.urlopen(urllib.request.Request(url, data=data, headers=h, method=method), timeout=timeout) as r: return json.load(r)
    except urllib.error.HTTPError as e:
        try: b = json.loads(e.read()); m = b.get("error") or b.get("debug_info") or {}
        except ValueError: m = {}
        text = "HTTP %d %s" % (e.code, str(m.get("error_user_msg") or m.get("message") or "")[:200])
        raise (Lost if e.code >= 500 else Api)(text)
    except (OSError, ValueError) as e: raise Lost(type(e).__name__)


def load(): return json.load(open(BASE + "/queue.json", encoding="utf-8"))


def save(q):
    tmp = BASE + "/queue.json.tmp"
    with open(tmp, "w", encoding="utf-8") as f: json.dump(q, f, ensure_ascii=False, indent=1); f.flush(); os.fsync(f.fileno())
    os.chmod(tmp, 0o600); os.replace(tmp, BASE + "/queue.json")


def say(text):
    """One line in the HQ team chat (chat_worker.py picks it up)."""
    try:
        os.makedirs(SAY, 0o700, exist_ok=True)
        p = "%s/%d-pub.json" % (SAY, time.time_ns())
        with open(p + ".tmp", "w", encoding="utf-8") as f: json.dump({"from": "social-publisher", "text": text}, f, ensure_ascii=False)
        os.replace(p + ".tmp", p)
    except OSError as e: print("say", e)


def put_file(url, token, path):
    """The file is streamed, not loaded into memory."""
    n = os.path.getsize(path)
    with open(path, "rb") as f:
        r = call(url, token, f, {"Authorization": "OAuth " + token, "offset": "0", "file_size": str(n), "Content-Length": str(n), "Content-Type": "application/octet-stream"}, "POST", 600)
    if not r.get("success"): raise Api("upload refused")


def wait(check, secs=420):
    end = time.time() + secs
    while time.time() < end:
        if check(): return
        time.sleep(8)
    raise Api("video still processing")


def prepare_ig(x, t, path):
    """Instagram fetches the file from a web address with a random name that exists only for these minutes.
    (Direct upload answered HTTP 400 on 2 Jan 2027, sometimes with and sometimes without the file.)"""
    os.makedirs(WEB, 0o755, exist_ok=True)
    name = "ag-%s.mp4" % secrets.token_hex(16); tmp = os.path.join(WEB, name)
    try:
        shutil.copyfile(path, tmp); os.chmod(tmp, 0o644)
        d = {"media_type": "REELS", "video_url": WEB_URL + name, "caption": x["caption"], "share_to_feed": "true"}
        if x.get("cover_ms"): d["thumb_offset"] = x["cover_ms"]
        c = call("%s/%s/media" % (API, IG), t, d)
        def ready():
            s = call("%s/%s?fields=status_code,status" % (API, c["id"]), t)
            if s.get("status_code") in ("ERROR", "EXPIRED"): raise Api(str(s.get("status"))[:200])
            return s.get("status_code") == "FINISHED"
        wait(ready)
        return c["id"]
    finally:
        if os.path.exists(tmp): os.unlink(tmp)


def prepare_fb(x, t, path):
    c = call("%s/%s/video_reels" % (API, PAGE), t, {"upload_phase": "start"})
    put_file("https://rupload.facebook.com/video-upload/%s/%s" % (V, c["video_id"]), t, path)
    return c["video_id"]


def publish_ig(x, t, ref):
    r = call("%s/%s/media_publish" % (API, IG), t, {"creation_id": ref})
    return r["id"]


def publish_fb(x, t, ref):
    r = call("%s/%s/video_reels" % (API, PAGE), t, {"upload_phase": "finish", "video_id": ref, "video_state": "PUBLISHED", "description": x["caption"]})
    if not r.get("success"): raise Lost("no success in the answer")
    return ref


def after(x, t):
    """Link for the founder, and the first comment (Facebook: site link, Instagram: "link in bio"). Never fatal: the post is already out."""
    try:
        if x["to"] == "ig":
            x["link"] = call("%s/%s?fields=permalink" % (API, x["post_id"]), t).get("permalink")
            if x.get("comment"): call("%s/%s/comments" % (API, x["post_id"]), t, {"message": x["comment"]}); x["commented"] = True
        else:
            x["link"] = "https://www.facebook.com/reel/" + x["post_id"]
            if x.get("comment"):
                def up(): return call("%s/%s?fields=status" % (API, x["post_id"]), t).get("status", {}).get("video_status") == "ready"
                wait(up, 240)
                call("%s/%s/comments" % (API, x["post_id"]), t, {"message": x["comment"]}); x["commented"] = True
    except (Api, Lost, KeyError) as e: x["note"] = "after: " + str(e)[:160]


def one(q, x, token, page_token):
    t = token if x["to"] == "ig" else page_token
    name = "%s (%s)" % (x["title"], "Instagram" if x["to"] == "ig" else "Facebook")
    path = os.path.join(BASE, "media", os.path.basename(x["file"]))
    try:
        ref = (prepare_ig if x["to"] == "ig" else prepare_fb)(x, t, path)
    except (Api, Lost, OSError, KeyError) as e:
        x["tries"] = x.get("tries", 0) + 1; x["error"] = str(e)[:240]
        if x["tries"] >= TRIES: x["state"] = "failed"; say("Post nahi ho payi: %s. 3 baar koshish ki. Wajah: %s" % (name, x["error"]))
        save(q); print("prepare failed", x["id"], x["error"]); return
    x["state"] = "sending"; x["sending_at"] = datetime.now(IST).isoformat(timespec="seconds"); save(q)
    try: x["post_id"] = str((publish_ig if x["to"] == "ig" else publish_fb)(x, t, ref))
    except Api as e:
        x["state"] = "failed"; x["error"] = str(e)[:240]; save(q); say("Post nahi ho payi: %s. Wajah: %s" % (name, x["error"])); return
    except (Lost, KeyError) as e:
        x["state"] = "check"; x["error"] = str(e)[:240]; save(q); say("%s: pakka nahi ki post hui ya nahi. Dobara nahi daali, ek baar dekhna hoga." % name); return
    x["state"] = "posted"; x["posted_at"] = datetime.now(IST).isoformat(timespec="seconds"); x.pop("error", None); save(q)
    after(x, t); save(q)
    say("Post ho gayi: %s\n%s" % (name, x.get("link") or "")); print("posted", x["id"], x.get("link"), x.get("note", ""))


def problems(x):
    p = []
    if x.get("to") not in ("ig", "fb"): p.append("to")
    if not os.path.isfile(os.path.join(BASE, "media", os.path.basename(x.get("file", "")))): p.append("file missing")
    c = x.get("caption", "")
    if not c.strip() or "{" in c or len(c) > 2200 or c.count("#") > 30 or "lifetime" in c.lower(): p.append("caption")
    try: datetime.fromisoformat(x["at"]).astimezone(IST)
    except (KeyError, ValueError): p.append("time")
    return p


def main():
    q = load()
    if "--list" in sys.argv or "--dry" in sys.argv:
        for x in q: print(x["at"], x["to"], x["state"], x["title"], x.get("link") or "", x.get("error") or "", ",".join(problems(x)))
        return
    if not os.path.exists(ON): return
    now = datetime.now(IST)
    for x in q:  # a run that died in the middle of publishing
        if x["state"] == "sending": x["state"] = "check"; save(q); say("%s (%s): pakka nahi ki post hui ya nahi. Dobara nahi daali." % (x["title"], x["to"]))
    due = [x for x in q if x["state"] == "waiting" and not problems(x) and datetime.fromisoformat(x["at"]) <= now]
    if not due: return
    token = open(TOKEN_FILE).read().strip()
    page_token = call("%s/%s?fields=access_token" % (API, PAGE), token)["access_token"] if any(x["to"] == "fb" for x in due) else ""
    for x in due:
        if (now - datetime.fromisoformat(x["at"])).total_seconds() > LATE:
            x["state"] = "late"; save(q); say("%s (%s) 6 ghante se zyada late thi, isliye nahi daali." % (x["title"], x["to"])); continue
        one(q, x, token, page_token)


if __name__ == "__main__": main()
