import os
import json
import time
from datetime import datetime, timezone
import urllib.request
import urllib.error
import urllib.parse

API_TOKEN = os.environ["CR_API_TOKEN"]

# الحد الأقصى لعدد اللاعبين الذي تريد جلبه (يمكنك تغييره مثلاً إلى 3000 أو 5000)
TARGET_PLAYERS = 5000
BATCH_LIMIT = 1000  # الحد الأقصى في الطلب الواحد من Clash Royale API

headers = {
    "Authorization": f"Bearer {API_TOKEN}",
    "Accept": "application/json",
    "User-Agent": "Mozilla/5.0"
}

# المسارات المحتملة لطريق الأساطير (بدون limit لأنه سيُضاف تلقائياً)
BASE_URLS = [
    "https://proxy.royaleapi.dev/v1/locations/global/pathoflegend/current/rankings/players",
    "https://proxy.royaleapi.dev/v1/locations/global/pathoflegend/players",
    "https://proxy.royaleapi.dev/v1/locations/global/pathoflegend/2026-12/rankings/players"
]

def fetch_url(url):
    req = urllib.request.Request(url, headers=headers)
    with urllib.request.urlopen(req) as response:
        return json.loads(response.read().decode("utf-8"))

# 1. تحديد أول رابط يعمل من القائمة وجلب الدفعة الأولى
working_base_url = None
first_data = None

for base_url in BASE_URLS:
    try:
        test_url = f"{base_url}?limit={BATCH_LIMIT}"
        first_data = fetch_url(test_url)
        working_base_url = base_url
        print(f"Connected successfully using: {base_url}")
        break
    except urllib.error.HTTPError as e:
        print(f"Failed ({e.code}) for URL: {base_url}")

if first_data is None or working_base_url is None:
    raise Exception("All Path of Legend URLs returned an error (likely 404).")

# 2. تجميع اللاعبين واستخدام paging.cursors.after لجلب البقية
all_items = first_data.get("items", [])
after_cursor = first_data.get("paging", {}).get("cursors", {}).get("after")

while after_cursor and len(all_items) < TARGET_PLAYERS:
    # تشفير المؤشر لأنه قد يحتوي على رموز خاصة
    encoded_cursor = urllib.parse.quote(after_cursor)
    remaining = TARGET_PLAYERS - len(all_items)
    current_limit = min(BATCH_LIMIT, remaining)
    
    next_url = f"{working_base_url}?limit={current_limit}&after={encoded_cursor}"
    print(f"Fetching next batch ({len(all_items)} players collected so far)...")
    
    try:
        data = fetch_url(next_url)
        new_items = data.get("items", [])
        if not new_items:
            break
            
        all_items.extend(new_items)
        after_cursor = data.get("paging", {}).get("cursors", {}).get("after")
        
        # مهلة قصيرة لتفادي ضغط الطلبات على البروكسي
        time.sleep(0.5)
    except urllib.error.HTTPError as e:
        print(f"Stopped pagination due to HTTP error: {e.code}")
        break

# قص القائمة لتطابق العدد المطلوب تماماً إن زادت
all_items = all_items[:TARGET_PLAYERS]

output = {
    "updatedAt": datetime.now(timezone.utc).strftime("%Y-%m-%dT%H:%M:%SZ"),
    "count": len(all_items),
    "items": all_items
}

with open("leaderboard.json", "w", encoding="utf-8") as f:
    json.dump(output, f, ensure_ascii=False, indent=2)

print(f"Successfully updated {len(all_items)} players using {working_base_url}")
