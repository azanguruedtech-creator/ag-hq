"""Builds the AzanGuru HQ system documentation as a Word file.
Usage: python3 tools/make_docs.py "<output.docx>"
Contains no passwords, keys or learner data. Update the STATUS table and CHANGELOG when the system changes."""
import sys, datetime
from docx import Document
from docx.shared import Pt, RGBColor, Cm
from docx.enum.text import WD_ALIGN_PARAGRAPH
from docx.enum.table import WD_TABLE_ALIGNMENT
from docx.oxml.ns import qn
from docx.oxml import OxmlElement

GREEN, GOLD, GREY = RGBColor(0x0B, 0x3B, 0x2E), RGBColor(0xB8, 0x86, 0x0B), RGBColor(0x4D, 0x5F, 0x56)
OUT = sys.argv[1] if len(sys.argv) > 1 else "AzanGuru_HQ_Documentation.docx"
TODAY = "15 December 2026"

doc = Document()
sec = doc.sections[0]
sec.page_width, sec.page_height = Cm(21), Cm(29.7)
for side in ("left_margin", "right_margin"): setattr(sec, side, Cm(2.2))
sec.top_margin = sec.bottom_margin = Cm(2)

st = doc.styles
st["Normal"].font.name = "Arial"; st["Normal"].font.size = Pt(11)
st["Normal"].element.rPr.rFonts.set(qn("w:eastAsia"), "Arial")
st["Normal"].paragraph_format.space_after = Pt(6)
for name, size, color in (("Title", 26, GREEN), ("Heading 1", 17, GREEN), ("Heading 2", 13, GREEN), ("Heading 3", 11.5, GREY)):
    s = st[name]; s.font.name = "Arial"; s.font.size = Pt(size); s.font.bold = True; s.font.color.rgb = color
    s.element.rPr.rFonts.set(qn("w:eastAsia"), "Arial")
    s.paragraph_format.space_before = Pt(14 if name != "Title" else 0); s.paragraph_format.space_after = Pt(6); s.paragraph_format.keep_with_next = True

def shade(cell, hex_):
    tcPr = cell._tc.get_or_add_tcPr(); sh = OxmlElement("w:shd")
    sh.set(qn("w:val"), "clear"); sh.set(qn("w:color"), "auto"); sh.set(qn("w:fill"), hex_); tcPr.append(sh)

def p(text="", bold=False, italic=False, size=None, color=None, align=None, after=None):
    para = doc.add_paragraph(); r = para.add_run(text); r.bold = bold; r.italic = italic
    if size: r.font.size = Pt(size)
    if color: r.font.color.rgb = color
    if align: para.alignment = align
    if after is not None: para.paragraph_format.space_after = Pt(after)
    return para

def rich(parts):
    """parts: list of (text, bold)"""
    para = doc.add_paragraph()
    for t, b in parts: r = para.add_run(t); r.bold = b
    return para

def bullets(items, style="List Bullet"):
    for it in items:
        para = doc.add_paragraph(style=style)
        if isinstance(it, tuple):
            r = para.add_run(it[0]); r.bold = True; para.add_run(it[1])
        else:
            para.add_run(it)
        para.paragraph_format.space_after = Pt(3)

def table(head, rows, widths):
    t = doc.add_table(rows=1, cols=len(head)); t.style = "Table Grid"; t.alignment = WD_TABLE_ALIGNMENT.CENTER
    for i, h in enumerate(head):
        c = t.rows[0].cells[i]; c.text = ""; r = c.paragraphs[0].add_run(h); r.bold = True; r.font.size = Pt(10); r.font.color.rgb = RGBColor(0xFF, 0xFF, 0xFF); shade(c, "0B3B2E")
    for k, row in enumerate(rows):
        cells = t.add_row().cells
        for i, v in enumerate(row):
            cells[i].text = ""; r = cells[i].paragraphs[0].add_run(str(v)); r.font.size = Pt(9.5)
            if k % 2: shade(cells[i], "F1F6F3")
    t.autofit = False
    tblPr = t._tbl.tblPr; tw = OxmlElement("w:tblW"); tw.set(qn("w:w"), str(int(sum(widths) * 567))); tw.set(qn("w:type"), "dxa")
    for old in tblPr.findall(qn("w:tblW")): tblPr.remove(old)
    tblPr.append(tw)
    for i, w in enumerate(widths): t.columns[i].width = Cm(w)
    for row in t.rows:
        for i, w in enumerate(widths): row.cells[i].width = Cm(w)
    doc.add_paragraph().paragraph_format.space_after = Pt(2)
    return t

def footer():
    fp = sec.footer.paragraphs[0]; fp.alignment = WD_ALIGN_PARAGRAPH.CENTER
    r = fp.add_run("AzanGuru HQ · System documentation v2.0 · Confidential · Page "); r.font.size = Pt(8); r.font.color.rgb = GREY
    run = fp.add_run(); run.font.size = Pt(8)
    for tag, txt in (("begin", None), (None, "PAGE"), ("end", None)):
        if tag:
            e = OxmlElement("w:fldChar"); e.set(qn("w:fldCharType"), tag); run._r.append(e)
        else:
            e = OxmlElement("w:instrText"); e.set(qn("xml:space"), "preserve"); e.text = txt; run._r.append(e)
footer()

# ---------------- Cover ----------------
p("", after=60)
p("AzanGuru HQ", bold=True, size=34, color=GREEN, align=WD_ALIGN_PARAGRAPH.LEFT, after=2)
p("Headquarters: the AI office that runs AzanGuru's outside work", size=15, color=GREY, after=24)
p("System documentation · version 2.0", bold=True, size=12)
p(f"Date: {TODAY}", size=11, after=2)
p("Owner: AzanGuru founder · Built with Claude (Opus designs, Sonnet/Haiku do the work)", size=11, after=2)
p("Classification: Confidential. Contains no passwords, keys or learner personal data.", size=10, italic=True, color=GREY, after=30)
table(["In one line"], [["HQ is a private website plus a team of 16 AI 'desks' that make AzanGuru's marketing, content, SEO, ads analysis, "
                         "investor and finance drafts, check each other's work, and ask the founder only for decisions, money, consent and his own voice/face. "
                         "Nothing is published, sent or paid without the founder's approval."]], [16.6])
doc.add_page_break()

# ---------------- 1. Summary ----------------
doc.add_heading("1. Summary", level=1)
p("AzanGuru teaches adults and families to read the Quran from the very start, in Hindi/Urdu. As the business grows, a lot of work sits "
  "outside the app: content, short videos, ads, SEO blogs, LinkedIn, investor updates and money tracking. HQ (Headquarters) is the system "
  "that does this work automatically, like an office of staff, while the founder watches everything on one screen and steps in only where needed.")
doc.add_heading("Status at a glance", level=2)
table(["Part", "What it does", "Status", "Done"], [
    ["Live business data", "Today's orders, revenue, checkouts, signups on the HQ site, every minute", "Live", "95%"],
    ["Trend data and alerts", "35-day history, learning, Shorts, Free Pass, AI cost; 09:00 IST alert email", "Live", "90%"],
    ["HQ website (dashboard)", "Interactive single screen: money row, GST toggle, charts, campaigns, desks", "Live", "85%"],
    ["Phone inbox", "Answer 'Needs you', record voice, upload files, give new work from the phone", "Live (server)", "80%"],
    ["Office wiring", "16 desks, task board, hand-offs, review loop, Chief of Staff as manager", "Built, not yet on schedule", "70%"],
    ["Brand quality check", "Brand kit + automatic logo/contrast/wording check on every image", "Live", "90%"],
    ["AI runs on a schedule", "Daily office run, weekly content run, monthly money/investor run", "Waiting: GitHub step", "10%"],
    ["Meta ads automatic data", "Spend, cost per purchase every hour", "Snapshot only; waiting: Meta token", "20%"],
    ["Publishing (IG/FB/YouTube/LinkedIn)", "Social Publisher posts only after founder's Approve", "Waiting: connections", "5%"],
    ["Face/voice video studio", "Founder's and Imran sahab's avatar + cloned voice, lip-sync", "Research and consent draft done", "10%"],
], [3.6, 7.2, 3.6, 2.2])
p("Overall: about 45% of the planned system is built and running. 'Done' percentages are the builder's estimate.", italic=True, color=GREY, size=9.5)

# ---------------- 2. Goals and rules ----------------
doc.add_heading("2. Goals and ground rules", level=1)
doc.add_heading("Goals", level=2)
bullets(["Do as much as possible automatically, with code that costs nothing, and use AI only where thinking is needed.",
         "Show the founder everything on one clear screen: what each desk is doing, how, how much and why.",
         "Desks help each other first; the founder is asked only for what no desk can do.",
         "Keep the work honest: no invented numbers, everything logged, every item checked before it reaches the founder."])
doc.add_heading("Ground rules (never broken)", level=2)
bullets([("No payments. ", "HQ never buys, pays or spends money. The founder pays vendors himself."),
         ("Drafts until approved. ", "Nothing is published or sent without the founder's Approve. Only the Social Publisher desk may publish."),
         ("Existing automations keep running. ", "HQ does not stop or change the app, checkout, Razorpay, OTP or learner entitlements."),
         ("No learner personal data. ", "HQ uses totals only (counts and sums), never names, phones or emails."),
         ("No religious rulings by AI. ", "Anything about rulings goes to a scholar. Quran recitation is always a real recording, never a cloned voice."),
         ("Everything is logged. ", "Each desk writes what it did; every server change has a backup and an undo step."),
         ("Model budget. ", "Scheduled AI runs use Sonnet or Haiku only, never Opus. Opus is used only by the founder's session for design.")])

# ---------------- 3. Architecture ----------------
doc.add_heading("3. How it is built: three layers", level=1)
table(["Layer", "Runs where", "Cost", "What it does"], [
    ["1. Code jobs", "AzanGuru's own server, on a timer (cron)", "Rs 0; keeps running even without any AI subscription",
     "Collects business numbers every minute and every 30 minutes, sends the 09:00 alert email, receives the founder's phone answers and uploads"],
    ["2. AI office", "Anthropic cloud, on a schedule (planned), reading and writing a private GitHub copy of HQ",
     "Uses the existing Claude subscription limits (no separate bill)", "The thinking work: briefs, plans, scripts, blogs, images, reviews"],
    ["3. Paid tools", "Vendors the founder pays (voice clone, face avatar)", "About Rs 5,600/month estimated (not yet bought)",
     "Only called by Layer 1 code from a job the AI wrote, with a spending cap set at the vendor"],
], [2.6, 4.2, 4.0, 5.8])
doc.add_heading("How data moves", level=2)
bullets(["The server reads AzanGuru's database (read-only, totals only) and writes small data files for the HQ website.",
         "The founder's answers and uploads from the phone are saved on the server in a private folder.",
         "Planned: the server shares totals and the founder's answers with a private GitHub repository; the scheduled AI office reads them, "
         "writes its drafts back, and the server rebuilds the website from them every few minutes.",
         "Large media (voice, face video, finished videos) stays on the server; tasks refer to it by name."])

# ---------------- 4. Website ----------------
doc.add_heading("4. The HQ website: hq.azanguru.com", level=1)
p("Private website, protected by a username and password (kept by the founder; not written in this document). Not visible to search engines. Works on phone and desktop.")
table(["Section", "What you see", "Updates"], [
    ["Money row (top)", "Revenue, orders, ad spend, cost per purchase (ours and Meta's), ROAS, last paid order, unfinished/failed checkouts, signups. "
                        "Period: Today / Yesterday / Last 7 days / Last 30 days. Every tile opens an explanation.", "Every minute (today); ads hourly once connected"],
    ["GST toggle", "Ad spend 'With GST (18%)' or 'Without GST'. Meta's 'Amount spent' excludes GST; with GST shows the real money that left the account.", "Instant"],
    ["Alerts", "Plain warnings, e.g. yesterday's revenue under half of the 7-day average; tap for what to do.", "Every 30 minutes"],
    ["Charts", "Revenue vs ad spend, orders vs cost per purchase, signups vs learners. Tap or hover a day for exact values; tap again for the day's full details.", "Every 5 minutes"],
    ["Campaigns", "Each Meta campaign: spend, purchases, cost per purchase (7 and 30 days); worst ones highlighted; sortable.", "Hourly once connected"],
    ["Give work", "Pick a desk (or let the Chief of Staff decide), write or record the task, attach a file.", "Picked up at the next office run"],
    ["Needs you", "Every question the office has for the founder, as a button: Approve / Change / Reject, text answer, voice recording, or upload.", "Live"],
    ["Desks and task board", "16 desk cards with state, progress, current task, what they need, their files and log; task board by status.", "When the office runs"],
    ["Work log and gallery", "What was done, by whom; images and videos made by the studios.", "When the office runs"],
], [3.2, 9.6, 3.8])

# ---------------- 5. The office ----------------
doc.add_heading("5. The office: 16 desks", level=1)
p("Each desk is an AI agent with one job, its own output folder and fixed rules. Haiku is the lighter, cheaper model; Sonnet is the main working model.")
table(["Desk", "Job", "Model"], [
    ["Chief of Staff", "Manager. Daily brief, weekly plan; gives tasks to desks, chases stuck work, reports to the founder (max 5 decisions a day, ranked).", "Sonnet"],
    ["Data Analyst", "Funnels, cohorts, unusual changes in the numbers.", "Sonnet"],
    ["Trend Scout", "Outside trends: Islamic calendar, formats, audio, competitor ads, search.", "Sonnet"],
    ["Content Strategist", "Content calendar, hooks, series, scripts, captions; chooses the video format each week from results.", "Sonnet"],
    ["Video Studio", "Turns approved scripts into videos (text, voice-over, avatar, character).", "Sonnet"],
    ["Image Studio", "Posters, carousels, thumbnails, quote cards, ad images, in the brand style.", "Sonnet"],
    ["Social Publisher", "The only desk that publishes; posts only items the founder approved.", "Haiku"],
    ["SEO & Blog", "Weekly blog drafts and website fixes for search.", "Sonnet"],
    ["Ads (Meta)", "Ads health, cost per purchase, budget proposals (never changes ads itself).", "Sonnet"],
    ["Lifecycle / CRM", "Audiences and message drafts for unfinished checkouts, inactive learners, ending passes.", "Sonnet"],
    ["Teaching Quality", "Where learners stop and why (anonymous totals).", "Sonnet"],
    ["Support Insights", "Support themes into help articles and feature ideas.", "Haiku"],
    ["Finance", "Revenue, cost per customer, lifetime value, costs.", "Haiku"],
    ["Investor Readiness", "Monthly metrics pack, investor update, pitch story drafts.", "Sonnet"],
    ["LinkedIn Brand", "Founder's LinkedIn story and weekly posts (from the founder's own answers only).", "Sonnet"],
    ["Guardian", "Checks every outgoing item against the rules and the brand; sends failures back with the exact reason.", "Sonnet"],
], [3.4, 11.0, 2.2])

# ---------------- 6. Work flow ----------------
doc.add_heading("6. How work flows between desks", level=1)
bullets([("Task board. ", "Every piece of work is a task card with: who asked, who does it, status (open, doing, review, done, needs-owner, blocked), brief, files, history."),
         ("Hand-off. ", "If a desk needs something another desk can make (a logo variant, a thumbnail, a script, a data table), it creates a task for that desk. It does not ask the founder."),
         ("Review loop. ", "Every image, video or post goes to Guardian. Guardian runs the automatic brand check and its own checks. A failure goes back to the maker with the reason; after 2 failed rounds the founder is asked."),
         ("Chief of Staff. ", "Runs the office day: reads the numbers, the task board and the founder's answers, sends work to desks, and writes the daily brief: what each desk did, how and why, what is stuck."),
         ("Founder. ", "Asked only for decisions, money, consent, his own or Imran sahab's voice/face/footage, and scholar checks. Can also interrupt, suggest, or give work to any desk at any time."),
         ("Publishing gate. ", "Only the Social Publisher publishes, and only items whose history shows the founder's Approve. Religious rulings, prices/offers and learner stories need an Approve on that exact text.")])
doc.add_heading("Planned schedule (AI, Sonnet/Haiku only)", level=2)
table(["When (India time)", "Run", "What happens"], [
    ["Every day 09:15", "Office day", "Chief of Staff dispatches up to 6 tasks, Guardian reviews, daily brief"],
    ["12:15, 15:15, 18:15, 21:15", "Founder requests", "Only if the founder added work or answers; otherwise ends at once"],
    ["Monday 10:00", "Content week", "Trends, content plan, scripts, images/video jobs, review, fixes"],
    ["Thursday 10:00", "Search and LinkedIn", "SEO blog draft and LinkedIn drafts"],
    ["1st of the month 10:00", "Money and investors", "Finance summary and investor update draft"],
], [4.0, 3.6, 9.0])

# ---------------- 7. Founder guide ----------------
doc.add_heading("7. Founder's guide: what you do", level=1)
table(["You want to…", "Do this"], [
    ["See how the business is doing", "Open hq.azanguru.com. The top row is live. Tap any number to see what it means and what to do."],
    ["See real ad cost", "Keep the GST toggle on 'With GST (18%)'. For the exact paid amount, see Meta > Billing & payments > invoices."],
    ["Answer a desk", "Tap the 'Needs you' card. Approve / Change / Reject, type, record your voice, or upload."],
    ["Give new work", "Tap 'Give work', choose a desk (or Chief of Staff), write or record, attach a file if needed."],
    ["Stop something", "Tell Claude in chat; every server part has an off switch (section 8)."],
    ["Know what happened today", "Read the Chief of Staff's daily brief and the work log on the site."],
], [4.4, 12.2])

# ---------------- 8. Server ----------------
doc.add_heading("8. Server parts, safety and undo", level=1)
table(["Part", "Where", "Off switch / undo"], [
    ["HQ website", "nginx site 'ag_hq', files in /var/www/ag_hq/htdocs, login file outside the web root, HTTPS (Let's Encrypt)", "Remove the site link and reload nginx"],
    ["Data collector", "/usr/local/lib/ag-hq (read-only database queries, totals only); timers in /etc/cron.d/ag-hq: every minute (today), every 30 minutes (history), 09:00 IST (alert email)", "Delete /etc/cron.d/ag-hq"],
    ["Phone inbox", "Separate PHP worker running as its own user 'aghq' with no access to WordPress; saves to /var/lib/ag-hq/inbox; 1 GB per file, 20 GB total", "Remove /etc/ag-hq/inbox.enabled"],
    ["Backups", "Every change backed up under /var/backups/azanguru/ with the date; written in the AzanGuru ledger", "Restore the backed-up file"],
], [3.0, 9.6, 4.0])
doc.add_heading("Security measures", level=2)
bullets(["Password login on the whole site; pages hidden from search engines; no framing; HTTPS only.",
         "The phone inbox accepts posts only from the HQ page itself (anti-forgery header and origin check), only known file types, and never runs uploaded files.",
         "Keys and tokens are never written in chat, documents or code; they will be stored on the server readable by the system only.",
         "Read-only database access for numbers; no learner personal data leaves the database.",
         "After the November 2026 security incident: the inbox runs isolated from WordPress, and planned GitHub keys are split (read-only for drafts, write only for data)."])

# ---------------- 9. Brand ----------------
doc.add_heading("9. Brand quality without the founder", level=1)
bullets(["Brand kit: colours, fonts, logo on a cream badge for dark/green backgrounds, plain logo for light backgrounds, safe zones for 9:16, 4:5 and 1:1.",
         "Automatic brand check on every image and video frame: logo visibility (contrast at least 3:1), text contrast (at least 4.5:1), text inside safe zones, button word 'Join Course' in English, never the word 'lifetime' (we say: 'Learn for as long as you need. No expiry.').",
         "Example fixed on 15 Dec: the green half of the logo disappeared on green backgrounds; all 8 images were remade with the badge and pass the check."])

# ---------------- 10. Video ----------------
doc.add_heading("10. Video studio: faces, voices, characters (plan)", level=1)
table(["Format", "How it is made", "When used"], [
    ["Face avatar", "AI avatar of the founder or Imran sahab from their own original footage, speaking the script in their cloned voice with lip-sync", "When results show faces work best"],
    ["Voice-over", "Cloned or real voice over B-roll, text and Quran-text animation", "Fallback, or when voice-overs work best"],
    ["Character", "An original AzanGuru animated character (no real person's likeness)", "Series and kids/family content"],
    ["Text only", "Kinetic text and music (current format)", "Always available"],
], [3.0, 9.4, 4.2])
bullets([("Choosing the format: ", "the Content Strategist reads past results (views, watch time, saves, clicks by format), keeps the winner and tests about 30% new."),
         ("Cheapest workable vendors (estimate): ", "ElevenLabs (voice clone) + HeyGen (photo avatar API), about USD 62 / Rs 5,600 a month for 20 videos of 40 seconds. Prices are from blogs and not yet confirmed with the vendors; a 1-minute pilot comes first."),
         ("Consent: ", "Imran sahab signs a written consent before any clone (draft ready). Clones are only for AzanGuru teaching and marketing; either person can withdraw and the clone is deleted."),
         ("Disclosure: ", "AI-made faces/voices carry the platform's AI label (Meta 'AI info', YouTube altered-content setting).")])

# ---------------- 11. Connections ----------------
doc.add_heading("11. Connections: one at a time with the founder", level=1)
table(["#", "Connection", "Unlocks", "Status"], [
    ["1", "HQ phone inbox", "Answers, voice and uploads from the phone", "Done (15 Dec)"],
    ["2", "GitHub private repositories + Claude GitHub app", "AI office runs on its own schedule", "Next"],
    ["3", "Meta read-only token", "Automatic ad spend, cost per purchase, post results", "Waiting"],
    ["4", "LinkedIn developer app", "LinkedIn posts after Approve", "Waiting"],
    ["5", "YouTube (Google Cloud)", "Shorts upload after Approve, Shorts results", "Waiting"],
    ["6", "Search Console (read-only)", "SEO desk works on real search data", "Waiting"],
    ["7", "Meta publish permission", "Instagram/Facebook posts after Approve", "Waiting"],
    ["8", "Voice + face vendor, Imran sahab's consent", "Avatar and voice-over videos", "Waiting (pilot first)"],
], [0.8, 5.6, 6.6, 3.6])

# ---------------- 12. Costs ----------------
doc.add_heading("12. Costs", level=1)
table(["Item", "Cost", "Note"], [
    ["Server code jobs and website", "Rs 0 extra", "Runs on AzanGuru's existing server"],
    ["AI office", "Rs 0 extra", "Uses the existing Claude subscription limits; Sonnet/Haiku only"],
    ["Voice + avatar vendor", "About Rs 5,600/month (estimate)", "Only after the pilot and the founder's decision"],
    ["Meta, LinkedIn, YouTube, Search Console APIs", "Rs 0", "Free developer access"],
], [5.4, 4.6, 6.6])

# ---------------- 13. Progress ----------------
doc.add_heading("13. Progress", level=1)
doc.add_heading("Done", level=3)
bullets(["hq.azanguru.com with HTTPS and login (14 Dec).",
         "Read-only collector: history every 30 minutes, today every minute, 09:00 IST alert email (14-15 Dec).",
         "Interactive dashboard: money row, GST toggle, Today/Yesterday/7/30 days, charts with tap/hover values, campaign table, explanations on every tile (15 Dec).",
         "16 desks with rules; task board; hand-offs; review loop; publishing gate (15 Dec).",
         "Phone inbox on the server: answers, voice recording, uploads, give work (15 Dec).",
         "Brand kit and automatic brand check; 8 images fixed (15 Dec).",
         "First weekly content run: trends, 7 posts, images, one video, two blog drafts, ads health, checkout-recovery review, finance and investor drafts (14 Dec).",
         "Vendor research and consent draft for voice/face (15 Dec)."])
doc.add_heading("Next", level=3)
bullets(["Step 2: private GitHub copy + scheduled AI office (daily, weekly, monthly).",
         "Server picks up phone answers and turns them into tasks automatically.",
         "Step 3: Meta read token, then hourly automatic ads data.",
         "Connections 4-8 one by one; then the Social Publisher starts posting approved items."])
doc.add_heading("Waiting on the founder", level=3)
bullets(["Approvals for the 15, 17 and 21 Dec posts; ads budget decisions; checkout-recovery decisions.",
         "Founder story answers (for LinkedIn and investors); a scholar's name for religious checks.",
         "Voice recordings / original footage; Imran sahab's written consent; vendor choice after the pilot."])

# ---------------- 14. Changelog + glossary ----------------
doc.add_heading("14. Change log", level=1)
table(["Date", "Change"], [
    ["14 Dec 2026", "HQ plan v1.1; 16 desks; first weekly run; hq.azanguru.com live; read-only collector every 30 minutes; alert email."],
    ["15 Dec 2026", "Design v2 (office, hand-offs, phone, video plan). Live data every minute. Dashboard v2 with GST toggle. Phone inbox. Brand kit and check. Connections guide. This document."],
], [3.0, 13.6])
doc.add_heading("15. Simple glossary", level=1)
table(["Word", "Meaning"], [
    ["Desk / agent", "One AI worker with one job."],
    ["Cron", "A server timer that runs a job automatically (every minute, every 30 minutes, daily)."],
    ["Cost per purchase", "Ad spend divided by purchases. 'Ours' uses AzanGuru's real paid orders; 'Meta' uses purchases Meta counts for its ads."],
    ["ROAS", "New sales divided by ad spend. 2.0 means Rs 2 of new sales for every Rs 1 of ads. Monthly fees of old learners (recurring) are not counted."],
    ["GST on ads", "Meta adds 18% GST to ad spend in India; 'With GST' shows the real money paid."],
    ["Token / API key", "A digital pass that lets HQ read or post on a platform. Never shared in chat."],
    ["Sonnet / Haiku / Opus", "Claude AI models: Haiku light, Sonnet main worker, Opus the most capable (used only for design)."],
], [4.0, 12.6])

doc.save(OUT)
print("saved", OUT)
