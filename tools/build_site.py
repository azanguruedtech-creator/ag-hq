"""Builds the private HQ website (site/) from status/, logs/, approvals/ and out/."""
import html, json, re, shutil, datetime
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
SITE = ROOT / "site"
NAMES = {"chief-of-staff": "Chief of Staff", "data-analyst": "Data Analyst", "trend-scout": "Trend Scout",
         "content-strategist": "Content Strategist", "video-studio": "Video Studio", "image-studio": "Image Studio",
         "social-publisher": "Social Publisher", "seo-blog": "SEO & Blog", "performance-marketing": "Ads (Meta)",
         "lifecycle-crm": "Lifecycle / CRM", "teaching-quality": "Teaching Quality", "support-insights": "Support Insights",
         "finance": "Finance", "investor-readiness": "Investor Readiness", "linkedin-brand": "LinkedIn Brand", "guardian": "Guardian"}
FOLDER = {"chief-of-staff": "brief", "data-analyst": "data", "trend-scout": "trends", "content-strategist": "content",
          "video-studio": "video", "image-studio": "image", "social-publisher": "social", "seo-blog": "seo",
          "performance-marketing": "ads", "lifecycle-crm": "crm", "teaching-quality": "teaching", "support-insights": "support",
          "finance": "finance", "investor-readiness": "investor", "linkedin-brand": "linkedin", "guardian": "guardian"}
LIVE = """<h2>Live business</h2><div id="now" class="small">Loading…</div><div class="kpis" id="nk" style="margin-top:8px"></div>
<div id="live" class="small" style="margin-top:12px"></div>
<div id="alerts"></div><div class="kpis" id="lk"></div>
<script>
(function(){const $=id=>document.getElementById(id), inr=v=>'₹'+Number(v).toLocaleString('en-IN');
 function tile(el,k,v){const c=document.createElement('div');c.className='card';const a=document.createElement('div');a.className='small';a.textContent=k;const b=document.createElement('div');b.className='big';b.style.fontSize='20px';b.textContent=v;c.append(a,b);el.append(c)}
 function load(){fetch('data/live.json?'+Date.now(),{cache:'no-store'}).then(r=>r.json()).then(d=>{
  const t=d.today,y=d.yesterday,el=$('nk');el.replaceChildren();
  $('now').textContent='Live · updated '+new Date(d.generated_at).toLocaleTimeString('en-IN')+' (refreshes every minute)';
  tile(el,'Today revenue',inr(t.revenue)+' · '+t.orders+' orders');tile(el,'Today unfinished / failed',t.pending+' / '+t.failed);
  tile(el,'Today signups',t.signups);tile(el,'Yesterday',inr(y.revenue)+' · '+y.orders+' orders');
  if(d.last_paid)tile(el,'Last paid order',new Date(d.last_paid.at).toLocaleTimeString('en-IN',{hour:'numeric',minute:'2-digit'})+' · '+inr(d.last_paid.amount));
 }).catch(()=>{$('now').textContent='Live data not available yet.'})}
 load();setInterval(load,60000);document.addEventListener('visibilitychange',()=>{if(!document.hidden)load()});})();
</script>
<div class="card" style="margin-top:12px"><div class="small">Revenue per day, last 35 days (IST)</div><div id="bars" style="display:flex;align-items:flex-end;gap:2px;height:120px;margin-top:8px"></div></div>
<div class="grid" style="margin-top:12px"><div class="card" id="learn"></div><div class="card" id="other"></div></div>
<script>
fetch('data/metrics.json',{cache:'no-store'}).then(r=>r.json()).then(d=>{
 const $=id=>document.getElementById(id), inr=v=>'₹'+Number(v).toLocaleString('en-IN'), s=d.series, t=s[s.length-1], y=s[s.length-2];
 const w=s.slice(-7), sum=k=>w.reduce((a,r)=>a+r[k],0);
 $('live').textContent='Trends below: data as of '+new Date(d.generated_at).toLocaleString('en-IN')+' (every 30 min)';
 const al=$('alerts'); d.alerts.forEach(a=>{const c=document.createElement('div');c.className='card needs';c.style.marginBottom='8px';c.textContent='⚠ '+a;al.append(c)});
 [['Today revenue',inr(t.revenue)+' · '+t.orders+' orders'],['Yesterday',inr(y.revenue)+' · '+y.orders+' orders'],['Last 7 days',inr(sum('revenue'))+' · '+sum('orders')+' orders'],
  ['Unfinished checkouts (7d)',sum('pending')],['Failed payments (7d)',sum('failed')],['Signups (7d)',sum('signups')],['Learners yesterday',y.learners]].forEach(([k,v])=>{
  const c=document.createElement('div');c.className='card';const a=document.createElement('div');a.className='small';a.textContent=k;const b=document.createElement('div');b.className='big';b.style.fontSize='20px';b.textContent=v;c.append(a,b);$('lk').append(c)});
 const mx=Math.max(...s.map(r=>r.revenue),1); s.forEach(r=>{const b=document.createElement('div');b.style.flex='1';b.style.background='#1f8a5b';b.style.borderRadius='2px 2px 0 0';b.style.height=Math.max(2,r.revenue/mx*110)+'px';b.title=r.day+': '+inr(r.revenue)+', '+r.orders+' orders';$('bars').append(b)});
 const table=(el,title,rows)=>{const h=document.createElement('div');h.className='small';h.textContent=title;const tb=document.createElement('table');rows.forEach(r=>{const tr=tb.insertRow();r.forEach(c=>tr.insertCell().textContent=c)});el.append(h,tb)};
 table($('learn'),'Learning, last 7 days (learners / hours)',d.learning_7d.map(r=>[r.type,r.users,r.hours]));
 table($('other'),'Other, last 7 days',[['Shorts views / viewers',d.shorts_7d.views+' / '+d.shorts_7d.viewers],['Free Pass active',d.free_pass.active],['AG AI requests / cost','' +d.ai_7d.requests+' / $'+d.ai_7d.cost_usd],
  ['Login errors 24h',d.auth401_24h.reduce((a,r)=>a+Number(r.n),0)],...d.retention_7d.map(r=>['Push sent: '+r.flow,r.n])]);
}).catch(()=>{document.getElementById('live').textContent='Live data not available yet.'});
</script>"""
LABEL = {"working": "Working", "done": "Done", "waiting": "Needs you", "idle": "Not started"}
e = html.escape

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
            out.append(f"<li>{inline(re.sub(r'^\s*([-*]|\d+\.)\s', '', line))}</li>")
        elif line.strip():
            out.append(f"<p>{inline(line)}</p>")
    flush()
    if lst: out.append("</ul>")
    return "\n".join(out)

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

def page(title, body):
    return f'<!doctype html><html lang="en"><meta charset="utf-8"><meta name="viewport" content="width=device-width,initial-scale=1"><meta name="robots" content="noindex"><title>{e(title)}</title><style>{CSS}</style><header><h1>{e(title)}</h1><p>AzanGuru HQ · private · built {datetime.datetime.now().strftime("%d %b %Y %H:%M")}</p></header><main>{body}</main></html>'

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
        if f.suffix.lower() in (".png", ".jpg", ".jpeg", ".mp4"):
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
    acts = [l[2:] for l in (ROOT / "logs/activity.md").read_text().splitlines() if l.startswith("- ")][::-1][:30]
    gallery = "".join((f'<div class="card"><video controls preload="metadata" src="{u}"></video></div>' if u.endswith(".mp4")
                       else f'<div class="card"><a href="{u}"><img class="thumb" loading="lazy" src="{u}" alt=""></a></div>')
                      for k in ("video", "image") for u in media.get(k, []))
    metrics = ROOT / "brain/data"
    mlinks = " · ".join(f'<a href="docs/data-{f.stem}.html">{e(f.stem)}</a>' for f in sorted(metrics.glob("*.md")))
    for f in sorted(metrics.glob("*.md")):
        (SITE / "docs" / f"data-{f.stem}.html").write_text(page(f.stem, f'<p><a href="../index.html">← Office</a></p><div class="doc">{md(f.read_text())}</div>'))
    body = (LIVE + f'<h2>Desks</h2><div class="kpis">{kp}</div>'
            f'<h2>Needs your decision ({len(appr)})</h2><div class="card"><ul class="feed">' + "".join(f"<li>{inline(a)}</li>" for a in appr) + "</ul></div>"
            '<h2>The office: 16 desks</h2><div class="grid">' + "".join(sorted(desks, key=lambda d: order.get(re.search(r'pill (\w+)', d).group(1), 9))) + "</div>"
            '<h2>Today\'s work log</h2><div class="card"><ul class="feed">' + "".join(f"<li>{inline(a)}</li>" for a in acts) + "</ul></div>"
            f'<h2>Made by the studios</h2><div class="grid">{gallery}</div>'
            f'<h2>Numbers</h2><div class="card small">{mlinks}</div>'
            '<h2>How to give work</h2><div class="card small"><p>Open the ag-hq folder in Claude Code and type <code>/hq-week</code>, or ask Claude: "HQ: &lt;desk&gt; se ye kaam karwao". Approve items by telling Claude yes/no; nothing is published or sent without you.</p></div>')
    (SITE / "index.html").write_text(page("AzanGuru HQ · Office", body))
    print("built", sum(1 for _ in SITE.rglob("*") if _.is_file()), "files")

main()
