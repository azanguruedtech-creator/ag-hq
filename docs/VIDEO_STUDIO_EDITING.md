# How the Video Studio edits (the founder's bar: Ramzan reel v4, 21 Dec 2026)

Reference: `out/video/2026-12-17-ramzan-reel/v4e.mp4` and its plan `docs/video_studio_example_plan.json`. The founder rated plain talking-head edits "20%" and v4 as the level he wants.

## Think like an editor, line by line
1. **Hook (0-3 s):** the question appears at the top in the first second (face scene), then cut to a matching B-roll while the question finishes in BIG stacked text (gold key words). Whoosh + boom at the start.
2. **Change the picture every 1.5-3 s.** Alternate: face → visual → face. Never two face scenes in a row with the same zoom (alternate about 1.0 and 1.13).
3. **Pick the visual from the meaning of the line:**
   - Quran / reading / "roz thoda waqt" → B-roll (`09_finger_tracing_quran_lines`, `10_hands_turning_quran_pages`, `07_hands_dua_over_quran`, `05/06_man_reading_quran`, `04_quran_app_on_phone`).
   - Ramzan, year, waiting, time passing → `night` (moon, lanterns); "every year we think…" → `window` (his face in a gold frame); "and then it comes" → `calendar`.
   - Steps ("pehle… phir…") → `app` with `badge` 1, 2, 3 and `arrow` for "aage badhiye".
   - The product / "apni raftaar se" → `app` with `lesson_playing`.
   - Brand name → face with `logo_top`.
   - Strong warning ("aisa mat hone dijiye") and the call to act ("aaj hi") → face, close zoom, big red / gold word with a stamp.
4. **Every spoken word appears once, as it is said** (`lines` words pop at their spoken time). 1-3 gold words per scene = the meaning; red only for a warning. Write the text exactly as he SAYS it (Roman Hinglish), not as the script says.
5. **Layout:** on a face scene text goes above the head (`top`) or on the chest (`bottom`), never on the face. 2-3 lines per scene, sizes 90-150 (190 for one final word). The engine refuses lines that touch, leave the safe area or cover the face.
6. **End card** (3.3 s): logo, a short line + the big promise, "Join Course", azanguru.com. Never "lifetime"; no prices unless the task gives them.
7. **Sound:** the engine adds whoosh on cuts, pops on gold words, stamp on red/huge words, ticks on the calendar, shimmer on night/logo, very soft humming. No music tracks. Effects stay ≥ 11 dB under the voice (the engine lowers them itself).
8. **Label:** "AI-assisted video" whenever the face or voice is AI-made.

## Before you say "taiyar"
- `stills` sheet looked at with your own eyes (Read the jpg): hook big at second 1, no empty frame, nothing on the face, spelling right.
- `check` says CHECK PASSED.
- Your chat message says in 1-2 lines what changed, e.g. "v5 taiyar: aapki awaaz, hook pehle second se, steps wala scene naya".
