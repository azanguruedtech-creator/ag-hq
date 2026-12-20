# Search Console "Page with redirect" alert: check (21 Dec 2026)

Status: DRAFT / findings only. Site par koi change nahi, kuch publish nahi.

## Kya check ho paya, kya nahi
| Source | Result |
|---|---|
| Screenshot (/var/www/ag_hq/htdocs/data/up/20261221-0507-88c30b6fe510ecf2.png) | Server par hai, is cloud session mein available nahi. Dekha nahi. |
| azanguru.com/sitemap.xml (fetch) | Fail: host resolve nahi hua (azanguru.com is session ke allowed network domains mein nahi). Sitemap padh nahi paya. |
| OpenSEO Search Console tool | Is run mein mere paas tool connected nahi hai. 14 Dec ko bhi analytics "not connected" aur credits kam the. Koi URL-inspection data nahi mila. |

Isliye: **kaunse sitemap URLs redirect ho rahe hain, yeh abhi pata nahi.** Koi URL ya number maine nahi banaya.

## Alert ka matlab (Google ka general meaning)
"Page with redirect" = sitemap mein diya URL aage kisi doosre URL par redirect hota hai, isliye Google us URL ko index nahi karta (destination ko karta hai). Yeh error nahi, ek notice hai, lekin sitemap mein sirf final (200) URLs hone chahiye.

Aam wajah (yahan confirm nahi, sirf check-list):
1. http vs https, ya www vs non-www mismatch.
2. Trailing slash: sitemap mein `/pricing` hai, site `/pricing/` par bhejti hai (ya ulta).
3. Purane/renamed pages (WordPress slug change, category/tag/author URLs).
4. SEO plugin sitemap mein purane URL reh gaye.

## Sitemap update chahiye?
Confirm nahi ho sakta bina data ke. Rule: agar sitemap mein redirecting URLs hain to haan, unhe final URL se badalna chahiye (WordPress SEO plugin zyadatar khud karta hai; manual edit nahi). Draft links jo hamare blogs mein use hue (/choose-your-course/, /pricing/, /read-quran/, /listen-quran/, /free-classes/, /download-app/) 14 Dec ke live sitemap se liye the; unka aaj ka status unverified hai.

## Recommended next step (founder / local session)
1. Search Console > Indexing > Pages > "Page with redirect" kholein > "Examples" ki list (5-10 URLs) copy karke bhejein, ya screenshot ko local session mein kholein.
2. Un URLs par `curl -sIL <url>` chalayein (ya local session se mujhe task dein): kaun sa URL kahan redirect hota hai.
3. Agar sirf slash/www ka farq hai: sitemap plugin mein canonical URL hi rahe. Agar purane pages hain: sitemap se hatao. Yeh change founder/developer ka hai; hum nahi karte.
4. Search Console mein sitemap dobara "Validate fix" / resubmit karein, 1-2 hafte dekhein.
5. Session mein azanguru.com ko allowed network domains mein jodein, to main sitemap khud curl se check kar sakun.

## Blocked
- Screenshot (server only), sitemap fetch (domain not allowed), OpenSEO (not connected). Teeno mein se koi ek mil jaye to 10 minute mein exact list ban jayegi.
