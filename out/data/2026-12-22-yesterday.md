# Kal (21 Dec 2026) vs pehle ke din — DRAFT

Source: ag-hq-data/data/metrics.json (generated 22 Dec 2026 11:00 IST), live.json (22 Dec 11:10 IST). Baseline = 14-19 Dec (6 din) ka average.

| Metric | 21 Dec | 20 Dec | Avg 14-19 Dec |
|---|---|---|---|
| Orders | 15 | 18 | 5.0 |
| Revenue (Rs) | 13,417 | 15,664 | 4,218 |
| Signups | 619 | 564 | 201 |
| Active learners | 526 | 441 | 268 |
| Pending | 34 | 28 | 5-26 range |
| Failed | 4 | 0 | 0 (har din) |

## Kya badla
- Signups lagbhag 3x (619 vs ~201) aur learners lagbhag 2x (526 vs ~268). Spike 20 Dec se shuru hua, 21 ko bhi bana raha.
- Orders aur revenue bhi 3x ke aas-paas; 20 Dec ke baad 21 Dec thoda kam (15 vs 18 orders, 13,417 vs 15,664).
- Order per signup lagbhag same: 15/619 = 2.4% vs 30/1205 = 2.5% (14-19 Dec). Yani zyada traffic aaya, conversion nahi badla.
- Average order value: Rs 894 (13,417/15) vs Rs 844 (25,309/30). Thoda upar, bada fark nahi.
- Pending 34 = poori 95-din series ka sabse high (pehle max 28 tha, 26 Nov aur 20 Dec). Failed 4 = 7 Dec ke baad pehli baar 4.
- Aaj (22 Dec, 11:10 tak, adhura din): 3 orders, Rs 1,729, 121 signups, 2 failed. Last paid 07:03 IST, Rs 949.

## Likely why
- Signup surge ke wajah se orders badhe. Surge ka source data mein nahi hai (kaunsa post/ad/link). Ads data cloud mein nahi, to ad ka haath confirm nahi kar sakte.
- Pending/failed badhna volume ke saath consistent hai. Alerts: pichle 24h mein 807 login errors (401): no_header 567, jwt_expired_legacy 204, jwt_expired_session 20. Razorpay creation failed 3 aur invalid_course 4 bhi isi list mein hain, to kuch payment attempts atak sakte hain (cause confirm nahi).
- Retention 7d: checkout_abandon 273, unpaid_order 95 — pending orders ko follow-up ka mauka.

## Missing / next
- Traffic source: UTM ya ads export chahiye (ads.json purana ho sakta hai) taaki spike ka reason pakka ho.
- Failed 4 ki reason-wise breakdown nahi mili. MAC: task se payment logs check ho sakte hain (Mac/server kaam).
- Koi learner personal data use nahi hua.
