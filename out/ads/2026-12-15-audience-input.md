# Audience input for content-strategist (DRAFT, read-only)
Source: ads data from 2026-12-15T15:05 IST (data/ads.json, generated_at). Account 28976220638679550 only (AzanGuru portfolio). Aaj ka din partial. Health check 2026-12-14 bhi padha. Koi ad chalaya/badla nahi.

## Sabse pehle: kya data mein NAHI hai
ads.json mein sirf account daily totals + campaign totals hain. Creative, hook, format (video/image/reel), audience (age, gender, city, interest) ka koi breakdown nahi hai. Health check mein bhi "Ad-level creative data NOT pulled".
Isliye "audience ko kaunsa creative/hook pasand" yeh data se abhi **prove nahi hota**. Neeche sirf wahi hai jo numbers dikhate hain; baaki guess hai aur guess ki tarah likha hai.
Kaise milega: Meta Ads Manager se ad-level report (Ads tab, last 30d): ad name, spend, CTR, purchases, hook rate (3s video plays / impressions), thumb-stop, plus breakdown Age/Gender, Placement, Region. Export CSV owner ya local session se (cloud mein Meta tools nahi).

## Jo numbers se pakka dikhta hai
1. Purchase campaign hi kaam kar raha hai. "Sales campaign_29Oct": 7d spend INR 25,142, 47 purchases, INR 535 each (30d: INR 88,378, 135 purchases, INR 655). Account ke 7d purchases (49) mein se 47 isi se.
2. Pichle 7 din behtar the pichle se pehle 7 din se (account, daily rows):
   - 9-15 Dec: spend INR 32,881, 49 purchases, value INR 45,918, INR 671/purchase, value/spend 1.40.
   - 2-8 Dec: spend INR 31,463, 33 purchases, value INR 29,581, INR 953/purchase, value/spend 0.94.
   Meta-attributed hai (website+app), profit nahi; GST/costs alag.
3. Best din: 9 Dec (13 purchases, INR 11,928), 11 Dec (11), 12 Dec (10). Kamzor: 13-14 Dec (2 purchases each) halanki spend 6,229 / 4,925. Kya badla (creative ya audience) yeh data nahi batata; ad-level export chahiye.
4. Purchase values mostly INR 999 ke multiples (999, 1,998) dikhte hain: log ~999 wale offer par khareedte hain. Course/plan ka naam data mein nahi hai, to yeh sirf pattern hai.
5. Click-through ka signal mixed hai: 9-15 Dec CTR 2.43% (24,947 clicks / 1,027,674 impr), 2-8 Dec 6.18%, jabki purchases badhe. Matlab zyada clicks = zyada purchases nahi. Late-Nov/early-Dec ke bade click spikes (e.g. 23 Nov 51,035 clicks) low-intent ya inflated lagte hain (health check ne bhi CTR inflated bola). Content ko "click-bait" par nahi, purchase-intent par judge karo.

## Kya audience ko kam pasand aaya (campaign level)
- Digital Quran Pen (NowM10) sales, paused: 30d INR 10,596, 5 purchases, INR 2,119 each. Physical/gadget angle weak raha.
- "Sales Quran family" paused: INR 4,913, 1 purchase.
- Ammi-Abbu post (tohfa angle), paused: INR 3,846, 0 purchases.
- App install Android: 7d INR 3,152, 0 purchases (30d 2). Installs sasti hain (health check: INR 0.94-0.98) lekin purchase tak nahi pahunchti.
- FREE7 StartTrial Web+App: 7d INR 4,587, 2 purchases. Trials ka count ads.json mein null hai; health check (14 Dec) ke hisaab se 7d 286 trials, INR 17.44 each (alag data date). Trial-to-paid hamari side se check karna hoga.

## Content-strategist ke liye halka direction (hypothesis, test karna hai)
- Jo cheez bik rahi hai (course purchase, ~999 price points) uske around content banao: seekhne ki shuruaat, "Learn for as long as you need. No expiry.", CTA "Join Course".
- Gadget (pen) aur sirf "tohfa" angle abhi mat dohrao jab tak ad-level proof na ho.
- FREE7 trial ko ek test hook rakho, par claim sirf brain/ ke numbers se.
- Har naye creative ko ad name mein hook/format tag do (e.g. HOOK-sawal / FMT-reel) taaki agla export seedha padh sake.

## Missing / next
- Ad-level + breakdown export (upar). Iske baad main hook/format/audience ranking bana dunga.
- Trials per day (ads.json mein null), purchase ka course/plan naam.
