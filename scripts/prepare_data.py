"""
Mengolah 4 berkas CSV asli dari Indonesia Tourism Destination Dataset
(tourism_with_id.csv, tourism_rating.csv, package_tourism.csv, user.csv)
menjadi modul JavaScript siap pakai (web/js/dataset.js) untuk aplikasi web.
"""

from __future__ import annotations

import csv
import json
from collections import Counter, defaultdict
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
DATA_DIR = ROOT / "data"
OUTPUT_FILE = ROOT / "web" / "js" / "dataset.js"


def clean_text(value: str | None) -> str:
    if not value:
        return ""
    return " ".join(value.replace("\\n", " ").split()).strip()


def parse_float(value: str | None, default: float = 0.0) -> float:
    try:
        return float(value) if value not in (None, "") else default
    except ValueError:
        return default


def parse_int(value: str | None, default: int = 0) -> int:
    try:
        return int(float(value)) if value not in (None, "") else default
    except ValueError:
        return default


def main() -> None:
    # 1. Baca user.csv (300 wisatawan)
    users: dict[int, dict[str, object]] = {}
    with (DATA_DIR / "user.csv").open("r", encoding="utf-8-sig", newline="") as f:
        for row in csv.DictReader(f):
            uid = parse_int(row.get("User_Id"))
            users[uid] = {
                "id": uid,
                "location": clean_text(row.get("Location")),
                "age": parse_int(row.get("Age")),
            }

    # 2. Baca tourism_rating.csv (10.000 ulasan rating)
    rating_records: list[list[int]] = []
    place_ratings_sum: defaultdict[int, float] = defaultdict(float)
    place_ratings_count: defaultdict[int, int] = defaultdict(int)
    place_user_ages: defaultdict[int, list[int]] = defaultdict(list)
    place_user_origins: defaultdict[int, Counter[str]] = defaultdict(Counter)

    with (DATA_DIR / "tourism_rating.csv").open("r", encoding="utf-8-sig", newline="") as f:
        for row in csv.DictReader(f):
            uid = parse_int(row.get("User_Id"))
            pid = parse_int(row.get("Place_Id"))
            pr = parse_int(row.get("Place_Ratings"))
            rating_records.append([uid, pid, pr])
            place_ratings_sum[pid] += pr
            place_ratings_count[pid] += 1
            if uid in users:
                place_user_ages[pid].append(int(users[uid]["age"]))
                loc = str(users[uid]["location"])
                if loc:
                    place_user_origins[pid][loc] += 1

    # 3. Baca package_tourism.csv (100 paket wisata)
    place_packages: defaultdict[str, list[dict[str, object]]] = defaultdict(list)
    packages_summary: list[dict[str, object]] = []
    with (DATA_DIR / "package_tourism.csv").open("r", encoding="utf-8-sig", newline="") as f:
        for row in csv.DictReader(f):
            pkg_id = parse_int(row.get("Package"))
            city = clean_text(row.get("City"))
            places = [
                clean_text(row.get(f"Place_Tourism{i}"))
                for i in range(1, 6)
                if clean_text(row.get(f"Place_Tourism{i}"))
            ]
            packages_summary.append({"id": pkg_id, "city": city, "places": places})
            for pname in places:
                place_packages[pname.lower()].append({"id": pkg_id, "city": city, "places": places})

    # 4. Baca tourism_with_id.csv (437 destinasi wisata)
    destinations: list[dict[str, object]] = []
    city_counts: Counter[str] = Counter()
    category_counts: Counter[str] = Counter()

    with (DATA_DIR / "tourism_with_id.csv").open("r", encoding="utf-8-sig", newline="") as f:
        for row in csv.DictReader(f):
            pid = parse_int(row.get("Place_Id"))
            name = clean_text(row.get("Place_Name"))
            desc = clean_text(row.get("Description"))
            category = clean_text(row.get("Category"))
            city = clean_text(row.get("City"))
            price = parse_int(row.get("Price"))
            rating = round(parse_float(row.get("Rating")), 2)
            time_min = parse_int(row.get("Time_Minutes"), 0)
            lat = round(parse_float(row.get("Lat")), 6)
            lng = round(parse_float(row.get("Long")), 6)

            rev_count = place_ratings_count[pid]
            avg_user_rating = round(place_ratings_sum[pid] / rev_count, 2) if rev_count > 0 else rating
            ages = place_user_ages[pid]
            avg_age = round(sum(ages) / len(ages), 1) if ages else 0.0
            top_origin = (
                place_user_origins[pid].most_common(1)[0][0]
                if place_user_origins[pid]
                else "-"
            )

            matched_pkgs = [p["id"] for p in place_packages.get(name.lower(), [])]

            city_counts[city] += 1
            category_counts[category] += 1

            # Ringkas deskripsi agar tetap informatif namun efisien untuk browser
            short_desc = desc if len(desc) <= 320 else desc[:317].rstrip() + "..."

            destinations.append(
                {
                    "id": pid,
                    "name": name,
                    "description": short_desc,
                    "category": category,
                    "city": city,
                    "price": price,
                    "rating": rating,
                    "timeMinutes": time_min,
                    "lat": lat,
                    "lng": lng,
                    "reviewCount": rev_count,
                    "avgUserRating": avg_user_rating,
                    "avgVisitorAge": avg_age,
                    "topVisitorOrigin": top_origin,
                    "packageIds": matched_pkgs,
                }
            )

    summary = {
        "destinationCount": len(destinations),
        "ratingRecordCount": len(rating_records),
        "packageCount": len(packages_summary),
        "userCount": len(users),
        "cities": sorted(city_counts.keys()),
        "cityCounts": dict(city_counts.most_common()),
        "categories": sorted(category_counts.keys()),
        "categoryCounts": dict(category_counts.most_common()),
        "minRating": min(d["rating"] for d in destinations),
        "maxRating": max(d["rating"] for d in destinations),
    }

    OUTPUT_FILE.parent.mkdir(parents=True, exist_ok=True)
    payload = {
        "summary": summary,
        "destinations": destinations,
        "packages": packages_summary,
        "ratingRecords": rating_records,
    }

    js_content = (
        "// Auto-generated from data/*.csv by scripts/prepare_data.py\n"
        "// Indonesia Tourism Destination Dataset (437 destinations, 10,000 ratings, 100 packages, 300 users)\n"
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
