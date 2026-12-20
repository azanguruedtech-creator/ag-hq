# Lesson / drop-off data ka source (DRAFT)

## Seedhi baat
Founder sahab, "team ko bhej diya" ka matlab: yeh sawal Data Analyst desk ko gaya, aapko (Owner) nahi. Is cloud office ke paas lesson-level data ka direct access NAHI hai. Sirf totals milte hain.

## Jo humare paas hai (ag-hq-data/data/metrics.json, brain/data)
- Hafte ka learning activity: lesson_watch 896 learners / 200.2 h (7 din), Quran read 454, Shorts 547, Quran listen 331.
- Retention flows ke counts (lesson_streak, continue_lesson, etc.).
- Lesson tracking 30 Nov 2026 wale hafte se shuru hui (brain/data/metrics-2026-12-14.md); usse purana data nahi milega.

## Jo nahi hai
Lesson id-wise views, drop-off point, first-lesson-to-order time. Yeh sirf azanguru.com ke app/database mein hai; HQ ko woh access nahi.

## Source aur kaun export de sakta hai
- Source: azanguru.com ka learning-activity tracking table (wohi jisse hourly metrics.json bante hain, server pe).
- Export: aapka developer / server admin (jiska server metrics.json likhta hai).

## Exact steps (developer ke liye)
1. Read-only DB user se aggregate query chalayein: lesson_id, lesson title, date (ya week), unique learners (count), total watch minutes, completion count, aur "agle lesson tak pahunche" count.
2. Learner id, naam, phone, email NA nikalein. Jis group mein 10 se kam learners hon, use "<10" karke chhupa dein.
3. Alag table: first-lesson date se pehle order tak ke din ka bucket (0-1, 2-7, 8-30, 30+) aur count.
4. CSV mein save karein: lesson_export_<date>.csv. Date 30 Nov 2026 se.
5. Is CSV ko ag-hq/brain/data/ mein daalein (ya server ko ek hourly aggregate file banane dein). Phir Teaching Quality desk drop-off report bana dega.

## Owner se kya chahiye
Sirf ek haan: developer ko yeh export banane ko bol dein. Mere paas koi aur access ya source nahi, isliye main aage nahi badh sakta.
