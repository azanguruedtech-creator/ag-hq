# Guardian verdict: 12 conversion scripts pack (DRAFT review, 27 Dec 2026)
File: out/content/2026-12-27-conversion-scripts-pack.md | Task: 20261227-050539-10-15-conversion-scripts-ka-safety-revie
Checked vs: brain/rules.md, brain/brand.md, brain/data/founder-answers.md, ../ag-hq-data/data/lessons.json, out/trends/2026-12-27-jawanguru-azanguru-source-check.md.
Note: tools/brand_check.py sirf image/video leta hai, .md par error deta hai. Isliye manual check kiya.

## Overall: FAIL (chhote exact edits ke baad PASS). Koi script hard-block nahi, par 7 mein edit zaroori.

## Pack-wide checks (sab PASS)
- CTA: 12/12 scripts mein exact "**Join Course**". PASS.
- "lifetime": kahin nahi; closing line exact "Learn for as long as you need. No expiry." PASS.
- Price/offer/discount/urgency/scarcity, guarantee, "X din mein" result/time promise: nahi mila. PASS.
- Learner naam/phone/email, testimonial, learner count (ad copy mein): nahi. Internal numbers (3,207 / 1,479 / 1,613 / 970) sirf test plan mein, ad mein nahi. PASS.
- Numbers: lessons.json se match: 180 lessons in order, lesson 3 = S 01 Ba Ta Sa, lesson 4 = S 02 Jeem Ha Kha, Makharij lessons 12-20 (12 = "S 10: Introduction to Makharij", 13-20 = "Exits of letters"), lesson 1-5 quiet = 368+199+165+79+159 = 970 = ~60% of 1,613. Sahi. PASS.
- JawanGuru/competitor: kisi script mein naam ya claim nahi; source-check report se match (verify nahi hua). PASS.
- Kids marketing: nahi; Qaida Course - Adults hi. PASS. Ayat/hadith/Quran audio: nahi. PASS.
- Unverified features (resume, streak, live class, certificate, tutor, free/trial): scripts mein nahi. PASS.
- AI recitation: nahi. Cloned voice/face: header "sirf unki marzi se" hai, par checklist mein explicit consent line nahi (edit P3 neeche).

## Per-script verdict
| # | Verdict | Reason / exact edit |
|---|---|---|
| S01 | FAIL (edit) | Closing "Bas pehla lesson kholiye." Lesson 1 (Introduction) lessons.json mein free=false (paywall), to "pehla lesson kholiye" khula-khula lesson 1 ka wada jaisa lagta hai. Replace: "Bas ek lesson kholiye." (sahi: lesson 3 free hai). Baaki (jhijhak normal, sharm nahi) guilt-free, PASS. |
| S02 | PASS | "dobara dekhiye" = video re-watch, watch tracking (times > watched) se supported. "Shuruaat ki koi umar tay nahi" bhavna hai, result nahi. |
| S03 | PASS | Video lessons + apne waqt par verified. Optional: "class ke time ka intezaar nahi" ke bajay "lessons video par hain, jab waqt mile dekhiye" (live class ka koi negative claim na rahe). |
| S04 | FAIL (edit) | Hook/script "Pehle lesson mein kya seekhte hain? Ba, Ta, Sa" galat hai: lessons.json mein lesson 1-2 Introduction hain, Ba Ta Sa lesson 3 hai. Replace hook + line 1 with "Pehle Alphabet lesson mein kya seekhte hain? Ba, Ta, Sa." On-screen "Pehla Alphabet lesson" theek. Remove "Bade, mushkil lafzon se nahi, seedhe harf se." (implied dusron ko mushkil kehna + unsourced); replace "Seedhe harf se shuruaat." Last line "Dekhiye aapka pehla lesson kaisa lagta hai" -> "Dekhiye ye lesson kaisa lagta hai." |
| S05 | FAIL (edit) | (a) Hook "Ye sawal ab khatam." overclaim; replace "Kahan se shuru karun? Ek tay raasta hai." (b) "Ba, Ta, Sa se shuru" aur on-screen "Ba, Ta, Sa se shuru": sequence Introduction (lesson 1-2) se shuru hota hai. Replace "Introduction se shuru, phir Alphabet: Ba, Ta, Sa" / on-screen "Introduction se shuru". (c) Visual "lesson list scroll" sirf agar real app mein ho (already note mein hai), theek. |
| S06 | FAIL (edit, minor) | "Isliye bahut log seekhna taal dete hain" unsourced generalisation + halka shaming. Replace "Kisi ke saamne galti karne ka darr? Ghar par aap apni raftaar se seekh sakte hain." Phir "Koi dekhne wala nahi, koi intezaar karne wala nahi" rakh sakte hain. |
| S07 | FAIL (edit, minor) | "Kuch pehle se aana zaroori nahi" = unverified prerequisite claim (hum course ka entry requirement verify nahi kar paye). Replace "Aap shuru se seekhte hain" (script + on-screen "Bilkul shuru se"). "Qaida isi ke liye hota hai" theek (general term), "Introduction ke lessons, phir Ba, Ta, Sa" sahi. |
| S08 | PASS (soft) | Sequence/180 verified. "Idhar se thoda, udhar se thoda... uljha deta hai" doosre tareeqe ko bura nahi kehta, par tone ke liye optional: "kabhi kabhi ek hi jagah, ek order, aasaan lagta hai." |
| S09 | PASS | No-expiry brand line seedha; koi din/urgency nahi. |
| S10 | FAIL (scholar review) | "Har harf ka apna makhraj hota hai, yani nikalne ki jagah" aur hook "Har harf apni sahi jagah se" tajweed/religious claim bina cited source: rule 4 -> scholar review. Option A: scholar/ustaad se OK le kar source note mein cite karein. Option B (abhi safe): hata kar "AzanGuru ke Qaida Course mein Alphabet ke baad Makharij ke lessons hain (Introduction to Makharij aur Exits of letters), video ke saath, ek ke baad ek." (sirf course content, lessons.json se). Hook B: "Alphabet ke baad Makharij ke lessons bhi hain." "sahi tareeqe se padhna" audience line bhi hatayein (quality claim). |
| S11 | FAIL (edit) | Hook "Ghar mein Quran ka mahaul aap se shuru hota hai" + "ghar ki achhi fiza" parent par zimmedari/guilt dalta hai (brief: guilt nahi) aur families-kids ke qareeb jata hai. Replace hook: "Quran seekhna chahte hain? Ghar baithe shuru kijiye." Script: "Aap khud Quran seekhna chahte hain, to AzanGuru ka Qaida Course adults ke liye hai. Ghar baithe, video lessons, apne waqt par. Pehla qadam aapka hai." On-screen "Aap se shuruaat" theek. "Ghar ka mahaul aksar bade se shuru hota hai" aur "fiza" wali line hatayein. Visual: bachche kahin nahi (already). |
| S12 | PASS (conditions) | Retarget audience sirf owner yes ke baad, platform-built audience (koi personal data file/list nahi). "kitna seedha hai" ok. Free/trial na likhna sahi (lessons.json mein lesson 2-4 free flag hai, par owner confirm ke bina wording nahi). |

## Pack-level edits (P)
- P1 Test plan: "~30% test slots" aur 2-round order invented planning parameters hain; owner ko "suggestion, data nahi" label karein. "Lesson 1-2 par sharm/jhijhak sabse zyada match" = hypothesis, prove nahi; line mein "hypothesis" likhein.
- P2 Length: header "~55-80 shabd = 20-35s", par asli counts: S01 63, S02 54, S03 49, S04 54, S05 47, S06 48, S07 51, S08 53, S09 47, S10 46, S11 48, S12 43. 10 scripts 55 se kam; 20s se kam ho sakte hain. Header "~43-63 shabd (~18-30s), recording ke baad time check" karein ya script lamba karein (naya claim jodein nahi).
- P3 Consent: Checklist mein add: "Founder/Imran sahab ki voice ya face ka clone sirf unki likhit/recorded haan ke baad, free path (pilot/FREE_STACK.md); warna cedar." AI hone par "AI-assisted video" label rahe.
- P4 AI voice naam: AI voice input mein brand naam "अज़ान गुरु" likhein (brand.md), script text mein "AzanGuru" par voice file ke liye Devanagari.
- P5 Visuals: sirf real app screen recording; lesson titles real hon. Lesson 1 ka screen "free" jaisa na dikhaye.
- P6 Publish/ad-live: sab DRAFT; approvals/inbox.md mein owner yes ke bina nahi.

## Summary
Overall: FAIL (fixable), nothing hard-blocked.
Edits needed: S01, S04, S05, S06, S07, S10 (scholar review ya Option B), S11; plus P1-P4 pack notes.
PASS as is: S02, S03, S08, S09, S12 (optional soft edits).

## Re-check (26 Dec 2026)
File: out/content/2026-12-27-conversion-scripts-pack.md (pack ko edit nahi kiya; sirf check)

Required edits applied:
- S01: "Bas ek lesson kholiye." (pehla lesson hata) - PASS
- S04: hook "Pehle Alphabet lesson mein..."; "Bade, mushkil lafzon..." hata; last line "Dekhiye ye lesson kaisa lagta hai." - PASS
- S05: "Ye sawal ab khatam" hata; hook "Kahan se shuru karun? Ek tay raasta hai."; "Introduction se shuru, phir Alphabet: Ba, Ta, Sa"; on-screen "Introduction se shuru" - PASS
- S06: "Isliye bahut log seekhna taal dete hain" hata; "Ghar par aap apni raftaar se seekh sakte hain" - PASS
- S07: "Kuch pehle se aana zaroori nahi" hata; "Aap shuru se seekhte hain" / "Bilkul shuru se" - PASS
- S10: "Har harf ka makhraj" aur "sahi tareeqe se padhna" hata; hook "Alphabet ke baad Makharij ke lessons bhi hain." (Option B) - PASS
- S11: "Ghar mein Quran ka mahaul aap se shuru hota hai" hata; hook "Quran seekhna chahte hain? Ghar baithe shuru kijiye."; "fiza" line hati - PASS
- P1 (test plan suggestion/hypothesis label), P3 (consent line), P4 (Devanagari AI voice), P5 (real screens, lesson 1 not free), P6 (DRAFT) - PASS
- P2 (length): section 4 header "~43-63 shabd (~18-30s)" PASS, par title line 1 abhi bhi "20-35s" hai - FIX (chhota)

New violation check: CTA 12/12 exact "**Join Course**" - PASS. "lifetime", price/offer/discount/urgency, guarantee, "X din mein", free/trial, learner count/testimonial/naam, kids marketing, guilt line: scripts mein nahi mile (sirf negation notes mein) - PASS.

Leftover small fixes (blocking nahi):
1. Title line 1: "20-35s" -> "18-30s".
2. Note S10 (line 152): "~30 shabd" galat; asli count ~46 shabd.
3. Visual S10: lesson 12 title "S 10: Introduction to Makharij" (lessons.json mein prefix "S 10:" hai).
4. S07: "bilkul pehle harf se chalta hai" aur S04 "Alphabet ke lessons yahin se shuru" Introduction (lesson 1-2) ke baad wale order se thoda ulte hain; "Introduction se shuru, phir Alphabet" likhein.
5. S01/S02: "bahut logon ke saath" / "bahut adults ke dil mein" unsourced generalisation (S06 jaisa) - soft, hatana behtar.
6. S03 "class ke time ka intezaar" aur S08 "udhar se thoda" - optional soft edits, pending.

Re-check result: PASS (conditional). Required edits sab lagu hain, koi hard violation nahi. Leftover 1-5 chhote text fixes hain, maker (content-strategist) se; repo ke baad ek quick re-check chahiye.
