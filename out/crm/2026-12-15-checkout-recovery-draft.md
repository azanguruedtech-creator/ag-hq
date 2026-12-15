# Checkout recovery - next-step draft (2026-12-15)
**DRAFT - owner decides.** Kuch bhejna, pause ya live change nahi. Base: out/crm/2026-12-14-checkout-recovery.md (numbers wahin se: 384 pending vs 249 completed in 30 days; last 7 days push sent: checkout_abandon 433, unpaid_order 128). Koi naya number nahi.

## Next steps (order mein)
1. Pending split (read-only): duplicates / later-paid / real unpaid. Missing: order-level export (no personal data, sirf order id, status, time). Dev se maango.
2. Measurement table banao: order id, segment, touches, channel, first/last touch, paid-within-7-days. Abhi "paid after reminder" count missing hai.
3. Gap close: WhatsApp (approved template, opted-in only) aur email, sirf un ke liye jinhe push nahi pahunchta (no app device). Meta template approval + consent wording owner decision.
4. Legacy `checkout_recovery` double-nudge: sirf owner ka decision; HQ kuch nahi chhedega.

## Segments (rules)
- A: order bana, unpaid, app device hai -> push (live).
- B: checkout khula, order nahi -> push (live).
- C: consent hai, device nahi -> WhatsApp/email (naya, approval ke baad).
- D: payment failed -> support desk human follow-up, automation nahi.

## Caps (sab channel milakar)
1/day, 3/week, quiet 22:00-08:00 IST, purchase ya opt-out par stop, max 3 touches per order. 10% holdout (owner yes chahiye).

## Message drafts (Hinglish, button English)
Placeholders {name}, {plan} system bharega; file mein koi asli data nahi.

**1. Push, 1 ghanta**
Title: Aap enrol hone hi wale the
Body: Aapka {plan} ready hai. Jahan chhoda tha wahin se shuru karein.
Button: Join Course

**2. WhatsApp / push, 24 ghante**
"Assalamu alaikum {name}, aapne AzanGuru par Quran seekhna shuru karne ka plan dekha tha. Koi sawal ho to hum madad ke liye hain. Seekhein apni raftar se, learn for as long as you need, no expiry."
Buttons: Join Course | Talk to Support

**3. Email / push, 72 ghante (aakhri)**
Subject: Payment mein koi dikkat aayi?
"Assalamu alaikum {name}, agar payment mein dikkat aayi ho to is message ka reply karein, hum dekh lenge. Plan: {plan}."
Button: Join Course

**4. Payment failed (segment D, staff reply, auto nahi)**
"Assalamu alaikum {name}, aapka payment poora nahi ho paya. Aap chahein to hum saath mein dekh lete hain. Jab ready hon, Join Course se dobara try karein."

Rules: koi urgency, scarcity, discount ya "X learners" claim nahi. Offer ka zikr tabhi jab owner approve kare aur live offer value system se aaye.

## Owner decisions (approvals/inbox.md mein)
1. Read-only order export OK?
2. WhatsApp template + consent wording submit karein?
3. Legacy `checkout_recovery` ka decision (HQ nahi chhedega)?
4. Offer mention: haan/nahi?
5. 10% holdout: haan/nahi?
