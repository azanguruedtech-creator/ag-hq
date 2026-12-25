"""Builds the private HQ website (site/) from status/, logs/, approvals/ and out/."""
import html, json, os, re, shutil, datetime
from pathlib import Path

# AGHQ_ROOT: folder with the data (out/, status/, tasks/...). The builder code and
# site_assets always come from next to this file (on the server: a trusted copy,
# never code pulled from GitHub). AGHQ_SITE: where to write the site.
ROOT = Path(os.environ.get("AGHQ_ROOT") or Path(__file__).resolve().parent.parent)
ASSETS = Path(__file__).resolve().parent / "site_assets"
SITE = Path(os.environ.get("AGHQ_SITE") or ROOT / "site")
BULLET = re.compile(r"^\s*([-*]|\d+\.)\s")
NAMES = {"chief-of-staff": "Chief of Staff", "data-analyst": "Data Analyst", "trend-scout": "Trend Scout",
         "content-strategist": "Content Strategist", "video-studio": "Video Studio", "image-studio": "Image Studio",
         "social-publisher": "Social Publisher", "seo-blog": "SEO & Blog", "performance-marketing": "Ads (Meta)",
         "lifecycle-crm": "Lifecycle / CRM", "teaching-quality": "Teaching Quality", "support-insights": "Support Insights",
         "finance": "Finance", "investor-readiness": "Investor Readiness", "linkedin-brand": "LinkedIn Brand", "guardian": "Guardian"}
FOLDER = {"chief-of-staff": "brief", "data-analyst": "data", "trend-scout": "trends", "content-strategist": "content",
          "video-studio": "video", "image-studio": "image", "social-publisher": "social", "seo-blog": "seo",
          "performance-marketing": "ads", "lifecycle-crm": "crm", "teaching-quality": "teaching", "support-insights": "support",
          "finance": "finance", "investor-readiness": "investor", "linkedin-brand": "linkedin", "guardian": "guardian"}
CHAT_ROLE = {"chief-of-staff": "Kaam baantna, roz ka brief, aapke faisle", "data-analyst": "Numbers aur unka matlab", "trend-scout": "Naye trends aur ideas",
             "content-strategist": "Hooks, scripts aur captions", "video-studio": "Reels aur videos", "image-studio": "Posters, carousels, thumbnails",
             "social-publisher": "Post ki taiyari aur schedule", "seo-blog": "Google ranking aur blogs", "performance-marketing": "Meta ads ki jaanch aur sujhav",
             "lifecycle-crm": "Learners ke liye message drafts", "teaching-quality": "Learners kahan aur kyun rukte hain", "support-insights": "Support ke sawaalon se seekh",
             "finance": "Kamai, kharcha, munafa", "investor-readiness": "Investor ke liye numbers aur pitch", "linkedin-brand": "Aapki LinkedIn posts", "guardian": "Har cheez ki aakhri jaanch"}
LIVE = """<div id="money"></div><div id="chatgo"></div><section id="office"><h2>The office <span class="upd" id="hours"></span></h2><div class="officegrid" id="desks"></div></section><div id="alerts" style="margin-top:12px"></div>
<h2>Charts</h2><div class="toolbar"><span class="upd">Period is set at the top. Tap a bar or point for values; tap again for the day's details.</span></div>
<div class="card chartcard" id="ch1"></div><div class="card chartcard" id="ch2"></div><div class="card chartcard" id="ch3"></div>
<div id="sources" style="margin-top:12px"></div>
<div id="camps" style="margin-top:12px"></div>
<div id="topads" style="margin-top:12px"></div>
<h2>More numbers</h2><div id="other"></div>"""
LABEL = {"working": "Working", "done": "Done", "waiting": "Needs you", "idle": "Not started"}
e = html.escape

def fresh(iso, hours=3):
    try: return (datetime.datetime.now(datetime.timezone.utc) - datetime.datetime.fromisoformat(str(iso))).total_seconds() < hours * 3600
    except (TypeError, ValueError): return False

def inline(t):
    t = e(t)
    t = re.sub(r"\*\*(.+?)\*\*", r"<b>\1</b>", t)
    t = re.sub(r"`(.+?)`", r"<code>\1</code>", t)
    return re.sub(r"\[([^\]]+)\]\((https?://[^)\s]+)\)", r'<a href="\2" rel="noopener" target="_blank">\1</a>', t)

def md(text):
    out, table, lst = [], [], False
    def flush():
        nonlocal table
        if table:
            rows = [r for r in table if not re.match(r"^\|[\s:|-]+\|$", r)]
            cells = lambda r: [c.strip() for c in r.strip().strip("|").split("|")]
            h = "".join(f"<th>{inline(c)}</th>" for c in cells(rows[0]))
            b = "".join("<tr>" + "".join(f"<td>{inline(c)}</td>" for c in cells(r)) + "</tr>" for r in rows[1:])
            out.append(f'<div class="wrap"><table><thead><tr>{h}</tr></thead><tbody>{b}</tbody></table></div>')
            table = []
    for line in text.splitlines():
        if line.startswith("|"):
            table.append(line); continue
        flush()
        if lst and not re.match(r"^\s*([-*]|\d+\.)\s", line):
            out.append("</ul>"); lst = False
        m = re.match(r"^(#{1,4})\s+(.*)", line)
        if m:
            n = len(m.group(1)) + 1; out.append(f"<h{n}>{inline(m.group(2))}</h{n}>")
        elif re.match(r"^\s*([-*]|\d+\.)\s", line):
            if not lst: out.append("<ul>"); lst = True
            out.append("<li>" + inline(BULLET.sub("", line)) + "</li>")
        elif line.strip():
            out.append(f"<p>{inline(line)}</p>")
    flush()
    if lst: out.append("</ul>")
    return "\n".join(out)

APPCSS = (ASSETS / "app.css").read_text()
CSS = """body{font-family:-apple-system,Segoe UI,Roboto,sans-serif;margin:0;background:#f4f7f5;color:#13231c}
header{background:#0b3b2e;color:#fff;padding:16px 20px}header h1{margin:0;font-size:22px}header p{margin:4px 0 0;color:#cfe5da;font-size:14px}
main{max-width:1150px;margin:0 auto;padding:16px}h2{font-size:18px;margin:22px 0 10px}
.grid{display:grid;grid-template-columns:repeat(auto-fill,minmax(230px,1fr));gap:12px}
.card{background:#fff;border:1px solid #dce6e0;border-radius:12px;padding:14px;min-width:0}
.desk .top{display:flex;justify-content:space-between;align-items:center;gap:8px}.desk h3{margin:0;font-size:15px}
.pill{font-size:12px;padding:2px 8px;border-radius:99px;white-space:nowrap}.done{background:#dcf3e6;color:#145c36}.waiting{background:#fff1cc;color:#7a5600}
.working{background:#dbeafe;color:#1e4fa0}.idle{background:#eceff1;color:#52606d}
.bar{height:6px;background:#eceff1;border-radius:6px;margin:10px 0 8px}.bar i{display:block;height:6px;border-radius:6px;background:#1f8a5b}
.small{font-size:13px;color:#4d5f56}.needs{font-size:13px;color:#7a5600;margin-top:6px}a{color:#0b6b4a}
.wrap{overflow-x:auto}table{border-collapse:collapse;width:100%;font-size:14px;background:#fff}th,td{border-bottom:1px solid #e3ebe6;padding:6px 8px;text-align:left;vertical-align:top}
.kpis{display:grid;grid-template-columns:repeat(auto-fit,minmax(170px,1fr));gap:12px}.big{font-size:26px;font-weight:600}
.feed li{margin:6px 0;font-size:14px}img.thumb{width:100%;border-radius:8px;border:1px solid #dce6e0}video{width:100%;max-width:360px;border-radius:8px}
code{background:#eef3f0;padding:0 4px;border-radius:4px}.doc{background:#fff;border:1px solid #dce6e0;border-radius:12px;padding:16px 20px}"""

def page(title, body, extra=""):
    return f'<!doctype html><html lang="en"><meta charset="utf-8"><meta name="viewport" content="width=device-width,initial-scale=1,viewport-fit=cover"><meta name="robots" content="noindex"><meta name="theme-color" content="#0b3b2e"><link rel="manifest" href="manifest.webmanifest"><link rel="apple-touch-icon" href="icon-180.png"><meta name="apple-mobile-web-app-capable" content="yes"><meta name="mobile-web-app-capable" content="yes"><meta name="apple-mobile-web-app-status-bar-style" content="black-translucent"><meta name="apple-mobile-web-app-title" content="AG HQ"><title>{e(title)}</title><style>{CSS}{APPCSS}</style><header><h1>{e(title)}</h1><p>AzanGuru HQ · private · built {datetime.datetime.now().strftime("%d %b %Y %H:%M")}</p></header><main>{body}</main>{extra}</html>'

def main():
    if SITE.exists(): shutil.rmtree(SITE)
    (SITE / "docs").mkdir(parents=True); (SITE / "media").mkdir()
    docs = {}
    for f in sorted((ROOT / "out").rglob("*.md")):
        slug = "-".join(f.relative_to(ROOT / "out").with_suffix("").parts)
        (SITE / "docs" / f"{slug}.html").write_text(page(f.stem, f'<p><a href="../index.html">← Office</a></p><div class="doc">{md(f.read_text())}</div>'))
        docs.setdefault(f.relative_to(ROOT / "out").parts[0], []).append((f.stem, f"docs/{slug}.html"))
    media = {}
    for f in sorted((ROOT / "out").rglob("*")):
        if f.suffix.lower() in (".png", ".jpg", ".jpeg", ".mp4") and "src" not in f.relative_to(ROOT / "out").parts:
            name = "-".join(f.relative_to(ROOT / "out").parts)
            shutil.copy(f, SITE / "media" / name)
            media.setdefault(f.relative_to(ROOT / "out").parts[0], []).append(f"media/{name}")
    desks = []
    for key, name in NAMES.items():
        p = ROOT / "status" / f"{key}.json"
        s = json.loads(p.read_text()) if p.exists() else {"state": "idle", "progress": 0, "task": "", "needs": ""}
        st = s.get("state", "idle"); folder = FOLDER[key]
        links = " · ".join(f'<a href="{u}">{e(t)}</a>' for t, u in docs.get(folder, []))
        desks.append(f'<div class="card desk" id="desk-{key}"><div class="top"><h3>{e(name)}</h3><span class="pill {e(st)}">{LABEL.get(st, st)}</span></div>'
                     f'<div class="bar"><i style="width:{int(s.get("progress", 0))}%"></i></div><div class="small">{e(s.get("task", ""))}</div>'
                     + (f'<div class="needs">Needs: {e(s["needs"])}</div>' if s.get("needs") else "")
                     + (f'<div class="small" style="margin-top:6px">{links}</div>' if links else "")
                     + f'<div class="small" style="margin-top:6px">Updated {e(s.get("updated", ""))}</div></div>')
    order = {"waiting": 0, "working": 1, "done": 2, "idle": 3}
    counts = {}
    for key in NAMES:
        p = ROOT / "status" / f"{key}.json"
        st = json.loads(p.read_text()).get("state", "idle") if p.exists() else "idle"
        counts[st] = counts.get(st, 0) + 1
    kp = "".join(f'<div class="card"><div class="small">{LABEL[k]}</div><div class="big">{counts.get(k, 0)}</div></div>' for k in ("working", "waiting", "done", "idle"))
    appr = [l[2:] for l in (ROOT / "approvals/inbox.md").read_text().splitlines() if l.startswith("- ")]
    acts_all = [l[2:] for l in (ROOT / "logs/activity.md").read_text().splitlines() if l.startswith("- ")][::-1]
    acts = acts_all[:30]
    gallery = "".join((f'<div class="card"><video controls preload="metadata" src="{u}"></video></div>' if u.endswith(".mp4")
                       else f'<div class="card"><a href="{u}"><img class="thumb" loading="lazy" src="{u}" alt=""></a></div>')
                      for k in ("video", "image") for u in media.get(k, []))
    metrics = ROOT / "brain/data"
    mlinks = " · ".join(f'<a href="docs/data-{f.stem}.html">{e(f.stem)}</a>' for f in sorted(metrics.glob("*.md")))
    for f in sorted(metrics.glob("*.md")):
        (SITE / "docs" / f"data-{f.stem}.html").write_text(page(f.stem, f'<p><a href="../index.html">← Office</a></p><div class="doc">{md(f.read_text())}</div>'))
    tasks = []
    for f in sorted((ROOT / "tasks").glob("*.json")) if (ROOT / "tasks").is_dir() else []:
        try: tasks.append(json.loads(f.read_text()))
        except Exception: pass
    desk_data = []
    for key, name in NAMES.items():
        p = ROOT / "status" / f"{key}.json"
        s_ = json.loads(p.read_text()) if p.exists() else {}
        needles = (key, name.lower(), key.replace("-", " "))
        lg = [re.sub(r"[*`]", "", l) for l in acts_all if any(n in l.lower() for n in needles)][:8]
        doing = next((t for t in tasks if t.get("status") == "doing" and t.get("to") == key and fresh(t.get("updated"))), None)
        if s_.get("state") == "working" and not fresh(s_.get("since")): s_ = {**s_, "state": "idle"}
        if doing: s_ = {**s_, "state": "working", "task": doing.get("title", "")}
        desk_data.append({"key": key, "name": name, "state": s_.get("state", "idle"), "progress": int(s_.get("progress", 0) or 0),
                          "task": s_.get("task", ""), "needs": s_.get("needs", ""), "updated": s_.get("updated", ""),
                          "docs": [[t, u] for t, u in docs.get(FOLDER[key], [])], "log": lg})
    order_ = {"working": 0, "waiting": 1, "done": 2, "idle": 3}
    desk_data.sort(key=lambda d: (d["key"] != "chief-of-staff", order_.get(d["state"], 9)))
    blob = json.dumps({"desks": desk_data, "needs": [re.sub(r"[*`]", "", a) for a in appr], "log": [re.sub(r"[*`]", "", a) for a in acts], "tasks": tasks}).replace("<", "\\u003c")
    for fn in ("app.js", "people.js", "chat.js", "chat.css"): shutil.copy(ASSETS / fn, SITE / fn)
    chat_blob = json.dumps({"desks": [{**{k: d[k] for k in ("key", "name", "state")}, "role": CHAT_ROLE.get(d["key"], "")} for d in sorted(desk_data, key=lambda d: list(NAMES).index(d["key"]))]}).replace("<", "\\u003c")
    (SITE / "chat.html").write_text((ASSETS / "chat.html").read_text().replace("__DATA__", chat_blob))
    for fn in ("manifest.webmanifest", "icon-180.png", "icon-192.png", "icon-512.png", "login.html"):
        if (ASSETS / fn).exists(): shutil.copy(ASSETS / fn, SITE / fn)
    extra = f'<script type="application/json" id="hqdata">{blob}</script><script src="people.js"></script><script src="app.js"></script>'
    body = (LIVE + '<div id="tasks"></div>'
            '<h2>Today\'s work log</h2><div class="card" id="worklog"></div>'
            f'<h2>Made by the studios</h2><div class="grid">{gallery}</div>'
            f'<h2>Numbers</h2><div class="card small">{mlinks}</div>')
    (SITE / "index.html").write_text(page("AzanGuru HQ · Office", body, extra))
    print("built", sum(1 for _ in SITE.rglob("*") if _.is_file()), "files")

main()
