#!/usr/bin/env python3

import json
import os
import urllib.request
from datetime import datetime, timedelta, timezone
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
ASSETS = ROOT / "assets"

TOKEN = os.getenv("GITHUB_TOKEN")
USER = os.getenv("GITHUB_USERNAME", "Prathmesh-2023")

if not TOKEN:
    raise SystemExit("GITHUB_TOKEN missing")

# Exactly 365 calendar days, including today
today = datetime.now(timezone.utc).date()
start = today - timedelta(days=364)

query = """
query($login: String!, $from: DateTime!, $to: DateTime!) {
  user(login: $login) {
    repositories(
      first: 1
      ownerAffiliations: OWNER
    ) {
      totalCount
    }
    contributionsCollection(from: $from, to: $to) {
      contributionCalendar {
        totalContributions
        weeks {
          contributionDays {
            contributionCount
            date
          }
        }
      }
    }
  }
}
"""

payload = json.dumps(
    {
        "query": query,
        "variables": {
            "login": USER,
            "from": f"{start}T00:00:00Z",
            "to": f"{today}T23:59:59Z",
        },
    }
).encode()

req = urllib.request.Request(
    "https://api.github.com/graphql",
    data=payload,
    headers={
        "Authorization": f"bearer {TOKEN}",
        "Content-Type": "application/json",
        "User-Agent": "profile-generator",
    },
)

with urllib.request.urlopen(req, timeout=30) as response:
    result = json.load(response)

if result.get("errors"):
    raise SystemExit(result["errors"])

user = result["data"]["user"]

if user is None:
    raise SystemExit(f"GitHub user not found: {USER}")

calendar = user["contributionsCollection"]["contributionCalendar"]

# Keep only the exact requested date range.
days = [
    day
    for week in calendar["weeks"]
    for day in week["contributionDays"]
    if start.isoformat() <= day["date"] <= today.isoformat()
]

# Store the repository count and date range alongside contribution data.
calendar["repositoryCount"] = user["repositories"]["totalCount"]
calendar["startDate"] = start.isoformat()
calendar["endDate"] = today.isoformat()
calendar["days"] = days

(ASSETS / "contributions.json").write_text(
    json.dumps(calendar, indent=2), encoding="utf-8"
)

print("Repositories:", calendar["repositoryCount"])
print("Contributions:", sum(d["contributionCount"] for d in days))
print("Date range:", start, "to", today)
