"""
Google Indexing API — Submit all svatantraavsar.online URLs for indexing.

Usage:
    python scripts/index_urls.py

Requires:
    - google-indexing-key.json in project root
    - google-auth and google-api-python-client installed
"""

import json
import os
import sys
import time
from pathlib import Path

from google.oauth2 import service_account
from googleapiclient.discovery import build

# ── Config ──
KEY_FILE = Path(__file__).resolve().parent.parent / "google-indexing-key.json"
SCOPES = ["https://www.googleapis.com/auth/indexing"]
SITE_URL = "https://svatantraavsar.online"

# ── All URLs to submit ──
URLS = [
    SITE_URL,
    f"{SITE_URL}/exams",
    f"{SITE_URL}/schemes",
    f"{SITE_URL}/business",
    f"{SITE_URL}/education/10th",
    f"{SITE_URL}/education/12th",
    f"{SITE_URL}/education/graduate",
    f"{SITE_URL}/education/postgraduate",
    f"{SITE_URL}/education/bcom",
    f"{SITE_URL}/education/diploma",
    f"{SITE_URL}/education/doctorate",
    f"{SITE_URL}/education/law",
    f"{SITE_URL}/education/scholarships",
    f"{SITE_URL}/education",
    f"{SITE_URL}/states/andhra-pradesh",
    f"{SITE_URL}/states/arunachal-pradesh",
    f"{SITE_URL}/states/assam",
    f"{SITE_URL}/states/bihar",
    f"{SITE_URL}/states/chhattisgarh",
    f"{SITE_URL}/states/goa",
    f"{SITE_URL}/states/gujarat",
    f"{SITE_URL}/states/haryana",
    f"{SITE_URL}/states/himachal-pradesh",
    f"{SITE_URL}/states/jharkhand",
    f"{SITE_URL}/states/karnataka",
    f"{SITE_URL}/states/kerala",
    f"{SITE_URL}/states/madhya-pradesh",
    f"{SITE_URL}/states/maharashtra",
    f"{SITE_URL}/states/manipur",
    f"{SITE_URL}/states/meghalaya",
    f"{SITE_URL}/states/mizoram",
    f"{SITE_URL}/states/nagaland",
    f"{SITE_URL}/states/odisha",
    f"{SITE_URL}/states/punjab",
    f"{SITE_URL}/states/rajasthan",
    f"{SITE_URL}/states/sikkim",
    f"{SITE_URL}/states/tamil-nadu",
    f"{SITE_URL}/states/telangana",
    f"{SITE_URL}/states/tripura",
    f"{SITE_URL}/states/uttar-pradesh",
    f"{SITE_URL}/states/uttarakhand",
    f"{SITE_URL}/states/west-bengal",
    f"{SITE_URL}/states/andaman-and-nicobar-islands",
    f"{SITE_URL}/states/chandigarh",
    f"{SITE_URL}/states/dadra-and-nagar-haveli-and-daman-and-diu",
    f"{SITE_URL}/states/delhi",
    f"{SITE_URL}/states/jammu-and-kashmir",
    f"{SITE_URL}/states/ladakh",
    f"{SITE_URL}/states/lakshadweep",
    f"{SITE_URL}/states/puducherry",
    f"{SITE_URL}/states",
    f"{SITE_URL}/guides/government-exams-after-graduation",
    f"{SITE_URL}/guides/government-schemes-for-small-businesses",
    f"{SITE_URL}/guides/government-schemes-in-punjab",
    f"{SITE_URL}/guides/competitive-exams-after-bcom",
    f"{SITE_URL}/guides/how-to-apply-for-government-schemes",
    f"{SITE_URL}/guides/government-exams-after-12th",
    f"{SITE_URL}/guides/government-schemes-for-farmers",
    f"{SITE_URL}/guides/government-schemes-for-women",
    f"{SITE_URL}/guides/how-to-check-government-scheme-eligibility",
    f"{SITE_URL}/guides/starting-a-business-with-government-support",
    f"{SITE_URL}/guides/competitive-exams-after-engineering",
    f"{SITE_URL}/guides/government-schemes-for-students",
    f"{SITE_URL}/guides/law-entrance-exams-in-india",
    f"{SITE_URL}/guides/medical-entrance-exams-in-india",
    f"{SITE_URL}/guides/engineering-entrance-exams-in-india",
    f"{SITE_URL}/guides/defence-exams-in-india",
    f"{SITE_URL}/guides/government-scholarships-in-india",
    f"{SITE_URL}/guides/banking-exams-in-india",
    f"{SITE_URL}/guides/teaching-exams-in-india",
    f"{SITE_URL}/guides/government-jobs-for-women-in-india",
    f"{SITE_URL}/guides/government-internships-and-fellowships-in-india",
    f"{SITE_URL}/guides",
    f"{SITE_URL}/about",
    f"{SITE_URL}/privacy-policy",
    f"{SITE_URL}/terms-of-service",
    f"{SITE_URL}/ads.txt",
]


def main():
    if not KEY_FILE.exists():
        print(f"ERROR: Key file not found at {KEY_FILE}")
        sys.exit(1)

    print(f"Loading credentials from {KEY_FILE.name}...")
    credentials = service_account.Credentials.from_service_account_file(
        str(KEY_FILE), scopes=SCOPES
    )

    service = build("indexing", "v3", credentials=credentials)

    success = 0
    errors = 0
    quota_errors = 0

    print(f"\nSubmitting {len(URLS)} URLs for indexing...\n")

    for i, url in enumerate(URLS, 1):
        body = {
            "url": url,
            "type": "URL_UPDATED",
        }

        try:
            response = service.urlNotifications().publish(body=body).execute()
            notification = response.get("urlNotificationMetadata", {})
            latest_update = notification.get("latestUpdate", {})
            status = latest_update.get("type", "UNKNOWN")
            print(f"  [{i:2d}/{len(URLS)}] OK  {url}")
            success += 1
        except Exception as e:
            error_str = str(e)
            if "quotaExceeded" in error_str or "Rate limit" in error_str:
                print(f"  [{i:2d}/{len(URLS)}] QUOTA LIMIT — stopping. Re-run later.")
                quota_errors += 1
                break
            else:
                print(f"  [{i:2d}/{len(URLS)}] ERR {url} — {e}")
                errors += 1

        # Small delay to avoid hitting rate limits
        time.sleep(0.2)

    print(f"\n{'='*50}")
    print(f"Results: {success} submitted, {errors} errors, {quota_errors} quota-limited")
    print(f"{'='*50}")

    if quota_errors > 0:
        print("\nGoogle limits ~200 requests/day. Re-run tomorrow to submit remaining URLs.")

    return 0 if errors == 0 else 1


if __name__ == "__main__":
    sys.exit(main())
