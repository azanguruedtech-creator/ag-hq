# Guardian verdict: Blog 3 rewrite v2 + SEO tools note (20 Dec 2026)
Task: 20261220-233138-blog-ko-azanguru-ke-hisaab-se-dobara-lik

**Verdict: PASS as a DRAFT only. It must not be published until the founder slots are filled and Guardian re-checks the filled version.**

## Checked and OK
- Rule 5: no invented numbers, testimonials, scarcity or urgency. "pos ~6, 0 clicks" and "14 Nov-11 Dec" match out/seo/opportunities-2026-12-14.md (pos 5.8 and 6.1, 0 clicks). "3 credits, ~17 needed" also matches that file.
- Rule 4: no Quran or hadith text and no ruling. The tajweed line is held for a teacher or scholar check.
- Rule 6 and the CLOUD_RUNS hard rules: no secrets or learner data. The WordPress access request says no password in chat or files.
- Rules 1 and 2: draft only. Nothing is paid, published or sent. The founder pays for the OpenSEO credits himself.
- Brand: CTA is "Join Course", Hinglish tone, "No expiry" wording allowed. Every AzanGuru-specific claim is an open `[FOUNDER]` slot, none invented.

## Fix before the filled version comes back (small, not blocking the draft)
1. The blog file writes the word "lifetime" inside its CTA note. The CLOUD_RUNS rule says never write the word, so remove it from the file. Say only "Learn for as long as you need. No expiry."
2. The tools note says "Search Console 12 Nov-11 Dec". The source file says 14 Nov-11 Dec, so correct the date.
3. The meta description promises "pehle hafte mein kya hota hai" and the heading says "pehle 7 din". Keep these only if the founder confirms a real 7-day flow. Otherwise change the wording.
4. The FAQ line "AzanGuru starts from first letter" comes from brand.md and is fine. Pricing, family plan and /free-classes/ stay unconfirmed, so do not write them in until the founder confirms.

(tools/brand_check.py only handles images and video, so it errors on .md files. The checks above were done by hand.)
