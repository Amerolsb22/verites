import json
import os
from pathlib import Path
from datetime import datetime

# === Paths ===
BASE_DIR = Path(__file__).resolve().parent.parent
INPUT_LOG = BASE_DIR / "logs" / "impact_events.jsonl"
OUTPUT_JSON = BASE_DIR / "logs" / "map_alerts.json"

# === Coordinates Resolver ===
REGION_COORDS = {
    "usa": {"lat": 38.8951, "lng": -77.0364, "region": "north_america"},
    "mena": {"lat": 25.276987, "lng": 55.296249, "region": "middle_east"},
    "europe": {"lat": 50.8503, "lng": 4.3517, "region": "europe"},
    "asia": {"lat": 35.8617, "lng": 104.1954, "region": "asia"},
    "global": {"lat": 20.0, "lng": 0.0, "region": "global"}
}

# === Helper ===
def normalize_region(region):
    return region.lower().strip() if region else "global"

def transform_alert(entry):
    region_key = normalize_region(entry.get("region", "global"))
    coords = REGION_COORDS.get(region_key, REGION_COORDS["global"])

    return {
        "lat": coords["lat"],
        "lng": coords["lng"],
        "region": coords["region"],
        "country": region_key.upper(),
        "timestamp": entry.get("timestamp"),
        "title": entry.get("title"),
        "certainty": entry.get("certainty", 0),
        "warning": entry.get("warning"),
        "impact": entry.get("impact", {}),
        "url": entry.get("url")
    }

# === Main Process ===
def main():
    if not INPUT_LOG.exists():
        print(f"❌ Log file not found: {INPUT_LOG}")
        return

    transformed = []
    with open(INPUT_LOG, "r", encoding="utf-8") as f:
        for line in f:
            try:
                entry = json.loads(line)
                alert = transform_alert(entry)
                transformed.append(alert)
            except json.JSONDecodeError:
                print("⚠️ Skipping invalid JSON line.")

    with open(OUTPUT_JSON, "w", encoding="utf-8") as out:
        json.dump(transformed, out, indent=2)

    print(f"✅ Transformed {len(transformed)} alerts to {OUTPUT_JSON}")

if __name__ == "__main__":
    main()
