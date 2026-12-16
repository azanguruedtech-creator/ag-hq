# Top videos ranking - DRAFT (ads data from 2026-12-16T09:05:02+05:30)

Account: 28976220638679550 (AzanGuru portfolio, single live account). Status in file: IN_GRACE_PERIOD. Read-only, koi ad change nahi.

## Result: Top 3 / Top 5 ranking NAHI ban sakti
ads.json mein ad-level rows (ads[]) hain hi nahi. File mein sirf `days[]` (account daily) aur `campaigns[]` (campaign 7d/30d spend, purchases, cost per purchase) hain. Koi ad/video name, hook rate, hold rate, ad-wise CTR nahi. Number invent nahi kiye.

## Missing
- ads[] with ad_id, ad name, campaign, status, creative type (video/image)
- Har ad ke liye 7d aur 30d: spend, purchases, cost per purchase, impressions, clicks, CTR
- Video metrics: 3-sec plays (hook rate = 3s plays / impressions), ThruPlays ya 15s plays (hold rate = ThruPlays / 3s plays), avg watch time
- Ad-level purchase_value (ROAS ke liye)

## Server collector ko add karna hai
Meta Insights API, level=ad, account 28976220638679550 only, date presets last_7d aur last_30d. Fields: ad_id, ad_name, campaign_name, effective_status, spend, impressions, inline_link_clicks, ctr, actions (purchase), action_values, video_3_sec_watched_actions (ya actions video_view), video_thruplay_watched_actions, video_avg_time_watched_actions. Output ads.json mein `ads[]` ke naam se, aur `generated_at` same rakhna. Hook/hold ka formula collector ya ham dono mein same ho. Ad creative thumbnail URL optional.

## Jo abhi data se pata hai (campaign level, ads data from 2026-12-16T09:05:02+05:30)
| Campaign | Status | Spend 7d | Purch 7d | CPP 7d | Spend 30d | Purch 30d | CPP 30d |
|---|---|---|---|---|---|---|---|
| Sales campaign_29Oct | ACTIVE | 25,674 | 39 | 658 | 90,500 | 138 | 656 |
| App install Android Nov (Copy) | ACTIVE | 3,090 | 0 | - | 13,857 | 2 | 6,928 |
| FREE7 StartTrial Web+App 04 Dec | PAUSED | 3,779 | 1 | 3,779 | 7,754 | 2 | 3,877 |

Amounts INR, GST exclude. Purchases Meta-attributed.

Sujhav (owner decision, kuch change nahi kiya): App install campaign 7d mein Rs 3,090 spend, 0 purchase, abhi ACTIVE hai. Pause review ke layak, par ye campaign install-goal ka ho sakta hai, isliye purchase se akela judge na karein. Account IN_GRACE_PERIOD hai, billing check zaroori.
