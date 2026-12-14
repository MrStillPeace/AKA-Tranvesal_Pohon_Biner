"""
Mengolah berkas tunggal data/tourism_rating.csv (Indonesia Tourism Destination Dataset)
menjadi modul JavaScript siap pakai (web/js/dataset.js) untuk aplikasi web.

Kolom sumber: User_Id, Place_Id, Place_Ratings (10.000 baris).
"""

from __future__ import annotations

import csv
import json
from collections import Counter, defaultdict
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
RATING_CSV = ROOT / "data" / "tourism_rating.csv"
OUTPUT_FILE = ROOT / "web" / "js" / "dataset.js"


def main() -> None:
    rating_records: list[list[int]] = []
    place_ratings: defaultdict[int, list[int]] = defaultdict(list)
    place_users: defaultdict[int, list[tuple[int, int]]] = defaultdict(list)
    unique_users: set[int] = set()
    rating_dist: Counter[int] = Counter()

    with RATING_CSV.open("r", encoding="utf-8-sig", newline="") as f:
        for row in csv.DictReader(f):
            uid = int(row["User_Id"])
            pid = int(row["Place_Id"])
            pr = int(row["Place_Ratings"])
            rating_records.append([uid, pid, pr])
            place_ratings[pid].append(pr)
            place_users[pid].append((uid, pr))
            unique_users.add(uid)
            rating_dist[pr] += 1

    # Agregasi per Place_Id murni dari tourism_rating.csv
    places_summary: list[dict[str, object]] = []
    for pid in sorted(place_ratings.keys()):
        vals = place_ratings[pid]
        dist = Counter(vals)
        avg_r = round(sum(vals) / len(vals), 2)
        places_summary.append(
            {
                "placeId": pid,
                "name": f"Destinasi #{pid}",
                "avgRating": avg_r,
                "reviewCount": len(vals),
                "minRating": min(vals),
                "maxRating": max(vals),
                "starCounts": [dist.get(s, 0) for s in range(1, 6)],
                "sampleRatings": place_users[pid][:12],
            }
        )

    all_avgs = [float(p["avgRating"]) for p in places_summary]
    summary = {
        "sourceFile": "tourism_rating.csv",
        "ratingRecordCount": len(rating_records),
        "uniquePlaceCount": len(places_summary),
        "uniqueUserCount": len(unique_users),
        "minRawRating": min(rating_dist.keys()),
        "maxRawRating": max(rating_dist.keys()),
        "minAvgRating": min(all_avgs),
        "maxAvgRating": max(all_avgs),
        "ratingDistribution": {str(k): rating_dist.get(k, 0) for k in range(1, 6)},
    }

    OUTPUT_FILE.parent.mkdir(parents=True, exist_ok=True)
    payload = {
        "summary": summary,
        "places": places_summary,
        "ratingRecords": rating_records,
    }

    js_content = (
        "// Auto-generated strictly from data/tourism_rating.csv by scripts/prepare_data.py\n"
        "// 10,000 rating records (User_Id, Place_Id, Place_Ratings), 437 unique Place_Id, 300 unique User_Id\n"
        "window.TOURISM_DATASET = "
        + json.dumps(payload, ensure_ascii=False, separators=(",", ":"))
        + ";\n"
    )
    OUTPUT_FILE.write_text(js_content, encoding="utf-8")

    size_kb = OUTPUT_FILE.stat().st_size / 1024
    print(f"Generated {OUTPUT_FILE} ({size_kb:.1f} KB)")
    print("Summary:", json.dumps(summary, ensure_ascii=False, indent=2))


if __name__ == "__main__":
    main()
