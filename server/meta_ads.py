#!/usr/bin/env python3
"""AG HQ: read-only Meta ads collector -> data/ads.json (same shape as the dashboard expects).

Runs hourly on the server (server/ag-hq.cron). Only reads.
Token is read from a root-only file and sent in a header, never in the URL or logs.
The token also has posting scopes for later; this script makes only GET requests. If anything fails, the old ads.json is left untouched.
NOTE: purchase/trial action types must be compared with Ads Manager on the first real run.
"""
import json, os, sys, urllib.parse, urllib.request
from datetime import datetime, timedelta, timezone

ACCOUNT = "28976220638679550"
API = "https://graph.facebook.com/v23.0"
TOKEN_FILE = os.environ.get("AGHQ_META_TOKEN", "/etc/ag-hq/meta.token")
OUT = os.environ.get("AGHQ_ADS_OUT", "/var/www/ag_hq/htdocs/data/ads.json")
SINCE = "2026-10-15"  # spend on this account starts here
IST = timezone(timedelta(hours=5, minutes=30))


def get(token, path, **params):
    url = f"{API}/{path}?{urllib.parse.urlencode(params)}"
    rows = []
    while url:
        req = urllib.request.Request(url, headers={"Authorization": f"Bearer {token}"})
        with urllib.request.urlopen(req, timeout=60) as r:
            d = json.load(r)
        if "data" not in d:
            return d
        rows += d["data"]
        url = d.get("paging", {}).get("next")
    return rows


def pick(row, key, names):
    """First matching action type only, so the same event is not counted twice."""
    found = {a["action_type"]: float(a["value"]) for a in row.get(key, [])}
    return next((found[n] for n in names if n in found), 0)


def purchases(row):
    return int(pick(row, "actions", ["omni_purchase", "purchase"]))


def insights(token, **params):
    return get(token, f"act_{ACCOUNT}/insights", limit=500, **params)


def main():
    with open(TOKEN_FILE) as f:
        token = f.read().strip()
    now = datetime.now(IST)
    today = now.date().isoformat()

    days = [{
        "day": r["date_start"], "spend": round(float(r.get("spend", 0))),
        "purchases": purchases(r),
        "purchase_value": round(pick(r, "action_values", ["omni_purchase", "purchase"])),
        "clicks": int(r.get("clicks", 0)), "impressions": int(r.get("impressions", 0)),
        "trials": int(pick(r, "actions", ["start_trial_total", "omni_start_trial", "start_trial_website"])) or None,
    } for r in insights(token, fields="spend,clicks,impressions,actions,action_values",
                        time_increment=1, time_range=json.dumps({"since": SINCE, "until": today}))]
    if not days:
        sys.exit("no rows from Meta; ads.json not changed")

    status = {c["id"]: c.get("effective_status", "") for c in
              get(token, f"act_{ACCOUNT}/campaigns", fields="effective_status", limit=200)}
    camps = {}
    for label, n in (("7d", 7), ("30d", 30)):
        rng = json.dumps({"since": (now.date() - timedelta(days=n - 1)).isoformat(), "until": today})
        for r in insights(token, level="campaign", time_range=rng,
                          fields="campaign_id,campaign_name,spend,actions"):
            c = camps.setdefault(r["campaign_id"], {"name": r["campaign_name"],
                                                    "status": status.get(r["campaign_id"], "")})
            spend, p = round(float(r.get("spend", 0))), purchases(r)
            c.update({f"spend_{label}": spend, f"purchases_{label}": p,
                      f"cpp_{label}": round(spend / p) if p else None})

    # Per-ad (video) numbers for the "Top videos" view. Read-only; a failure here must never block the rest.
    ads = {}
    try:
        for label, n in (("7d", 7), ("30d", 30)):
            rng = json.dumps({"since": (now.date() - timedelta(days=n - 1)).isoformat(), "until": today})
            for r in insights(token, level="ad", time_range=rng,
                              fields="ad_id,ad_name,campaign_name,spend,impressions,clicks,actions,video_thruplay_watched_actions"):
                a = ads.setdefault(r["ad_id"], {"name": r.get("ad_name", ""), "campaign": r.get("campaign_name", "")})
                spend, p = round(float(r.get("spend", 0))), purchases(r)
                imp, clk = int(r.get("impressions", 0)), int(r.get("clicks", 0))
                v3 = int(pick(r, "actions", ["video_view"]))
                thru = int(sum(float(x.get("value", 0)) for x in r.get("video_thruplay_watched_actions", [])))
                a.update({f"spend_{label}": spend, f"purchases_{label}": p,
                          f"cpp_{label}": round(spend / p) if p else None,
                          f"impressions_{label}": imp, f"clicks_{label}": clk,
                          f"ctr_{label}": round(100 * clk / imp, 2) if imp else None,
                          f"views3s_{label}": v3,
                          f"hook_{label}": round(100 * v3 / imp, 1) if imp and v3 else None,
                          f"hold_{label}": round(100 * thru / v3, 1) if v3 and thru else None})
    except Exception as error:  # keep the old/other data; no secrets in the message
        print("per-ad data skipped:", type(error).__name__)
        ads = {}

    acct = get(token, f"act_{ACCOUNT}", fields="account_status,currency")
    out = {
        "generated_at": now.isoformat(timespec="seconds"), "source": "meta", "mode": "automatic",
        "account_id": ACCOUNT,
        "account_status": {1: "ACTIVE", 2: "DISABLED", 3: "UNSETTLED", 9: "IN_GRACE_PERIOD"}.get(
            acct.get("account_status"), str(acct.get("account_status"))),
        "currency": acct.get("currency", "INR"),
        "note": "Amount spent excludes GST. Purchases = Meta-attributed (website+app). Today may be partial.",
        "days": days,
        "campaigns": sorted(camps.values(), key=lambda c: -c.get("spend_30d", 0)),
        "ads": sorted(ads.values(), key=lambda c: -c.get("spend_30d", 0)),
    }
    tmp = OUT + ".tmp"
    with open(tmp, "w") as f:
        json.dump(out, f, separators=(",", ":"))
    os.chmod(tmp, 0o640)
    try:
        import grp
        os.chown(tmp, -1, grp.getgrnam("www-data").gr_gid)
    except (KeyError, PermissionError):
        pass
    os.replace(tmp, OUT)
    print(f"ads.json: {len(days)} days, {len(camps)} campaigns")


if __name__ == "__main__":
    main()
