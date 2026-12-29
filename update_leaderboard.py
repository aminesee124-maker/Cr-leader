import os
import json
from datetime import datetime, timezone
import urllib.request

API_TOKEN = os.environ["CR_API_TOKEN"]

# استخدام بروكسي RoyaleAPI لتفادي مشكلة تغيّر الـ IP
# مسار طريق الأساطير (Path of Legend) للموسم الحالي (2026-12)
URL = "https://proxy.royaleapi.dev/v1/locations/global/pathoflegend/2026-12/rankings/players?limit=100"

req = urllib.request.Request(
    URL,
    headers={
        "Authorization": f"Bearer {API_TOKEN}",
        "Accept": "application/json",
        "User-Agent": "Mozilla/5.0"
    }
)

with urllib.request.urlopen(req) as response:
    data = json.loads(response.read().decode("utf-8"))

items = data.get("items", [])

# تجهيز الصيغة المطابقة تماماً لما يطلبه تطبيقك: { updatedAt, count, items }
output = {
    "updatedAt": datetime.now(timezone.utc).strftime("%Y-%m-%dT%H:%M:%SZ"),
    "count": len(items),
    "items": items
}

with open("leaderboard.json", "w", encoding="utf-8") as f:
    json.dump(output, f, ensure_ascii=False, indent=2)

print(f"Successfully updated {len(items)} players.")
