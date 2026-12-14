# Checkout recovery - research and proposal (2026-12-14)
**PROPOSAL - owner decides.** Nothing sent, changed or switched. Read-only research of the azanguru repo (production_deploy/, docs/); no server access, so live ON/OFF state is from docs dated Nov 2026 and must be re-verified.

## Problem
384 orders "pending" in 30 days (vs 249 completed). Pending = unfinished checkout, the biggest recovery pool (metrics-2026-12-14.md).

## What already runs (per repo/docs)
| Piece | File | What it does |
|---|---|---|
| Retention Flows `unpaid_order` | production_deploy/AzanGuru/retention-flows.php | Order created, unpaid: push at 1h/24h/72h, Hinglish copy, editable in admin. |
| Retention Flows `checkout_abandon` | same file (signals table `ag_retention_checkout_signals`) | Checkout opened, no order: push at 1h/24h, max age 3 days. |
| Caps in retention | same + `ag_send_user_notification` | 1/day, 3/week, quiet 22:00-08:00 IST, 6h marketing gap. |
| Legacy `checkout_recovery` | notification-system (theme) | App orders, 2h/24h, outside the retention caps (double nudging risk). |
| AG Growth abandoned push | production_deploy/mu-plugins/ag-growth.php (`ag_abandoned_push_mode` off/dry_run/live, table `ag_abandoned_push_log`) | Hourly job; default OFF/dry run. Skips learners already nudged by Retention Flows. |
| Offer reminders | production_deploy/mu-plugins/ag-offer-reminders.php | Pushes for a running 48h exit offer (6h/24h/last 3h); mode off/test/live. |
| Coupon hold release | production_deploy/mu-plugins/ag-coupon-hold-release.php | Releases a learner's abandoned coupon hold. |
| WhatsApp | production_deploy/mu-plugins/ag-free-pass-whatsapp.php | Only Free Pass templates; `azanguru_login_code` for OTP. No checkout-recovery WhatsApp template found. |
| Docs | docs/FINAL_AUDIT_NOTIFICATIONS_AND_DISCOUNTS.md, docs/notification-system-v1.md, docs/RATINGS_AND_CONVERSION_PLAN.md | Audit, gaps, open owner decisions. |

## Gaps
1. Push only reaches signed-in app users with an FCM device. Web checkouts / guests / no-device users get nothing; no WhatsApp or email recovery.
2. No measurement: sends are counted, but not "paid within 7 days of send" (audit gap 7).
3. Legacy + new flow can double-nudge the same order; legacy ignores caps.
4. Pending orders are not triaged: many may be duplicates, test orders, or learners who paid later via another order. Needs a count first.
5. Payment-failure help is only copy ("reply to Support"); no human follow-up.
6. Abandoned push (ag-growth) not live; unclear whether it is needed given Retention Flows.
7. Backlog flood on enabling a flow (29 pushes in 8 s in Nov).

## Proposal
**Step 0 (read-only, owner/dev):** split the 384 into: duplicates, later-paid (same user), real unpaid. Check live whether `unpaid_order`/`checkout_abandon` are ON and their send counts.

**Segments**
- A. App user, order created, unpaid (push exists).
- B. Checkout opened, no order (push exists, 1h/24h).
- C. Has phone/WhatsApp consent but no app device (gap).
- D. Payment failed (15 in 30 days): human help, not a sales push.

**Channel and timing**
- Push (existing): 1 h, 24 h, 72 h. Keep; just measure.
- WhatsApp approved template (new, needs Meta approval, opted-in users only): 24 h for segment C and for A/B who did not open the push. One message, no repeat.
- Email: 72 h, once, only where no push/WhatsApp reached.
- Segment D: staff follow-up from the support desk, not automation.

**Caps (all channels counted together):** 1 message/day, 3/week, quiet 22:00-08:00 IST, stop at purchase or opt-out, max 3 touches per order. Pause legacy `checkout_recovery` so one flow owns each order (owner approval; live automation, not touched by HQ).

**Drafts (Hinglish, English buttons; no urgency, no discount)**
- 1 h push: "Aap enrol hone hi wale the" / "Aapka {plan} checkout ready hai. Continue karein." [Continue Checkout]
- 24 h push or WhatsApp: "Assalamu alaikum {name}, aapne AzanGuru par Quran seekhna shuru karne ka plan dekha tha. Koi sawal ho to hum madad ke liye hain." [View Plan] [Talk to Support]
- 72 h email/push: "Payment mein koi dikkat aayi? Reply karein, hum dekh lenge. Plan: {plan}." [Continue Checkout]
- Optional, only if owner approves: mention the existing Card/UPI offer as a fact, using the live offer value, not invented.

**Measure:** per-order table (order id, segment, touches, first/last touch time, channel). Recovered = same user's order completed within 7 days after a touch, excluding orders paid before the first touch. Compare against a 10% holdout that gets no message. Report weekly: sent, opened, recovered orders, recovered INR, opt-outs. Needs read-only reporting; no checkout/payment code change.

## Owner decisions needed
1. OK to check live state of existing flows (read-only)?
2. WhatsApp template submission and consent wording?
3. Pause legacy `checkout_recovery`?
4. Any offer mention allowed?
5. Holdout of 10% OK?

Rules respected: no payment/checkout code changes, no sends, no invented numbers (all counts from metrics file).

## Verified live state (Opus, production read-only, 14 Dec 2026)
- Retention Flows push is LIVE: unpaid_order (1/24/72 h) and checkout_abandon (1/24 h) enabled; caps 1/day, 3/week, quiet 22-08.
- Last 7 days sent: checkout_abandon 433 (+64 duplicates blocked), unpaid_order 128 (+5 duplicates blocked).
- ag-growth abandoned push is in dry_run (would_send 3 at last tick): not sending.
- Real gap: no WhatsApp/email follow-up, and no "paid after reminder" count. Push reaches app users with a device only.
