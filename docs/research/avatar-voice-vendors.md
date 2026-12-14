# Avatar + voice vendors for AzanGuru Reels/Shorts (research, 14 Dec 2026)

Scope: cloned Hindi/Urdu voice + lip-synced face avatar of the founder and Imran sahab, API-driven, 1080x1920, 20-60 s. Quran recitation is never cloned.
FX assumption: 1 USD = about Rs 90 (not verified live). Volume used for costing: 20 videos x 40 s = about 13.3 min/month.
Honesty note: this was a bounded web pass. Many prices come from third-party blogs, not vendor pages. Anything marked "not verified" must be checked on the vendor page or with sales before paying. Hindi/Urdu lip-sync quality could not be verified from the web at all: **run a 1-minute pilot with Imran sahab's real footage before committing.**

## Comparison

| Vendor | Hindi / Urdu | Own-footage avatar and API | Price found (date, source) | Notes |
|---|---|---|---|---|
| HeyGen | Hindi yes; Urdu not verified | Custom Digital Twin via API is **Enterprise API only** (custom quote). Photo avatar (Avatar IV) via API is self-serve | API is pay-as-you-go from $5 (Feb 2026 change; free API credits ended). About $1/min Avatar III, $3/min Photo Avatar, $4/min Digital Twin (HeyGen help center, Dec 2026). Credit figures conflict across blogs | Best-known quality. [HeyGen API pricing](https://help.heygen.com/en/articles/10060327-heygen-api-pricing-subscriptions-explained), [credits](https://help.heygen.com/en/articles/10060327-heygen-credits) |
| ElevenLabs (voice only) | Hindi yes; Urdu not verified | Instant clone on Starter ($6); Professional clone on Creator ($22)+; PVC needs voice-captcha verification and only your own voice | Free $0, Starter $6, Creator $22, Pro $99, Scale $299, Business $990 per month (third-party summaries, Dec 2026). API billed by characters, separately. [pricing](https://elevenlabs.io/pricing/api), [summary](https://dev.to/techsifted/elevenlabs-pricing-2026-plans-credits-and-api-costs-explained-1549) | Clone cannot be downloaded. Check Hindi PVC availability in a trial. |
| Synthesia | Hindi listed in many sources; Urdu not verified | Custom avatar from own footage is a higher plan feature; details not verified | Interactive Avatars API $0.10/min (vendor page; that is for live agents, not rendered Reels). Starter about $19-29/mo, Pro about $89 (sources disagree; Creator renamed Pro 1 Oct 2026). [API pricing](https://www.synthesia.io/api-pricing) | Corporate-training look; 16:9 oriented. Not first choice. |
| D-ID | Not verified | Not verified | About $0.59-1.93 per finished minute, 15 s billing steps (blogs, Dec 2026; vendor does not publish clearly). [source](https://www.activepieces.com/blog/d-id-pricing-2026-every-plan-cost-and-limit) | Cheapest per minute, quality for Hindi unknown. |
| Hedra | Not verified | Image/video + audio to talking video; custom character from own photo | No API price found. Credit subscriptions only. | Not verified. |
| Captions / Mirage | Hindi dubbing in 30+ langs claimed; avatar Hindi not verified | Image + audio to video (Avatar X) | API about $0.175/s (6 s steps) = about $10.5/min (Mirage docs via search, Dec 2026); fal resells at $0.30/s. [Captions API pricing](https://captions.ai/help/docs/api/pricing) | Expensive per minute. |
| Tavus | Not verified | Replica from own footage; API-first | Per-minute price not found. Blog mention about $0.37/min Starter, unverified. | Aimed at conversational video; not verified for this use. |
| Sarvam (India) | Hindi native; Urdu not verified (11 Indian langs) | TTS only, no avatar | Bulbul v3 Rs 30 per 10k chars; v2 Rs 15; V4 Flash Rs 20 (vendor docs, Dec 2026). Voice cloning: docs say Rs 30/10k, a third party says not offered, **unresolved**. [Sarvam pricing](https://sarvam.ai/api-pricing) | Very cheap Hindi voice (40 s is about 600 chars, so 20 videos cost about Rs 40-60). Best naturalness for Hindi, but not Imran's own voice unless cloning is confirmed. |

Not verified for any vendor: exact footage length for a custom avatar, consent-video format, deletion SLA, spending caps, watermark on lower plans. Typical practice (confirm in each dashboard): consent video or spoken consent statement required for custom avatars; free tiers carry watermarks; commercial use needs a paid plan; set a prepaid/credit limit to cap spend. Ask vendor support in writing for the deletion process and a deletion confirmation.

## Monthly cost, 20 videos x 40 s (about 13.3 min)

| Stack | Parts | USD/mo | INR/mo (approx) |
|---|---|---|---|
| **Cheapest workable** | ElevenLabs Creator $22 (Professional clone, Hindi voice) + HeyGen API Photo Avatar (Avatar IV) $3/min x 13.3 = about $40 | about $62 (+ small API chars) | about Rs 5,600 |
| Even cheaper, riskier | Sarvam TTS (about Rs 50) + D-ID API $0.6-1.9/min = $8-26 | about $9-27 | about Rs 800-2,500 (Hindi lip-sync and likeness not verified) |
| **Best quality** | ElevenLabs Pro $99 (or Creator + overage) + HeyGen Enterprise Digital Twin (about $4/min = $53 usage, plus an Enterprise contract fee, **not verified**) | about $150 plus contract | about Rs 13,500 plus contract; ask sales for a quote |

Recommendation: start with the cheapest stack for a 2-week pilot (HeyGen Photo/Avatar IV plus ElevenLabs clone). If Imran sahab's likeness or Hindi lip-sync is weak, ask HeyGen sales for the Digital Twin API quote. Use the same ElevenLabs audio in both. Keep real footage for anything religious or recitation.

## What to shoot (founder and Imran sahab, each)

Vendor-specific footage rules were not verified; this list matches common Digital Twin requirements (HeyGen-style). Re-check on the vendor page before shooting.
- Length: 2-5 minutes of continuous talking to camera (more variety is better), plus 30-60 min of clean voice for the voice clone (ElevenLabs PVC works best with 30+ min; Instant clone needs about 1 min).
- Framing: vertical 1080x1920 or 4K horizontal with face and shoulders centred; camera at eye level, lens about 1 m away, phone is fine on a tripod. Only one person in frame.
- Light: soft daylight facing a window or two soft lights at 45 degrees; no strong shadow on the face, no backlight.
- Background: plain, uncluttered, matte; no moving objects or people. Keep the same background for all clips.
- Look: clean, same outfit and cap/beard as final videos; no sunglasses; avoid hand gestures covering the face; mouth fully visible. Natural pauses, head mostly steady, small natural hand movement.
- Audio: quiet room, no echo, lapel or phone mic close to the mouth, no music or fan. 48 kHz WAV if possible.
- Script to read: 5-10 minutes of normal Hinglish teaching sentences (greetings, course explanation, numbers, names like "Azan Guru", Quran-class terms) so all mouth shapes and brand words appear. Do not include recitation of Quran verses.
- Consent: record the person saying on camera: "Main, [full name], apni marzi se AzanGuru ko apni awaaz aur shakal ka AI version banane aur sirf AzanGuru ki teaching aur marketing me use karne ki ijazat deta hoon. Aaj ki tareekh [date] hai." Also sign the written form in `../consent/voice-face-consent.md`. Only the person himself may submit his own clone to the vendor.

## Platform rules

- Meta (Instagram, Facebook): realistic AI photos, video and realistic-sounding audio may need an "AI info" label; unlabeled realistic AI content can be penalised. [Meta help](https://www.meta.com/id-id/help/artificial-intelligence/1783222608822690/)
- YouTube: creators must disclose meaningfully altered or synthetic content that looks realistic, at upload; it does not limit reach or monetisation. A May 2026 update makes the label more prominent. [YouTube help](https://support.google.com/youtube/answer/14328491), [YouTube blog](https://blog.youtube/news-and-events/improving-ai-labels-viewers-creators/)
- Plan: always tick the AI/synthetic disclosure on both, and add a short on-screen line "AI-assisted video" in the render worker. Dec 2026 policy text should be re-read before launch.
