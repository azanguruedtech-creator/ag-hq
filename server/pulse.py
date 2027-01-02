#!/usr/bin/env python3
"""AG HQ pulse: sales, ads, login codes, server and posts in one short message in the team chat, five times a day.

No AI, totals only. Cron: 09:00, 13:00, 17:00, 21:00 and 23:55 IST. Also writes data/pulse.json for the chat and the cloud desks.
  pulse.py           collect, write pulse.json, post in the chat       pulse.py --print   collect and print, change nothing
Off switch: rm /etc/ag-hq/pulse.enabled
"""
import glob, json, os, re, shutil, subprocess, sys, time, urllib.parse, urllib.request
from datetime import datetime, timedelta, timezone

ACCOUNT, API = "28976220638679550", "https://graph.facebook.com/v23.0"
IST = timezone(timedelta(hours=5, minutes=30))
OUT = "/var/www/ag_hq/htdocs/data/pulse.json"
HOURS = 5          # server and login codes: since the last report, so an old problem does not show all day
GOAL_ROAS = 1.5   # owner's break-even
POOLS = {"azanguru_com": "Website aur app", "azanguru_pay": "Checkout", "ag-hq": "HQ dashboard", "ag_dashboard": "Staff dashboard", "mewat_times": "Mewat Times", "ag_staging": "Test website"}
LEARNER = ("azanguru_com", "azanguru_pay")   # only these touch learners, so only these are a warning
GST = 1.18        # Meta adds 18% on top of "amount spent"; the dashboard shows it the same way


def rs(n): # Indian commas
    s = str(int(round(n))); return "₹" + (s if len(s) <= 3 else re.sub(r"(\d)(?=(\d\d)+$)", r"\1,", s[:-3]) + "," + s[-3:])


def shop():
    r = subprocess.run(["runuser", "-u", "agprod", "--", "wp", "--path=/var/www/azanguru_com/htdocs", "--skip-themes", "--skip-plugins=" + SKIP, "eval-file", "/usr/local/lib/ag-hq/pulse.php"], capture_output=True, text=True, timeout=120)
    return json.loads(r.stdout[r.stdout.index("{"):])


SKIP = "digits,updraftplus"


def meta():
    t = open("/etc/ag-hq/meta.token").read().strip()
    def g(path, **k):
        q = urllib.request.Request("%s/%s?%s" % (API, path, urllib.parse.urlencode(k)), headers={"Authorization": "Bearer " + t})
        with urllib.request.urlopen(q, timeout=60) as r: return json.load(r).get("data", [])
    def buys(r): return next((int(float(a["value"])) for n in ("omni_purchase", "purchase") for a in r.get("actions", []) if a["action_type"] == n), 0)
    ads = [{"name": r["ad_name"], "set": r["adset_id"], "spend": float(r["spend"]), "sales": buys(r)} for r in g("act_%s/insights" % ACCOUNT, level="ad", date_preset="today", fields="ad_name,adset_id,spend,actions", limit=200)]
    sets = g("act_%s/adsets" % ACCOUNT, fields="name,effective_status,start_time", effective_status='["ACTIVE"]', limit=100)
    spent = {a["set"] for a in ads if a["spend"] > 0}; now = datetime.now(IST)
    # Meta's day starts at midnight, so an ad set is called "not running" only from 06:00 on
    idle = [s["name"] for s in sets if s["id"] not in spent and now.hour >= 6 and (now - datetime.strptime(s["start_time"], "%Y-%m-%dT%H:%M:%S%z")).total_seconds() > 3 * 3600]
    return {"spend": round(sum(a["spend"] for a in ads)), "ads": sorted(ads, key=lambda a: -a["spend"]), "not_running": idle}


def server():
    now = datetime.now(IST); since = max(now - timedelta(hours=HOURS), now.replace(hour=0, minute=0, second=0)); day = now.strftime("%d/%b/%Y"); start = since.strftime("%H:%M:%S"); n = bad = 0; where = {}
    with open("/var/log/nginx/access.log", encoding="utf-8", errors="replace") as f:
        for l in f:
            i = l.find(day)
            if i < 0 or l[i + 12:i + 20] < start: continue
            n += 1; m = re.search(r'" (5\d\d) ', l)
            if m and "/otp-status" not in l:
                bad += 1; u = re.search(r'"[A-Z]+ ([^ ?"]+)', l); k = u.group(1) if u else "?"; where[k] = where.get(k, 0) + 1
    hit = {}; d = datetime.now(IST).strftime("[%d-%b-%Y")
    for p in glob.glob("/var/log/php*-fpm.log"):
        for l in open(p, encoding="utf-8", errors="replace"):
            if l.startswith(d) and l[13:21] >= start and "reached max_children" in l:
                k = re.search(r"pool (\S+)\]", l).group(1); hit.setdefault(k, []).append(l[13:18])
    mem = {l.split(":")[0]: int(l.split()[1]) for l in open("/proc/meminfo")}
    du = shutil.disk_usage("/")
    return {"requests": n, "errors": bad, "error_pages": sorted(where.items(), key=lambda x: -x[1])[:3], "limit_hits": {k: {"n": len(v), "last": v[-1]} for k, v in hit.items()},
            "memory_free_gb": round(mem["MemAvailable"] / 1048576, 1), "memory_gb": round(mem["MemTotal"] / 1048576), "disk_used_pct": round(100 * du.used / du.total), "load": round(os.getloadavg()[1], 1), "cpus": os.cpu_count()}


def posts():
    try: q = json.load(open("/var/lib/ag-hq/publish/queue.json"))
    except (OSError, ValueError): return None
    day = datetime.now(IST).date().isoformat()
    w = sorted((x for x in q if x["state"] == "waiting"), key=lambda x: x["at"])
    return {"today": sum(x.get("posted_at", "")[:10] == day for x in q), "next": "%s, %s" % (w[0]["title"], datetime.fromisoformat(w[0]["at"]).strftime("%-d %b %-I:%M %p")) if w else None, "stuck": [x["title"] for x in q if x["state"] in ("failed", "check", "late")]}


def limits(hit):
    """Says whose limit was hit, and whether learners could feel it."""
    own = [k for k in hit if k in LEARNER]; other = [k for k in hit if k not in LEARNER]
    f = lambda ks: ", ".join("%s %d baar (aakhri %s)" % (POOLS.get(k, k), hit[k]["n"], hit[k]["last"]) for k in ks)
    t = "Limit hit: %s." % f(own) if own else "Website, app aur checkout ki limit hit nahi hui."
    return t + (" Sirf andar ke hisse mein hit hui, learners par asar nahi: %s." % f(other) if other else "")


def message(d, now):
    warn, L = [], []
    if d.get("shop"):
        s = d["shop"]["sales"]; t, y, week = s[0], s[1], s[1:8]; avg = sum(x["new"] for x in week) / len(week)
        L.append("**Sale:** %d nayi, %s (app %d, website %d). Kal isi waqt tak %d, 7 din ka average %.0f." % (t["new"], rs(t["new_rs"]), t["app"], t["web"], y["new"], avg) + (" Recurring alag: %d, %s." % (t["rec"], rs(t["rec_rs"])) if t["rec"] else ""))
        if avg >= 4 and t["new"] < avg / 2: warn.append("Sale is waqt ke average se aadhi se kam hai.")
    if d.get("ads"):
        a = d["ads"]; roas = d["shop"]["sales"][0]["new_rs"] / (a["spend"] * GST) if d.get("shop") and a["spend"] else None
        L.append("**Ads:** kharch %s GST ke saath" % rs(a["spend"] * GST) + (", ROAS %.2f (barabari %.1f par)." % (roas, GOAL_ROAS) if roas is not None else "."))
        top = [x for x in a["ads"] if x["sales"]][:4]
        if top: L.append("Meta ke hisaab se sale: " + "; ".join("%s %d (%s)" % (x["name"], x["sales"], rs(x["spend"] * GST)) for x in top) + ".")
        for n in a["not_running"]: warn.append("Ad set on hai par chal nahi raha: %s." % n)
    if d.get("shop"):
        o, oy = d["shop"]["otp"], d["shop"]["otp_yesterday"]; pc = lambda x: "%d%%" % round(100 * x["login"] / x["asked"]) if x["asked"] else "-"
        ch = {c["channel"]: c for c in d["shop"]["otp_channels"]}; sms = ch.get("sms", {}); left = d["shop"]["sms_left"]
        L.append("**OTP (5 ghante):** %d logon ne maanga, %d login hue (%s). Kal isi waqt %s. SMS fail %s." % (o["asked"], o["login"], pc(o), pc(oy), sms.get("failed") or 0) + (" SMS balance %s." % format(left, ",") if left is not None else ""))
        if left is not None and left < 2000: warn.append("SMS balance %s. Recharge karwaiye." % ("khatam hai" if left <= 0 else "sirf %d hai" % left))
        if o["asked"] >= 30 and o["login"] < 0.7 * o["asked"]: warn.append("OTP maangne walon mein se sirf %s login hue." % pc(o))
    if d.get("server"):
        v = d["server"]
        L.append("**Server (5 ghante):** %s request, error %d, memory %s GB khaali, disk %d%%. %s" % (format(v["requests"], ","), v["errors"], v["memory_free_gb"], v["disk_used_pct"], limits(v["limit_hits"])))
        if v["errors"] > max(20, v["requests"] / 1000): warn.append("Server error zyada hain: " + ", ".join("%s %d" % tuple(x) for x in v["error_pages"]))
        for k in LEARNER:
            if k in v["limit_hits"]: x = v["limit_hits"][k]; warn.append("%s ki limit hit hui: %d baar, aakhri %s. Is waqt learners ko page der se khul sakta tha." % (POOLS[k], x["n"], x["last"]))
        if v["memory_free_gb"] < 2: warn.append("Memory kam bachi hai.")
        if v["disk_used_pct"] > 85: warn.append("Disk bhar rahi hai.")
        if v["load"] > v["cpus"]: warn.append("Processor par bojh zyada hai (%s)." % v["load"])
    if d.get("posts"):
        q = d["posts"]; L.append("**Posts:** aaj %d hui." % q["today"] + (" Agli: %s." % q["next"] if q["next"] else " Line khaali hai."))
        for x in q["stuck"]: warn.append("Post atki hui hai: %s." % x)
    for k in d["missing"]: warn.append("%s ki ginti is baar nahi mili." % {"shop": "Sale aur OTP", "ads": "Ads", "server": "Server", "posts": "Posts"}[k])
    head = "**%s ki report**" % ("Poore din" if now.hour == 23 else now.strftime("%-I %p").replace("AM", "baje subah").replace("PM", "baje"))
    return head + "\n" + ("⚠️ **Dhyan dein:**\n" + "\n".join("• " + w for w in warn) if warn else "✅ Koi dikkat nahi mili.") + "\n\n" + "\n".join(L)


def main():
    show = "--print" in sys.argv
    if not show and not os.path.exists("/etc/ag-hq/pulse.enabled"): return
    now = datetime.now(IST); d = {"generated_at": now.isoformat(timespec="seconds"), "missing": []}
    for k, f in (("shop", shop), ("ads", meta), ("server", server), ("posts", posts)):
        try: d[k] = f()
        except Exception as e: d["missing"].append(k); print(k, type(e).__name__, file=sys.stderr)
    text = message(d, now)
    if show: print(text); return
    import grp
    tmp = OUT + ".tmp"
    with open(tmp, "w", encoding="utf-8") as f: json.dump(d, f, ensure_ascii=False)
    os.chmod(tmp, 0o640); os.chown(tmp, 0, grp.getgrnam("www-data").gr_gid); os.replace(tmp, OUT)
    p = "/var/lib/ag-hq/say/%d-pulse.json" % time.time_ns()
    with open(p + ".tmp", "w", encoding="utf-8") as f: json.dump({"from": "data-analyst", "text": text}, f, ensure_ascii=False)
    os.replace(p + ".tmp", p)


if __name__ == "__main__": main()
