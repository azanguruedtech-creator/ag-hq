# Kal ke numbers (20 Dec 2026) - DRAFT

Source: ag-hq-data metrics.json (generated 21 Dec 11:00 IST) aur live.json (21 Dec 11:10 IST). Sab din IST.
"7-din average" = 13 se 19 Dec (kal ko chhod ke, taaki kal khud average mein na aaye).

| Number | 20 Dec | 19 Dec | Change | 7-din avg | vs avg |
|---|---|---|---|---|---|
| Orders | 18 | 5 | +13 | 4.9 | 3.7x |
| Revenue (Rs) | 15,664 | 4,086 | +11,578 (3.8x) | 4,151 | 3.8x |
| Signups | 564 | 202 | +362 (2.8x) | 212 | 2.7x |
| Active learners (series "learners") | 441 | 232 | +209 (1.9x) | 275 | 1.6x |
| Pending orders | 28 | 5 | +23 | 14.1 | 2.0x |
| Failed orders | 0 | 0 | 0 | 0 | 0 |
| Avg order value (Rs, revenue/orders) | 870 | 817 | +53 | 855 | similar |
| Orders per 100 signups | 3.2 | 2.5 | +0.7 | 2.3 | upar |

Context (95-din series, 18 Sep se): 15,664 is sabse zyada daily revenue is series mein (pichla best 15,555 on 9 Dec). 18 orders = 9 Dec (19) ke baad doosra best. 564 signups 27 Sep ke 3,775 spike ko chhod ke sabse zyada.

## Kya badla
- Orders aur revenue ek hi din mein 3-4x. Order value lagbhag same (Rs 870 vs 855 avg), to jump volume ka hai, mehnge plan ka nahi.
- Signups 2.8x aur learners 1.9x bhi badhe, aur orders per 100 signups bhi thoda upar (3.2 vs 2.3 avg).
- Pending 28 bhi 26 Nov (28) ke baad sabse unchi; kal ke zyada orders ke saath pending bhi badha. Aaj subah tak 12 par aa gaya.
- Failed 0. Aaj (21 Dec, 11:10 tak, adhoora din): 4 orders, Rs 3,946, 3 failed, signups 163-166. Last paid 10:56, Rs 949. Is se kal ke saath tulna nahi karni.

## Shorts / AI / free pass (metrics.json periods)
- Shorts: kal 345 views, 114 viewers. 7-din total 2,166 views / 539 viewers (roz ~309 views, ~77 viewers; 7d mein kal bhi shamil hai, to rough tulna).
- AI help: kal 35 requests, 11 users, cost USD 0.06 (7d: 267 requests, 60 users, USD 0.49).
- Free pass started: kal 2 (7d: 29, roz ~4). Thoda neeche.
- Parivartan 19 Dec ke saath nahi nikal sakte: periods mein "day before" nahi hai.

## Shayad kyun (pakka nahi)
- Signups aur orders saath badhe, to kal koi traffic ya promo push hua hoga. Data mein is ka source/campaign column nahi hai, to kaaran confirm nahi ho sakta.
- Ads data (ads.json) is run mein nahi dekha; Meta spend ya post/reel schedule se match karna baaki hai. Social Publisher ya performance-marketing desk batayein kal kya chala.
- Ek din ka spike hai; 15 Dec se 19 Dec tak orders 3-8 the. Agle 2-3 din dekhne honge ki naya level hai ya sirf ek din.

## Alert
- Login 401 errors pichle 24 ghante (11:00 tak): 648 (no_header 363, jwt_expired_legacy 267, baaki chhote). Kal ke signups ke saath ye badha ya purana hai, trend data nahi hai. Runbook: docs/AUTH_401_429_RUNBOOK.md.

## Missing
- Traffic source / campaign-wise split, 19 Dec ka shorts/AI/free pass number, 401 ka pichla din. Kaise milega: ads.json refresh, ya server export mein per-day source aur 401 series.
