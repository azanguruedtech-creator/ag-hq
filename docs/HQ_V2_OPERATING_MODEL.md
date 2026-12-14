# AzanGuru HQ v2: how the office works

Status: design v2.0, 14 Dec 2026, by Opus. Builders: Sonnet/Haiku. Scheduled AI runs: Sonnet or lower, never Opus.

## 1. Three layers

| Layer | Runs where | Costs | What |
|---|---|---|---|
| 1. Code jobs | production server cron | ₹0, no Claude needed | live business data every minute, full data every 30 min, 09:00 alert mail, phone inbox, media render worker |
| 2. AI office | Anthropic cloud, scheduled, from GitHub repo `ag-hq` | Claude subscription limits (Sonnet/Haiku) | thinking work: brief, plans, scripts, blogs, images, reviews |
| 3. Paid tools | vendors the owner pays (voice clone, face avatar/lip-sync) | owner's monthly plan, spending cap at vendor | only called by Layer 1 code from a render job the AI wrote |

The AI never pays, never publishes, never touches checkout, payments, OTP or learner data. Everything is a draft until the owner says yes.

## 2. The office: desks, a task board, a manager

- 16 desks (`.claude/agents/*.md`). Chief of Staff is the manager.
- **Task board**: `tasks/<id>.json`, one file per task. Fields:
  `id, title, from, to, status, priority, brief, inputs[], outputs[], needs_owner{type,question,options}, due, created, updated, history[]`.
  - `status`: `open → doing → review → done`, or `needs-owner` or `blocked`.
  - `from`: a desk or `owner`. `to`: a desk, or `owner` for a question.
- **Handoff rule**: if a desk needs something another desk can make (logo variant, thumbnail, script, data table), it creates a task for that desk with `tools/task.py new`. It does not ask the owner. It asks the owner only for what no desk can make: decisions, money, consent, his own voice or face, scholar checks.
- **Review loop**: every image, video or post goes `review` to Guardian.
  - Guardian runs `tools/brand_check.py` and its own checks.
  - On FAIL it reopens the task to the maker with the exact reason.
  - Up to 2 rounds; after that the task goes to `needs-owner`.
- **Reporting**: each desk logs one line in `logs/activity.md` and updates `status/<desk>.json` at the end of every run.
  - Chief of Staff reads all of that daily and writes `out/brief/<date>.md`: what each desk did, what is stuck, what the owner must decide (max 5 items, ranked).

## 3. Schedule (cloud, Sonnet, connectors off)

| When (IST) | Run | Does |
|---|---|---|
| Daily 09:15 | Office day | Chief of Staff reads data, tasks and owner answers; dispatches due tasks to desks (max 6 per day); runs Guardian on the results; writes the brief |
| 12:15, 15:15, 18:15, 21:15 | Owner requests | only if the owner added a task or an answer since the last run; otherwise exits at once |
| Monday 10:00 | Content week | trends → content plan (format chosen from results) → scripts → images/video jobs → Guardian → fixes |
| Thursday 10:00 | Search and LinkedIn | SEO blog draft and LinkedIn drafts |
| 1st of month, 10:00 | Money and investors | finance summary and investor update draft |

Budget guard: each run stops after its listed work. No run calls Opus. Haiku is used for formatting and summaries.

## 4. Owner on the phone (hq.azanguru.com)

- Top of page: live business (every minute), then **Needs you** cards.
- Every **Needs you** card is a button. It opens a form that fits the request type:
  - `yesno`: Approve / Change / Reject, plus an optional note.
  - `text`: answer box.
  - `voice`: record in the browser (mic button) or upload an audio file.
  - `video`: upload from the gallery (for example face footage for the avatar).
  - `file`: any document or image.
- **Give work** button: pick a desk (or "Chief of Staff decides"), type or record the task. It becomes `tasks/<id>.json` with `from: owner`.
- Backend: a small PHP endpoint on hq.azanguru.com.
  - Own PHP-FPM pool and Unix user `aghq`, with no access to WordPress.
  - Behind the existing login, plus a CSRF token.
  - Size and type limits; files stored outside the web root in `/var/lib/ag-hq/inbox/`.
  - Off switch: a `/etc/ag-hq/inbox.enabled` flag file.

## 5. How data and answers move

```
server collector ──► GitHub ag-hq-data (totals + owner's text answers/tasks; no learner personal data)
                                    │
cloud office run (Sonnet) ◄─────────┘   reads data + answers, writes drafts/tasks
        │
        └──► GitHub ag-hq ──► server pulls every 10 min (read-only key) ──► builds site ──► hq.azanguru.com
media (voice, face video, renders) stays on the server; tasks refer to it by id
```

- The server holds 2 GitHub deploy keys:
  - Read-only for `ag-hq`.
  - Write for `ag-hq-data` only.
  If the server is ever hacked again, drafts and agent rules stay safe.

## 6. Video studio v2: faces, voices, characters

**Formats the Content Strategist can choose each week, from last weeks' results:**

1. **Face avatar**: owner or Imran sahab, cloned from their own original footage. The script is spoken in their cloned voice with lip-sync.
2. **Voice-over**: cloned or real voice over B-roll, text and Quran-text animation.
3. **Character**: an original animated AzanGuru character (designed by Image Studio; a character sheet in `brain/brand-kit/characters/`).
4. **Text only**: kinetic text and music (today's format).

**Choosing the format:**
- Per post, the Strategist reads `brain/data/content-results.md`: views, watch time, saves, link clicks, by format.
- It keeps a "winner" format and puts about 30% of posts into tests.
- If face avatar is not available (no consent, vendor down, cap reached), it falls back to voice-over, then text.

**Making a video:**
- Video Studio writes a **render job** (`out/video/<date>-<slug>/job.json`): format, script, voice id, avatar id, scenes, captions, music.
- The server render worker (code) sends it to the vendor, downloads the result, adds brand intro/outro and captions with ffmpeg, then sends it to Guardian review.

**Rules:**
- **Consent**: written consent from Imran sahab before any clone of his face or voice. The owner signs his own.
  - Clones are used only for AzanGuru teaching and marketing.
  - Either person can withdraw consent, and then the clone is deleted at the vendor.
- **Disclosure**: AI-made faces and voices get the platform's AI label (Meta "AI info", YouTube altered-content setting).
- **Religious accuracy**: no Quran recitation by a cloned voice. Recitation is always a real recording. Any ruling or fiqh claim needs a scholar check.

## 7. Brand quality without the owner

- `brain/brand-kit/`: logo variants for dark, light and photo backgrounds; colours; fonts; safe zones; character sheets; do and don't examples.
- `tools/brand_check.py` runs automatically on every image and on video frames:
  - The logo must sit on its light badge, or have contrast of at least 3:1 against the area around it.
  - Text contrast of at least 4.5:1.
  - Text inside the safe zone.
  - The "Join Course" label is in English.
  - No "lifetime" wording.
  - Minimum font size.
- Guardian adds visual review. A failure goes back to the maker automatically (see the review loop in section 2).

## 8. What only the owner can do (one-time)

1. Say yes to the two private GitHub repos and install the Claude GitHub App on them.
2. Choose and buy the voice/avatar plan (options and current prices: `docs/research/avatar-voice-vendors.md`).
3. Get Imran sahab's written consent (draft: `docs/consent/voice-face-consent.md`).
4. Upload original footage and voice samples from the phone (Needs you cards say exactly what to shoot).
5. A Meta read-only token for Instagram/Facebook post results (so the Strategist can see which format wins).
