# Teaching Quality data export: raasta (DRAFT)

## Abhi kya hai (cloud office ke paas)
Server har ghante `ag-hq-data/data/metrics.json` likhta hai. Isme sirf totals hain:
- learning_7d: lesson_watch 896 learners / 200.2 hours (7 din), Quran read/listen, Shorts
- retention_7d: continue_lesson 12, lesson_streak 159, inactivity 10 etc. (flow counts)
- brain/data/metrics-2026-12-14.md: week-wise hours. Lesson tracking 30 Nov se shuru.

## Kya nahi hai
Lesson-wise ya minute-wise drop-off (kaun sa lesson, kitne % par learners chhodte hain). Ye cloud office ko nahi milta: ag-hq-data me aisa export abhi bana hi nahi hai, aur cloud run server/database se connect nahi kar sakta (sirf ag-hq aur ag-hq-data padh/likh sakta hai). "Chief connected" wali baat office ke andar sach hai (Chief desks ko kaam deta hai), lekin Chief ke paas bhi AzanGuru ke database ka access nahi hai.

## Kaun nikaal sakta hai
AzanGuru server wala developer/admin, jo `ag-hq-data` likhne wala job chalata hai. Wahi ek naya hourly/daily export job add kare.

## Exact tareeqa (anonymised)
Naya file `data/lesson_dropoff.json`, sirf aggregate rows, koi naam/phone/email/user id nahi:
`{lesson_id, lesson_title, week, started_users, completed_users, avg_watch_pct, drop_at_pct_buckets[0-25,25-50,50-75,75-100]}`
Rule: jis row me 10 se kam learners hon, use hata do (re-identify na ho). Push ho jaye to Teaching Quality next run me ise padhega (`out/teaching/` me report).

## Founder se kya chahiye
1 haan: "Server developer ko ye export job banane ko bolein?" Developer ko bhejne ke liye upar ka spec copy kar sakte hain. Iske bina Teaching Quality sirf upar wale totals par kaam karega, aur koi number invent nahi hoga.
