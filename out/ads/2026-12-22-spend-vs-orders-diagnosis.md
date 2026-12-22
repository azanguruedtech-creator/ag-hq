# Aaj ka ad spend vs orders: jaanch (22 Dec 2026) — DRAFT

Data: Meta snapshot 22 Dec 21:05 IST (spend GST ke bina; aaj partial), server metrics 21:23 IST. Sirf jaanch, koi badlav nahi.

## Seedha jawab
Dikkat **kharch ka achanak badhna aur har naye order ki mehengi cost** hai. Attribution gap badi wajah nahi hai.

## Numbers (Meta ads.json, din-wise)
| Din | Spend ₹ | Meta purchases | Purchase value ₹ | Server orders | Server revenue ₹ |
|---|---|---|---|---|---|
| 15 Dec | 5,563 | 6 | 6,145 | 8 | 9,593 |
| 16 Dec | 4,572 | 5 | 3,677 | 6 | 4,676 |
| 17 Dec | 2,480 | 2 | 799 | 3 | 1,388 |
| 18 Dec | 493 | 1 | 999 | 3 | 1,779 |
| 19 Dec | 758 | 0 | 0 | 5 | 4,086 |
| 20 Dec | 26,398 | 12 | 11,938 | 18 | 15,664 |
| 21 Dec | 25,678 | 11 | 10,180 | 15 | 13,417 |
| 22 Dec (aaj, partial) | 6,325 | 2 | 1,948 | 5* | 3,677 |

*Aaj ka server count 5 (live.json) / 4 (series); live.json ka 21:23 wala number liya gaya hai.

## Kya dikh raha hai (evidence ke saath)
1. **Spend ~₹0.5-5k/din se ₹26k/din ho gaya (20-21 Dec).** Campaign "Sales / scale / 19dec2026" ACTIVE hai: 7 din mein ₹52,793 spend, 24 purchases, cost per purchase ~₹2,200. Purani "Sales campaign_29Oct" (ab PAUSED) ka 30 din ka cost per purchase ~₹690 tha (121 purchases).
2. **Ek order ki average value ~₹960 hai** (20-21 Dec: Meta purchase value ÷ purchases ≈ ₹925-995, avg ~₹960). ₹2,200 cost per purchase ka matlab har Meta order par lagbhag ₹1,240 ka nuksaan.
3. **20-21 Dec Meta ROAS ≈ 0.42** (₹22,118 value / ₹52,076 spend). Aaj abhi tak ≈ 0.31 (din poora nahi hua, purchases late aate hain).
4. **Spend badhane par orders utne nahi badhe.** 15-19 Dec: ~3-8 orders/din. 20-21 Dec: 15-18 orders/din, yaani ~+10 orders ke liye ~+₹22k extra spend (~₹2,000+ per extra order). Total business revenue (₹13-16k/din) bhi total spend (₹25k+) se kam hai.
5. **Click quality kam:** purchases per click 15 Dec ≈ 0.15%, 20 Dec ≈ 0.07%, 21 Dec ≈ 0.07%, aaj ≈ 0.05%. Click ki cost (spend/clicks) ~₹1.4 se ~₹1.6 — thodi si badhi, asli girawat click ke baad ke conversion mein hai.
6. **App-install campaign** ("AzanGuru App install - Android - Nov 2026 – Copy", ACTIVE): 7 din mein ₹7,804, 3 purchases (~₹2,601 each) — yeh bhi mehenga hai.
7. **Attribution gap chhota hai:** 20-21 Dec Meta ne 23 purchases dikhaye, server par 33 orders (~70% Meta se jud rahe, baaki organic/direct/dusre source). Aaj Meta 2 vs server 4-5. Yaani "orders gayab" nahi ho rahe; ads sach mein kam order la rahe hain.
8. **Payment leak:** server par pending orders 22-34/din aur failed 2-4/din (21-22 Dec). Pending ka matlab checkout shuru hua par paisa nahi aaya. Inme se kuch recover ho sakte hain — yeh alag se dekhna chahiye.

## Likely causes (strongest pehle)
- **A. Scale ek jhatke mein hua (19→20 Dec: ~₹0.8k→₹26k).** Meta ka learning/audience expansion mehnga reach le raha hai. Evidence: spend jump + cost per purchase ₹690→₹2,200. (Mazboot evidence)
- **B. Naye campaign ki audience/creative purani jitni sharp nahi.** Evidence: purchases per click aadhi. Kaunsa ad set/ad kharab hai — **data nahi hai** (neeche dekhein). (Madhyam evidence)
- **C. Checkout/payment mein rukawat.** Evidence: roz 20-30 pending + kuch failed. Kitna kam hota hai click→checkout→payment, **data nahi hai**. (Kamzor evidence, check karna zaroori)
- **D. Aaj ka din partial/raat ka time.** 21:05 tak ke numbers; purchases late attribute hote hain, isliye aaj ka 0.31 ROAS thoda sudhar sakta hai. Par 20-21 Dec ka 0.42 poora din hai, isliye yeh mukhya wajah nahi.

## Jo data cloud mein nahi hai
Ad set / ad level spend aur purchases, placement (FB/IG/Reels), audience, creative, landing-page visits, add-to-cart, checkout shuru, payment fail ki wajah, frequency. ads.json mein sirf account-din aur campaign-level totals hain.

## Recommendation (sirf salaah, kuch badla nahi gaya)
1. Founder Meta Ads Manager mein "Sales / scale / 19dec2026" ka ad set + ad level breakdown (spend, purchases, frequency) dekhein ya export karke bhej dein; sabse mehnge ad sets pehle pehchaane jaayein.
2. Budget ko ek saath bada karne ke bajaye dheere (roz thoda) badhane ka tareeka sochein, aur ₹690 wale purane pattern se compare karein. Faisla founder ka.
3. Pending/failed payments ki list (bina personal data) se dekhein ki checkout kahan atakta hai.
4. App-install campaign ki alag jaanch karein: ₹2,601 per purchase.
