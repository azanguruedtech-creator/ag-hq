# Connections: one at a time, with the owner

Rule: a key or token is never typed into chat and never saved in git. It goes into the HQ **Connections** form, which writes it to the server as root-only and never shows it again. Until that form is live, keep it in the browser tab and Claude will tell you where it goes.
Publishing rule: only **Social Publisher** posts. It posts only items the owner tapped **Approve** on. Every other desk hands work to the others freely.

| # | Connection | Unlocks | Owner time | Cost |
|---|---|---|---|---|
| 1 | HQ phone inbox (server) | answer "Needs you", upload voice/video, give work from the phone | 1 tap (approve) | ₹0 |
| 2 | GitHub: 2 private repos + Claude GitHub App | AI office runs on schedule by itself | 5 min | ₹0 |
| 3 | Meta system-user token (read) | ad spend, cost per purchase, IG/FB post results every hour, automatic | 10 min | ₹0 |
| 4 | LinkedIn developer app | LinkedIn posts after your Approve | 10 min + every 60 days 1 tap | ₹0 |
| 5 | YouTube (Google Cloud OAuth) | Shorts upload after Approve, Shorts results | 10 min | ₹0 |
| 6 | Search Console service account (read) | SEO desk works on real search data | 5 min | ₹0 |
| 7 | Meta publish permission (same token, extra scopes) | IG/FB posts after Approve | 2 min | ₹0 |
| 8 | Voice + face vendor (after pilot), Imran sahab consent | face-avatar and voice-over videos | 20 min | about ₹5,600/month (see research) |

## 3. Meta read token
1. business.facebook.com → **Business settings** → portfolio **AzanGuru** (ID 24824155550561732).
2. **Users → System users → Add**: name `ag-hq-reader`, role **Employee**.
3. **Assign assets**:
   - Ad account 28976220638679550: **View performance** only.
   - The AzanGuru Facebook Page: **View** only.
   - The Instagram account: **View** only.
4. **Generate new token**:
   - App: your developer app.
   - Expiry: **Never**.
   - Permissions: `ads_read`, `read_insights`, `pages_read_engagement`, `instagram_basic`, `instagram_manage_insights`.
5. Copy the token straight into the HQ Connections form → "Meta read".
6. Claude then turns on the hourly ads collector. Spend and cost per purchase update on their own.

## 4. LinkedIn
1. linkedin.com/developers → **Create app**.
   - Name: AzanGuru HQ.
   - LinkedIn Page: the AzanGuru company page. You must be its admin; if there is no page, create one first.
   - Logo: brand-kit logo.
2. **Products** tab → add **Sign In with LinkedIn using OpenID Connect** and **Share on LinkedIn**. Both are usually approved instantly.
3. **Auth** tab → Authorized redirect URL: `https://hq.azanguru.com/api/oauth/linkedin`.
4. Copy the **Client ID** and **Client Secret** into the HQ Connections form → "LinkedIn app".
5. On HQ tap **Connect LinkedIn** → log in → Allow. The token lasts 60 days; HQ reminds you 5 days before.
6. Posts go to your **personal profile**. Company-page posting needs LinkedIn's Community Management approval (a later, separate application).

## 5. YouTube
1. console.cloud.google.com → new project `azanguru-hq` → enable **YouTube Data API v3**.
2. **OAuth consent screen**:
   - Type External, app name AzanGuru HQ.
   - Test user: your Google account.
   - Then publish the app so the token does not expire after 7 days.
3. **Credentials → OAuth client ID → Web application**:
   - Redirect URL: `https://hq.azanguru.com/api/oauth/google`.
   - Copy the ID and secret into the HQ Connections form.
4. Tap **Connect YouTube** on HQ → choose the AzanGuru channel → Allow.

## 6. Search Console
1. In the same Google Cloud project: **IAM → Service accounts → Create** `hq-search-reader` → Keys → JSON. Upload the file in the HQ Connections form; do not email it.
2. search.google.com/search-console → property azanguru.com → **Settings → Users → Add** the service-account email with permission **Restricted**.

## 8. Voice and face
- Before you buy:
  - Read `docs/research/avatar-voice-vendors.md`.
  - Shoot the pilot clip per its checklist.
  - Get Imran sahab to sign `docs/consent/voice-face-consent.md`.
- Vendor API keys go into the Connections form with a **monthly spending cap set at the vendor**.
- HQ never buys anything; you pay the vendor directly.
