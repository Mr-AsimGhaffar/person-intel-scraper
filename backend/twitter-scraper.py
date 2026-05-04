"""
Twitter/X IoT Lead Scraper
AliSquare - IoT Leads Collection Tool
======================================
Searches Twitter/X for IoT professionals using the free Twitter API v2
and exports results to a CSV file for cold email outreach.

SETUP INSTRUCTIONS:
1. Go to https://developer.twitter.com and create a free account
2. Create a new Project + App
3. From the App dashboard, copy your "Bearer Token"
4. Paste it below where it says BEARER_TOKEN = "..."
5. Run: pip install requests
6. Run: python twitter_iot_scraper.py
"""

import requests
import csv
import time
import os
from datetime import datetime

# ============================================================
# CONFIGURATION — Fill in your Twitter Bearer Token here
# ============================================================
BEARER_TOKEN = "AAAAAAAAAAAAAAAAAAAAANLy8wEAAAAAcKOKPWhAbBuIX3SFSV0b4RtZfc0%3Dc2N4yX0nPhRTJpYjY1hIcbYc8pzdQkxhQ3yWE2kig0iVqhg2gI"

# Output CSV file name
OUTPUT_FILE = f"iot_leads_{datetime.now().strftime('%Y%m%d_%H%M%S')}.csv"

# How many users to collect (max 1000 recommended on free tier)
MAX_RESULTS_PER_QUERY = 100  # per query (max 100 on free tier per request)

# IoT-related search queries (bio/keyword search)
SEARCH_QUERIES = [
    "IoT developer",
    "Internet of Things engineer",
    "embedded systems developer",
    "IoT architect",
    "IIoT engineer",
    "smart devices developer",
    "connected devices engineer",
    "IoT consultant",
    "edge computing engineer",
    "firmware developer IoT",
]

# ============================================================
# Twitter API v2 Client
# ============================================================

HEADERS = {"Authorization": f"Bearer {BEARER_TOKEN}"}

def search_users_by_query(query: str, max_results: int = 10) -> list:
    """
    Search Twitter users by keyword using the users/search endpoint.
    Returns a list of user objects.
    """
    url = "https://api.twitter.com/2/users/search"
    params = {
        "query": query,
        "max_results": min(max_results, 100),
        "user.fields": "id,name,username,description,location,entities,public_metrics,created_at",
    }

    try:
        response = requests.get(url, headers=HEADERS, params=params)

        if response.status_code == 200:
            data = response.json()
            return data.get("data", [])
        elif response.status_code == 429:
            print("  ⚠️  Rate limit hit. Waiting 60 seconds...")
            time.sleep(60)
            return []
        elif response.status_code == 401:
            print("  ❌ Unauthorized — Check your Bearer Token.")
            return []
        elif response.status_code == 403:
            print("  ❌ Forbidden — Your app may not have User Search access.")
            print("     Note: User search requires Basic ($100/mo) or higher tier.")
            print("     Use search_tweets_for_users() instead (works on free tier).")
            return []
        else:
            print(f"  ⚠️  Error {response.status_code}: {response.text[:200]}")
            return []
    except Exception as e:
        print(f"  ❌ Request failed: {e}")
        return []


def search_tweets_for_users(query: str, max_results: int = 10) -> list:
    """
    FREE TIER ALTERNATIVE: Search recent tweets by keyword and extract unique authors.
    Works on the free Twitter API tier (500k tweets/month).
    Returns a list of user-like dicts.
    """
    url = "https://api.twitter.com/2/tweets/search/recent"
    params = {
        "query": f"{query} -is:retweet lang:en",
        "max_results": min(max_results, 100),
        "tweet.fields": "author_id,text,created_at",
        "expansions": "author_id",
        "user.fields": "id,name,username,description,location,public_metrics,entities,created_at",
    }

    try:
        response = requests.get(url, headers=HEADERS, params=params)

        if response.status_code == 200:
            data = response.json()
            users = data.get("includes", {}).get("users", [])
            return users
        elif response.status_code == 429:
            print("  ⚠️  Rate limit hit. Waiting 60 seconds...")
            time.sleep(60)
            return []
        elif response.status_code == 401:
            print("  ❌ Unauthorized — Check your Bearer Token.")
            return []
        else:
            print(f"  ⚠️  Error {response.status_code}: {response.text[:200]}")
            return []
    except Exception as e:
        print(f"  ❌ Request failed: {e}")
        return []


def extract_website(user: dict) -> str:
    """Extract website URL from user entities if available."""
    try:
        urls = user.get("entities", {}).get("url", {}).get("urls", [])
        if urls:
            return urls[0].get("expanded_url", "")
    except Exception:
        pass
    return ""


def extract_email_hint(user: dict) -> str:
    """
    Try to find an email hint in bio (some users put email in description).
    Basic pattern check only — not guaranteed.
    """
    import re
    description = user.get("description", "")
    email_pattern = r'[a-zA-Z0-9._%+-]+@[a-zA-Z0-9.-]+\.[a-zA-Z]{2,}'
    match = re.search(email_pattern, description)
    return match.group(0) if match else ""


def save_to_csv(leads: list, filename: str):
    """Save collected leads to a CSV file."""
    if not leads:
        print("No leads to save.")
        return

    fieldnames = [
        "name",
        "username",
        "twitter_url",
        "bio",
        "location",
        "website",
        "email_in_bio",
        "followers",
        "following",
        "tweet_count",
        "account_created",
        "found_via_query",
    ]

    with open(filename, "w", newline="", encoding="utf-8") as f:
        writer = csv.DictWriter(f, fieldnames=fieldnames)
        writer.writeheader()
        writer.writerows(leads)

    print(f"\n✅ Saved {len(leads)} leads to: {filename}")


# ============================================================
# Main Scraper
# ============================================================

def run_scraper():
    print("=" * 55)
    print("  AliSquare — Twitter IoT Lead Scraper")
    print("=" * 55)

    if BEARER_TOKEN == "YOUR_BEARER_TOKEN_HERE":
        print("\n❌ ERROR: Please set your BEARER_TOKEN at the top of this script.")
        print("   Get it from: https://developer.twitter.com\n")
        return

    all_leads = []
    seen_ids = set()

    for i, query in enumerate(SEARCH_QUERIES, 1):
        print(f"\n[{i}/{len(SEARCH_QUERIES)}] Searching: '{query}'...")

        # Try tweet search (works on free tier)
        users = search_tweets_for_users(query, max_results=MAX_RESULTS_PER_QUERY)

        new_count = 0
        for user in users:
            uid = user.get("id")
            if uid in seen_ids:
                continue
            seen_ids.add(uid)

            metrics = user.get("public_metrics", {})
            lead = {
                "name": user.get("name", ""),
                "username": user.get("username", ""),
                "twitter_url": f"https://twitter.com/{user.get('username', '')}",
                "bio": user.get("description", "").replace("\n", " "),
                "location": user.get("location", ""),
                "website": extract_website(user),
                "email_in_bio": extract_email_hint(user),
                "followers": metrics.get("followers_count", 0),
                "following": metrics.get("following_count", 0),
                "tweet_count": metrics.get("tweet_count", 0),
                "account_created": user.get("created_at", ""),
                "found_via_query": query,
            }
            all_leads.append(lead)
            new_count += 1

        print(f"   Found {new_count} new unique users (total so far: {len(all_leads)})")

        # Respect rate limits — wait between queries
        if i < len(SEARCH_QUERIES):
            print("   Waiting 3 seconds before next query...")
            time.sleep(3)

    # Save results
    save_to_csv(all_leads, OUTPUT_FILE)

    # Print summary
    print("\n" + "=" * 55)
    print(f"  SUMMARY")
    print("=" * 55)
    print(f"  Total unique leads collected : {len(all_leads)}")
    print(f"  Leads with website           : {sum(1 for l in all_leads if l['website'])}")
    print(f"  Leads with email in bio      : {sum(1 for l in all_leads if l['email_in_bio'])}")
    print(f"  Output file                  : {OUTPUT_FILE}")
    print("=" * 55)
    print("\n💡 NEXT STEPS:")
    print("  1. Open the CSV in Excel or Google Sheets")
    print("  2. Filter by 'website' column to find people with sites")
    print("  3. Use Hunter.io (free 25/mo) to find emails by domain")
    print("  4. Cross-reference with LinkedIn for company emails")
    print("  5. Use the 'email_in_bio' column for instant contacts\n")


if __name__ == "__main__":
    run_scraper()