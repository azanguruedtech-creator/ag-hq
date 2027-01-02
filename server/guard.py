#!/usr/bin/env python3
"""AG HQ guard: looks at the live site every 5 minutes and tells the owner (email + team chat) only when something is wrong.

No AI, read-only. Every 30 minutes it also compares paid payments (Razorpay, Cashfree) with the orders.
  guard.py           check, alert        guard.py --print [hours]   check everything now, print, change nothing
A problem must be there in two runs (site down: twice within one run). Repeats after 3 hours, and says when it is over.
It lives on the same server: when the whole server is down only an outside monitor can tell.
Off switch: rm /etc/ag-hq/guard.enabled
"""
import base64, glob, json, os, re, shutil, ssl, subprocess, sys, time, urllib.error, urllib.request
from datetime import datetime, timedelta, timezone

IST = timezone(timedelta(hours=5, minutes=30))
STATE, SAY = "/var/lib/ag-hq/guard.json", "/var/lib/ag-hq/say"
WP = ["runuser", "-u", "agprod", "--", "wp", "--path=/var/www/azanguru_com/htdocs", "--skip-themes"]
PAY = re.compile(r"/(checkout|cart|quick-purchase)|razorpay|cashfree|wc-api|ag-otp|/otp")
REPEAT = 3 * 3600


def http(url, data=None):
    q = urllib.request.Request(url, data=data, headers={"User-Agent": "AGGuard/1.0", "Content-Type": "application/json"}); t = time.time()
    try:
        with urllib.request.urlopen(q, timeout=20) as r: return r.status, time.time() - t, r.read(3000)
    except urllib.error.HTTPError as e: return e.code, time.time() - t, b""
    except Exception as e: return 0, time.time() - t, type(e).__name__.encode()


def site(bad): # the same road a learner takes, DNS included (until the DNS change: through the old server)
    for key, name, url, data, want in (("home", "Website", "https://azanguru.com/", None, b""), ("api", "App ka server (/api)", "https://azanguru.com/api", b'{"query":"{__typename}"}', b"__typename")):
        for i in range(2):
            s, t, b = http(url, data)
            if s == 200 and want in b and t < 12: break
            if i == 0: time.sleep(20)
        else: bad[key] = "%s theek se nahi khul raha (jawab %s, %.0f second)." % (name, s or b.decode(), t)


def logs(bad):
    now = datetime.now(IST); since = now - timedelta(minutes=10); keys = {(since + timedelta(minutes=i)).strftime("%d/%b/%Y:%H:%M") for i in range(11)}
    n = err = pay = 0; where = {}
    with open("/var/log/nginx/access.log", "rb") as f:
        f.seek(0, 2); f.seek(max(0, f.tell() - 30_000_000))
        for raw in f:
            l = raw.decode("utf-8", "replace"); i = l.find("[")
            if i < 0 or l[i + 1:i + 18] not in keys: continue
            n += 1; m = re.search(r'"[A-Z]+ ([^ ?"]+)[^"]*" (5\d\d) ', l)
            if m and "/otp-status" not in m.group(1): err += 1; pay += bool(PAY.search(m.group(1))); where[m.group(1)] = where.get(m.group(1), 0) + 1
    top = ", ".join("%s %d" % x for x in sorted(where.items(), key=lambda x: -x[1])[:3])
    if pay >= 3: bad["pay5xx"] = "Payment ya login ke page par 10 minute mein %d error (%s)." % (pay, top)
    elif err >= 15 and err > n / 100: bad["5xx"] = "10 minute mein %d error, %d request mein se (%s)." % (err, n, top)
    hit = {}
    for p in glob.glob("/var/log/php*-fpm.log"):
        for l in open(p, encoding="utf-8", errors="replace"):
            if "reached max_children" not in l: continue
            try: at = datetime.strptime(l[1:21], "%d-%b-%Y %H:%M:%S").replace(tzinfo=IST)
            except ValueError: continue
            m = re.search(r"pool (azanguru\S*)\]", l)
            if at >= since and m: hit[m.group(1)] = hit.get(m.group(1), 0) + 1
    if hit: bad["limit"] = "%s. Log line mein lag rahe hain." % ", ".join("%s ki limit %d baar hit hui" % ({"azanguru_com": "Website aur app", "azanguru_pay": "Checkout"}.get(k, k), n) for k, n in hit.items())
    return {"requests_10m": n, "errors_10m": err}


def machine(bad):
    mem = {l.split(":")[0]: int(l.split()[1]) for l in open("/proc/meminfo")}; free = mem["MemAvailable"] / 1048576; du = shutil.disk_usage("/"); pct = 100 * du.used / du.total; load = os.getloadavg()[1]
    if free < 1.5: bad["memory"] = "Memory sirf %.1f GB khaali hai." % free
    if pct > 85: bad["disk"] = "Disk %d%% bhar gayi hai." % pct
    if load > 2 * os.cpu_count(): bad["load"] = "Processor par bojh bahut zyada hai (%.0f, %d processor)." % (load, os.cpu_count())
    off = [s for s in ("nginx", "php8.2-fpm", "mysql", "redis-server", "ag-hq-chat", "cron") if subprocess.run(["systemctl", "is-active", "-q", s]).returncode]
    if off: bad["service"] = "Ye hissa band hai: %s." % ", ".join(off)
    return {"memory_free_gb": round(free, 1), "disk_pct": round(pct), "load": round(load, 1)}


def shop(bad, pay, hours=3):
    r = subprocess.run(WP + ["eval-file", "/usr/local/lib/ag-hq/guard.php"] + (["pay", str(hours)] if pay else ["quick"]), capture_output=True, text=True, timeout=200)
    d = json.loads(r.stdout[r.stdout.index("{"):]); h = datetime.now(IST).hour
    if d.get("paid_lost"): bad["paid"] = "Paisa aaya par order poora nahi hua: %s. Learner ko course dekhna hoga." % "; ".join(d["paid_lost"][:5])
    if d["stuck_processing"]: bad["stuck"] = "Order atke hue hain jinme payment number hai: %s." % ", ".join(map(str, d["stuck_processing"][:5]))
    if pay and not d["razorpay_ok"]: bad["razorpay"] = "Razorpay jawab nahi de raha."
    if 13 <= h <= 23 and d["hours_since_sale"] > 5: bad["nosale"] = "%.0f ghante se ek bhi sale nahi hui. Checkout dekhna chahiye." % d["hours_since_sale"]
    if d["jobs_done_30m"] == 0: bad["jobs"] = "Peeche ke kaam (email, message) 30 minute se ruke hue hain."
    if d["backup_hours"] is None or d["backup_hours"] > 10 or not d["backup_ok"]: bad["backup"] = "Backup theek nahi: aakhri %s ghante pehle." % d["backup_hours"]
    return d


def tell(title, text):
    p = "%s/%d-guard.json" % (SAY, time.time_ns())
    with open(p + ".tmp", "w", encoding="utf-8") as f: json.dump({"from": "data-analyst", "text": "**%s**\n%s" % (title, text)}, f, ensure_ascii=False)
    os.replace(p + ".tmp", p)
    b = lambda s: base64.b64encode(s.encode()).decode()
    php = "$t=get_option('ag_otp_alert_email')?:get_option('admin_email'); echo wp_mail($t, base64_decode('%s'), base64_decode('%s')) ? 'sent' : 'not sent';" % (b("AzanGuru: " + title), b(text))
    try: return "sent" in subprocess.run(WP + ["eval", php], capture_output=True, text=True, timeout=90).stdout.replace("not sent", "")
    except subprocess.TimeoutExpired: return False


def judge(bad, st, now):
    """Pure. Returns (new problems to tell, problems that are over). st: key -> {n, told, text}."""
    new, over = [], []
    for k, t in bad.items():
        s = st.setdefault(k, {"n": 0, "told": 0}); s["n"] += 1; s["text"] = t; s["ok"] = 0
        if (s["n"] >= 2 or k in ("home", "api", "service", "paid")) and now - s["told"] > REPEAT: s["told"] = now; new.append(t)
    for k in [k for k in st if k not in bad]:
        s = st[k]; s["n"] = 0; s["ok"] = s.get("ok", 0) + 1
        if s["ok"] >= 2:
            if s["told"]: over.append(s["text"])
            del st[k]
    return new, over


def main():
    show = "--print" in sys.argv
    if not show and not os.path.exists("/etc/ag-hq/guard.enabled"): return
    now = datetime.now(IST); pay = show or now.minute % 30 < 5; bad, info = {}, {}; hours = int(sys.argv[2]) if show and len(sys.argv) > 2 else 3
    for name, f in (("site", lambda: site(bad)), ("logs", lambda: logs(bad)), ("machine", lambda: machine(bad)), ("shop", lambda: shop(bad, pay, hours))):
        try: info[name] = f()
        except Exception as e: bad["check_" + name] = "Ek jaanch khud nahi chal payi (%s: %s)." % (name, type(e).__name__)
    if show: print(json.dumps({"problems": bad, "info": info}, ensure_ascii=False, indent=1)); return
    try: st = json.load(open(STATE))
    except (OSError, ValueError): st = {}
    slow = ("paid", "razorpay")
    keep = {k: st.pop(k) for k in slow if not pay and k in st}  # only known in the half-hour run
    new, over = judge(bad, st, int(time.time())); st.update(keep)
    with open(STATE + ".tmp", "w") as f: json.dump(st, f, ensure_ascii=False)
    os.replace(STATE + ".tmp", STATE)
    at = now.strftime("%-d %b, %-I:%M %p")
    if new: print(at, "ALERT mail", tell("⚠️ Dikkat", "\n".join("• " + t for t in new) + "\n\nWaqt: " + at), new)
    if over: print(at, "OVER mail", tell("✅ Theek ho gaya", "\n".join("• " + t for t in over) + "\n\nWaqt: " + at), over)


if __name__ == "__main__": main()
