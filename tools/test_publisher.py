"""python3 -I tools/test_publisher.py : no network; checks that nothing is posted twice."""
import importlib.util, json, os, tempfile
from datetime import datetime, timedelta
d = tempfile.mkdtemp(); os.makedirs(d + "/media"); open(d + "/media/a.mp4", "w").write("x"); open(d + "/on", "w").close(); open(d + "/tok", "w").write("t")
os.environ.update(AGHQ_PUB=d, AGHQ_SAY=d + "/say", AGHQ_PUB_ON=d + "/on", AGHQ_PUB_WEB=d + "/web")
s = importlib.util.spec_from_file_location("p", os.path.join(os.path.dirname(os.path.abspath(__file__)), "../server/publisher.py")); p = importlib.util.module_from_spec(s); s.loader.exec_module(p)
p.TOKEN_FILE = d + "/tok"; clock = [0.0]
p.time = type("T", (), dict(sleep=staticmethod(lambda s: clock.__setitem__(0, clock[0] + s)), time=staticmethod(lambda: clock[0]), time_ns=staticmethod(lambda: int(clock[0] * 1e9) + len(calls)))); p.sys.argv = ["x"]
calls = []
def setup(mode, **kw):
    calls.clear()
    def call(url, t, data=None, headers=None, method=None, timeout=0):
        calls.append(url)
        if "access_token" in url: return {"access_token": "pt"}
        if url.endswith("/media"): assert os.path.exists(d + "/web/" + data["video_url"].rsplit("/", 1)[1]); return {"id": "c1"}
        if "rupload" in url:
            return {"success": True}
        if "status_code" in url: return {"status_code": "IN_PROGRESS" if mode == "upload" else "FINISHED"}
        if url.endswith("media_publish"):
            if mode == "lost": raise p.Lost("timeout")
            if mode == "refused": raise p.Api("no")
            return {"id": "99"}
        if url.endswith("video_reels"): return {"video_id": "v1"} if data["upload_phase"] == "start" else {"success": True}
        if "fields=status" in url: return {"status": {"video_status": "ready"}}
        return {"permalink": "L", "id": "1"}
    p.call = call
    x = {"id": "1", "title": "T", "to": "ig", "file": "a.mp4", "caption": "hi", "state": "waiting", "at": (datetime.now(p.IST) - timedelta(minutes=2)).isoformat()}; x.update(kw)
    p.save([x])
def st(): return p.load()[0]["state"]
n = lambda w: sum(c.endswith(w) for c in calls)
setup("ok"); p.main(); assert st() == "posted"; p.main(); assert n("media_publish") == 1
setup("ok", comment="bio"); p.main(); assert p.load()[0]["commented"] and n("/comments") == 1
assert not os.listdir(d + "/web")
setup("lost"); p.main(); assert st() == "check"; p.main(); assert n("media_publish") == 1
setup("refused"); p.main(); assert st() == "failed"; p.main(); assert n("media_publish") == 1
setup("upload"); [p.main() for _ in range(5)]; assert st() == "failed" and n("media_publish") == 0 and p.load()[0]["tries"] == 3
setup("ok", state="sending"); p.main(); assert st() == "check" and not calls
setup("ok", at=(datetime.now(p.IST) + timedelta(hours=1)).isoformat()); p.main(); assert st() == "waiting" and not calls
setup("ok", at=(datetime.now(p.IST) - timedelta(hours=7)).isoformat()); p.main(); assert st() == "late" and n("media_publish") == 0
setup("ok", to="fb", comment="c"); p.main(); assert st() == "posted" and p.load()[0]["commented"] and n("video_reels") == 2
setup("ok", caption="see {LINK}"); p.main(); assert st() == "waiting" and not calls
os.unlink(d + "/on"); setup("ok"); p.main(); assert st() == "waiting" and not calls
print("publisher: 11 cases ok")
