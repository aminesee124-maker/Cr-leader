import os
import json
from datetime import datetime, timezone
import urllib.request
import urllib.error

API_TOKEN = os.environ["CR_API_TOKEN"]

headers = {
    "Authorization": f"Bearer {API_TOKEN}",
    "Accept": "application/json",
    "User-Agent": "Mozilla/5.0"
}

# تجربة المسارات المحتملة لطريق الأساطير في Clash Royale API
URLS = [
    "https://proxy.royaleapi.dev/v1/locations/global/pathoflegend/current/rankings/players?limit=100",
    "https://proxy.royaleapi.dev/v1/locations/global/pathoflegend/players?limit=100",
    "https://proxy.royaleapi.dev/v1/locations/global/pathoflegend/2026-12/rankings/players?limit=100"
]

data = None
used_url = None

for url in URLS:
    try:
        req = urllib.request.Request(url, headers=headers)
        with urllib.request.urlopen(req) as response:
            data = json.loads(response.read().decode("utf-8"))
            used_url = url
            print(f"Success with URL: {url}")
            break
    except urllib.error.HTTPError as e:
        print(f"Failed ({e.code}) for URL: {url}")

if data is None:
    raise Exception("All Path of Legend URLs returned an error (likely 404).")

items = data.get("items", [])

output = {
    "updatedAt": datetime.now(timezone.utc).strftime("%Y-%m-%dT%H:%M:%SZ"),
    "count": len(items),
    "items": items
}

with open("leaderboard.json", "w", encoding="utf-8") as f:
    json.dump(output, f, ensure_ascii=False, indent=2)

print(f"Successfully updated {len(items)} players using {used_url}")
