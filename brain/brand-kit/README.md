# AzanGuru brand kit

Checked automatically by `tools/brand_check.py` (exit 1 on FAIL). Assets are rebuilt by `python3 brain/brand-kit/make_assets.py`.

## Colours
| Use | Hex |
|---|---|
| Deep green background (top to bottom gradient) | #063F2F to #03221A |
| Logo dark-green half | #024136 |
| Cream (text, badge) | #FAF3E0 |
| Gold (CTA button, accents, brand word) | #E2B860 |
| Logo gold / orange arcs | #FFB000 / #FF8A00 |
| Ink on gold button | #041E16 |
| Soft body text on green | #E8EEE0 |

## Fonts
Poppins only: Black (big numbers), Bold (headlines, button), SemiBold (brand word), Light (sub text, counters). Headline 90 px or more, sub text 46 px or more, nothing under 32 px.

## Logo rules
- Files: `logo-badge-light.png` (cream rounded badge, for dark and green backgrounds), `logo-plain.png` (light backgrounds only), `logo-mono-white.png` (single-colour white, only on photos or dark non-green backgrounds where the full-colour logo does not fit).
- On green or any dark background the logo ALWAYS sits on the cream rounded badge with padding. Never place the plain logo on green: its dark-green half disappears.
- Minimum size: badge 220 px wide on a 1080 px canvas (plain logo 160 px wide).
- Clear space: at least 40 px around the badge; nothing touches it.
- Never recolour, stretch, rotate, add shadow or put it on a busy photo without the badge.

## Safe zones (keep text, logo and buttons inside)
- 1080x1920 (Reels/Stories/thumbnail): 60 px left and right, 200 px top, 250 px bottom.
- 1080x1350 (4:5 carousel): 60 px on every side.
- 1080x1080 (square): 60 px on every side.

## Text and wording
- Text contrast at least 4.5:1 against its background (cream on green is about 12:1).
- Button word is English: "Join Course" (other CTAs such as "Download the App" only when deliberate; the checker warns).
- Never write "lifetime". Say "Learn for as long as you need. No expiry."
- Body text may be simple Hinglish; the brand name is written AzanGuru (voice input: "अज़ान गुरु").

## Do
- Badge logo, cream headline, gold accent line and button.
- Write a `<file>.brand.json` sidecar next to every image (logo box, text boxes with colours, cta) and run `tools/brand_check.py` before handing over.

## Don't
- Plain logo on green. Gold text on cream. Light grey text on green below 4.5:1.
- Text or logo in the platform UI zones. The word "lifetime". A real person's likeness without written consent.

## Sidecar format
`{"canvas":[w,h],"logo":[x,y,w,h],"texts":[{"box":[x,y,w,h],"text":"..","fg":"#hex","bg":"#hex optional"}],"cta":"Join Course"}`
