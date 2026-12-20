#!/usr/bin/env python3

import json
from datetime import date
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
ASSETS = ROOT / "assets"

data_path = ASSETS / "contributions.json"

if not data_path.exists():
    raise SystemExit(
        "contributions.json not found. Run fetch_github_activity.py first."
    )

data = json.loads(data_path.read_text(encoding="utf-8"))

days = data.get("days", [])

if not days:
    raise SystemExit("No contribution data found.")

total = sum(day["contributionCount"] for day in days)
repositories = data.get("repositoryCount", 0)

# ---------------- CONTRIBUTION GRAPH ----------------

maximum = max(day["contributionCount"] for day in days) or 1

start_date = date.fromisoformat(data["startDate"])
first_sunday = start_date.toordinal() - ((start_date.weekday() + 1) % 7)

rects = []

for day in days:
    current = date.fromisoformat(day["date"])
    week = (current.toordinal() - first_sunday) // 7
    weekday = (current.weekday() + 1) % 7

    x = 45 + week * 18
    y = 65 + weekday * 24

    count = day["contributionCount"]
    opacity = 0.10 + 0.85 * (count / maximum)

    rects.append(
        f'<rect x="{x}" y="{y}" width="12" height="12" '
        f'rx="3" fill="#58a6ff" fill-opacity="{opacity:.3f}">'
        f'<title>{day["date"]}: {count} contributions</title>'
        f"</rect>"
    )

graph_svg = f"""
<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 1200 370">
  <rect width="100%" height="100%" rx="20"
        fill="#0d1117" stroke="#21262d"/>

  <text x="42" y="36" fill="#8b949e"
        font-family="monospace" font-size="13">
    CONTRIBUTION SIGNAL // {total} CONTRIBUTIONS
  </text>

  <g>
    {''.join(rects)}
  </g>

  <text x="42" y="350" fill="#8b949e"
        font-family="monospace" font-size="11">LOW</text>

  <text x="1110" y="350" fill="#8b949e"
        font-family="monospace" font-size="11">HIGH</text>
</svg>
"""

(ASSETS / "contribution-neural.svg").write_text(graph_svg, encoding="utf-8")

# ---------------- GITHUB TELEMETRY ----------------

telemetry_svg = f"""
<svg xmlns="http://www.w3.org/2000/svg"
     viewBox="0 0 1200 190">

  <rect width="1200" height="190" rx="20"
        fill="#0d1117" stroke="#21262d"/>

  <g font-family="monospace">

    <text x="40" y="38" fill="#8b949e" font-size="13">
      GITHUB TELEMETRY // LIVE PROFILE SIGNAL
    </text>

    <text x="70" y="105" fill="#ffffff" font-size="34">
      {repositories}
    </text>
    <text x="70" y="130" fill="#8b949e" font-size="12">
      TOTAL REPOSITORIES
    </text>

    <text x="350" y="105" fill="#ffffff" font-size="34">
      {total}
    </text>
    <text x="350" y="130" fill="#8b949e" font-size="12">
      CONTRIBUTIONS / 365 DAYS
    </text>

    <text x="750" y="105" fill="#ffffff" font-size="34">
      AI
    </text>
    <text x="750" y="130" fill="#8b949e" font-size="12">
      PRIMARY FOCUS
    </text>

    <circle cx="1010" cy="96" r="9" fill="#3fb950"/>

    <text x="1030" y="105" fill="#ffffff" font-size="20">
      ACTIVE
    </text>
    <text x="1010" y="130" fill="#8b949e" font-size="12">
      BUILDING
    </text>

  </g>
</svg>
"""

(ASSETS / "github-telemetry.svg").write_text(telemetry_svg, encoding="utf-8")

print("Generated contribution-neural.svg")
print("Generated github-telemetry.svg")
print("Repositories:", repositories)
print("Contributions:", total)
