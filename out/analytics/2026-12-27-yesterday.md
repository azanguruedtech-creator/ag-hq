# Kal ke numbers: 26 Dec 2026 (Sat, IST) - DRAFT

Source: ag-hq-data/data/metrics.json (generated 27 Dec 2026 11:00 IST) aur live.json (27 Dec 11:10 IST).
"7d avg" = pichle 7 din 19-25 Dec (kal ko chhod ke), series se meri gunti. Aaj (27 Dec) ka din adhura hai, compare nahi kiya.

## Seedha comparison
| Metric | 26 Dec | 25 Dec | 7d avg (19-25 Dec) |
|---|---|---|---|
| Orders (paid) | 8 | 13 (-38%) | 12.4 (-36%) |
| Revenue Rs | 6,233 | 11,169 (-44%) | 10,589 (-41%) |
| Avg order value Rs | 779 | 859 | 852 |
| Pending orders | 29 | 29 | 25.4 |
| Failed | 0 | 0 | 0.9 (6 in 7 din) |
| Signups | 942 | 1,000 (-6%) | 579 (+63%) |
| Learners (series "learners") | 957 | 940 (+2%) | 540 (+77%) |

## Source-wise (metrics.json sources.days)
| Source | Started / Paid / Rs kal | Started 7d avg | Paid 7d avg |
|---|---|---|---|
| App | 31 / 4 / 3,187 | 24.3 | 5.3 |
| Facebook | 5 / 3 / 2,847 | 10.1 | 4.1 |
| Instagram | 0 / 0 / 0 | 2.1 | 1.4 |
| Direct | 1 / 1 / 199 | 1.9 | 1.1 |
Checkout started kul 37 -> paid 8 (21.6%). 25 Dec: 42 -> 13 (31.0%).

## Kya badla
- Revenue aur orders neeche: 25 Dec ke 13 orders se 8. Peak 20-25 Dec ke baad thanda hua.
- Signups/learners ab bhi high (7d avg se bahut upar), par paise nahi aa rahe: signup se order ka ratio gira.
- Pending 29 (25 Dec jaisa), failed 0: payment fail ki problem nahi dikhti.

## Shayad kyun (data se; GUESS likha hai)
1. Facebook traffic kam: started 5 vs 7d avg 10.1 (25 Dec par 6, 20 Dec par 20). Facebook ke paid orders 3 vs avg 4.1. Instagram se kal koi checkout nahi (avg 2.1). Yeh data hai.
2. App se checkout zyada (31) par paid sirf 4 (13%), avg ~22%. Yeh data hai.
3. GUESS: Facebook/Instagram wale kam ads-driven visitors aaye, isliye paid kam. Confirm karne ke liye ads data chahiye; ads.json is run me padha nahi gaya (Meta tools cloud me nahi). Ads spend/reach ke bina yeh pakka nahi.
4. GUESS: Saturday ya festival-season ke baad ka dip. Ek hi Saturday ka data hai, pakka nahi.
5. Signups spike (25-26 Dec ~1000) ka reason data me nahi; source-wise signup split series me nahi hai.

## Baaki signals (kal vs aaj-ka-adhura, periods)
- Shorts: 1,079 views, 324 viewers (kal). 7d total 4,863 views. Pichle din ka alag number nahi hai.
- AI chat: 129 requests, 44 users, cost USD 0.28 (kal). 7d total 602 req, USD 1.21.
- Free pass: kal 0 started (7d me 11, 30d me 555).
- Alerts: none. auth401 pichle 24h: 299 (jwt_expired_legacy 155, bad_header 144); iska purana comparison data me nahi, isliye trend nahi bata sakta.
- Retention 7d: checkout_abandon 743 flows (sabse bada); unpaid_order 113.

## Missing / kaise milega
- Ads spend, reach, CTR kal ka: ads.json padhna hoga (date dekh ke); cloud me Meta tools nahi.
- Signup source split: metrics me nahi. Data desk se alag query maangni hogi.
- Pichle din ka Shorts/AI number: sirf today/yesterday/7d/30d periods hain.
- Learner personal data kuch use nahi hua.
