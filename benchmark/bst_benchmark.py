"""
Benchmark Empiris Traversal Binary Search Tree (BST) Berbasis Rating Destinasi Wisata
Sumber Data Tunggal: data/tourism_rating.csv (10.000 baris: User_Id, Place_Id, Place_Ratings)

Mengimplementasikan dan membandingkan algoritma Traversal Pohon Biner:
- Preorder, Inorder, Postorder (Iteratif vs Rekursif) — O(n)
pada berbagai ukuran masukan (1, 10, 20, ..., 10000) dan 3 skenario struktur BST:
- Best Case: Balanced BST (h = floor(log2 n) + 1)
- Average Case: Urutan Asli Dataset (tourism_rating.csv)
- Worst Case: Skewed / Degenerate BST (h = n)
"""

from __future__ import annotations

import csv
import json
import math
import sys
import time
from collections import defaultdict
from dataclasses import dataclass
from pathlib import Path
from typing import Callable

ROOT = Path(__file__).resolve().parent.parent
RATING_CSV = ROOT / "data" / "tourism_rating.csv"
RESULTS_DIR = ROOT / "benchmark" / "results"

INPUT_SIZES = [1, 10, 20, 50, 100, 200, 437, 1000, 2000, 5000, 10000]
TRAVERSALS = ["inorder", "preorder", "postorder"]
SCENARIOS = ["balanced", "dataset", "skewed"]


@dataclass(slots=True)
class RatingRecord:
    record_id: int
    user_id: int
    place_id: int
    rating: float


class BSTNode:
    __slots__ = ("rating", "record_id", "data", "left", "right")

    def __init__(self, record: RatingRecord) -> None:
        self.rating: float = record.rating
        self.record_id: int = record.record_id
        self.data: RatingRecord = record
        self.left: BSTNode | None = None
        self.right: BSTNode | None = None


def compare_key(r1: float, id1: int, r2: float, id2: int) -> int:
    if r1 < r2:
        return -1
    if r1 > r2:
        return 1
    if id1 < id2:
        return -1
    if id1 > id2:
        return 1
    return 0


class RatingBST:
    """Binary Search Tree data rating pariwisata dengan kunci komposit (rating, record_id)."""

    def __init__(self) -> None:
        self.root: BSTNode | None = None
        self.size: int = 0

    def insert_iterative(self, record: RatingRecord) -> None:
        new_node = BSTNode(record)
        self.size += 1
        if self.root is None:
            self.root = new_node
            return
        curr = self.root
        while True:
            cmp = compare_key(record.rating, record.record_id, curr.rating, curr.record_id)
            if cmp < 0:
                if curr.left is None:
                    curr.left = new_node
                    return
                curr = curr.left
            else:
                if curr.right is None:
                    curr.right = new_node
                    return
                curr = curr.right

    def build_balanced(self, records: list[RatingRecord]) -> None:
        """Best Case: membangun Balanced BST dari data terurut (median-first, iteratif)."""
        sorted_recs = sorted(records, key=lambda r: (r.rating, r.record_id))
        n = len(sorted_recs)
        self.size = n
        if n == 0:
            self.root = None
            return

        mid = (n - 1) // 2
        self.root = BSTNode(sorted_recs[mid])
        stack: list[tuple[BSTNode, bool, int, int]] = []
        if mid + 1 <= n - 1:
            stack.append((self.root, False, mid + 1, n - 1))
        if 0 <= mid - 1:
            stack.append((self.root, True, 0, mid - 1))

        while stack:
            parent, is_left, lo, hi = stack.pop()
            m = (lo + hi) // 2
            node = BSTNode(sorted_recs[m])
            if is_left:
                parent.left = node
            else:
                parent.right = node
            if m + 1 <= hi:
                stack.append((node, False, m + 1, hi))
            if lo <= m - 1:
                stack.append((node, True, lo, m - 1))

    def build_dataset_order(self, records: list[RatingRecord]) -> None:
        """Average Case: menyisipkan data sesuai urutan asli tourism_rating.csv."""
        self.root = None
        self.size = 0
        for rec in records:
            self.insert_iterative(rec)

    def build_skewed(self, records: list[RatingRecord]) -> None:
        """Worst Case: data terurut turun (rating tertinggi -> terendah) -> BST miring ke kiri (h = n)."""
        sorted_desc = sorted(records, key=lambda r: (r.rating, r.record_id), reverse=True)
        self.size = len(sorted_desc)
        if not sorted_desc:
            self.root = None
            return
        self.root = BSTNode(sorted_desc[0])
        curr = self.root
        for rec in sorted_desc[1:]:
            node = BSTNode(rec)
            curr.left = node
            curr = node

    def height(self) -> int:
        if self.root is None:
            return 0
        max_h = 0
        stack: list[tuple[BSTNode, int]] = [(self.root, 1)]
        while stack:
            node, depth = stack.pop()
            if depth > max_h:
                max_h = depth
            if node.left is not None:
                stack.append((node.left, depth + 1))
            if node.right is not None:
                stack.append((node.right, depth + 1))
        return max_h

    # =========================================================================
    # TRAVERSAL ITERATIF — O(n)
    # =========================================================================
    def inorder_iterative(self) -> tuple[list[int], int]:
        result: list[int] = []
        stack: list[BSTNode] = []
        curr = self.root
        max_stack = 0
        while curr is not None or stack:
            while curr is not None:
                stack.append(curr)
                if len(stack) > max_stack:
                    max_stack = len(stack)
                curr = curr.left
            curr = stack.pop()
            result.append(curr.record_id)
            curr = curr.right
        return result, max_stack

    def preorder_iterative(self) -> tuple[list[int], int]:
        if self.root is None:
            return [], 0
        result: list[int] = []
        stack: list[BSTNode] = [self.root]
        max_stack = 1
        while stack:
            if len(stack) > max_stack:
                max_stack = len(stack)
            curr = stack.pop()
            result.append(curr.record_id)
            if curr.right is not None:
                stack.append(curr.right)
            if curr.left is not None:
                stack.append(curr.left)
        return result, max_stack

    def postorder_iterative(self) -> tuple[list[int], int]:
        result: list[int] = []
        stack: list[BSTNode] = []
        curr = self.root
        last_visited: BSTNode | None = None
        max_stack = 0
        while curr is not None or stack:
            if curr is not None:
                stack.append(curr)
                if len(stack) > max_stack:
                    max_stack = len(stack)
                curr = curr.left
            else:
                peek = stack[-1]
                if peek.right is not None and last_visited is not peek.right:
                    curr = peek.right
                else:
                    result.append(peek.record_id)
                    last_visited = stack.pop()
        return result, max_stack

    # =========================================================================
    # TRAVERSAL REKURSIF — O(n)
    # =========================================================================
    def inorder_recursive(self) -> tuple[list[int], int]:
        result: list[int] = []
        max_depth = 0

        def dfs(node: BSTNode | None, depth: int) -> None:
            nonlocal max_depth
            if node is None:
                return
            if depth > max_depth:
                max_depth = depth
            dfs(node.left, depth + 1)
            result.append(node.record_id)
            dfs(node.right, depth + 1)

        dfs(self.root, 1)
        return result, max_depth

    def preorder_recursive(self) -> tuple[list[int], int]:
        result: list[int] = []
        max_depth = 0

        def dfs(node: BSTNode | None, depth: int) -> None:
            nonlocal max_depth
            if node is None:
                return
            if depth > max_depth:
                max_depth = depth
            result.append(node.record_id)
            dfs(node.left, depth + 1)
            dfs(node.right, depth + 1)

        dfs(self.root, 1)
        return result, max_depth

    def postorder_recursive(self) -> tuple[list[int], int]:
        result: list[int] = []
        max_depth = 0

        def dfs(node: BSTNode | None, depth: int) -> None:
            nonlocal max_depth
            if node is None:
                return
            if depth > max_depth:
                max_depth = depth
            dfs(node.left, depth + 1)
            dfs(node.right, depth + 1)
            result.append(node.record_id)

        dfs(self.root, 1)
        return result, max_depth

    # =========================================================================
    # PENCARIAN RENTANG RATING (BST PRUNING)
    # =========================================================================
    def search_rating_range_iterative(self, min_r: float, max_r: float) -> tuple[list[RatingRecord], int]:
        found: list[RatingRecord] = []
        visited = 0
        if self.root is None:
            return found, visited
        stack: list[BSTNode] = [self.root]
        while stack:
            node = stack.pop()
            visited += 1
            if min_r <= node.rating <= max_r:
                found.append(node.data)
            if node.right is not None and node.rating <= max_r:
                stack.append(node.right)
            if node.left is not None and node.rating >= min_r:
                stack.append(node.left)
        return found, visited


def load_rating_records() -> tuple[list[RatingRecord], list[RatingRecord]]:
    """
    Memuat 10.000 baris asli dari data/tourism_rating.csv beserta ringkasan
    rata-rata rating per Place_Id (437 destinasi unik) yang dihitung murni dari berkas ini.
    """
    raw_records: list[RatingRecord] = []
    by_place: defaultdict[int, list[int]] = defaultdict(list)

    with RATING_CSV.open("r", encoding="utf-8-sig", newline="") as f:
        for idx, row in enumerate(csv.DictReader(f), start=1):
            uid = int(row["User_Id"])
            pid = int(row["Place_Id"])
            pr = int(row["Place_Ratings"])
            raw_records.append(RatingRecord(record_id=idx, user_id=uid, place_id=pid, rating=float(pr)))
            by_place[pid].append(pr)

    place_averages = [
        RatingRecord(
            record_id=pid,
            user_id=len(vals),
            place_id=pid,
            rating=round(sum(vals) / len(vals), 2),
        )
        for pid, vals in sorted(by_place.items())
    ]

    return raw_records, place_averages


def measure_fn(fn: Callable[[], tuple[list[int], int]], n: int) -> tuple[float, int, list[int]]:
    reps = 400 if n <= 20 else 150 if n <= 200 else 40 if n <= 1000 else 15 if n <= 5000 else 7
    sample_res, max_stack = fn()
    start = time.perf_counter_ns()
    for _ in range(reps):
        fn()
    elapsed_ns = time.perf_counter_ns() - start
    avg_ms = (elapsed_ns / reps) / 1_000_000.0
    return avg_ms, max_stack, sample_res


def build_tree(records: list[RatingRecord], scenario: str) -> RatingBST:
    bst = RatingBST()
    if scenario == "balanced":
        bst.build_balanced(records)
    elif scenario == "dataset":
        bst.build_dataset_order(records)
    elif scenario == "skewed":
        bst.build_skewed(records)
    else:
        raise ValueError(f"Unknown scenario: {scenario}")
    return bst


def generate_svg_chart(
    title: str,
    subtitle: str,
    output_path: Path,
    series: list[tuple[str, str, str, str, list[tuple[int, float | None]]]],
) -> None:
    width, height = 880, 480
    pad_l, pad_r, pad_t, pad_b = 84, 36, 78, 72
    plot_w = width - pad_l - pad_r
    plot_h = height - pad_t - pad_b

    all_x = sorted({x for _, _, _, _, pts in series for x, _ in pts})
    all_y = [y for _, _, _, _, pts in series for _, y in pts if y is not None]
    max_x = max(all_x) if all_x else 10000
    max_y = max(all_y) * 1.15 if all_y else 1.0
    if max_y <= 0:
        max_y = 1.0

    def sx(x: float) -> float:
        return pad_l + (x / max_x) * plot_w

    def sy(y: float) -> float:
        return pad_t + plot_h - (y / max_y) * plot_h

    lines: list[str] = [
        f'<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 {width} {height}" width="{width}" height="{height}" role="img" aria-label="{title}">',
        "<style>",
        "  .bg { fill: #fbfaf7; }",
        "  .grid { stroke: #e2dfd7; stroke-width: 1; }",
        "  .axis { stroke: #3d4852; stroke-width: 1.5; }",
        "  .title { font: 700 18px 'Segoe UI', system-ui, sans-serif; fill: #142228; }",
        "  .subtitle { font: 400 12.5px 'Segoe UI', system-ui, sans-serif; fill: #51616b; }",
        "  .tick { font: 400 11.5px 'Segoe UI', system-ui, sans-serif; fill: #4a5963; }",
        "  .axis-label { font: 600 12.5px 'Segoe UI', system-ui, sans-serif; fill: #24333d; }",
        "  .legend { font: 600 12px 'Segoe UI', system-ui, sans-serif; fill: #1d2b33; }",
        "</style>",
        f'<rect class="bg" width="{width}" height="{height}" rx="12" />',
        f'<text class="title" x="{pad_l}" y="34">{title}</text>',
        f'<text class="subtitle" x="{pad_l}" y="54">{subtitle}</text>',
    ]

    for i in range(6):
        yv = (max_y / 5) * i
        yp = sy(yv)
        lines.append(f'<line class="grid" x1="{pad_l}" y1="{yp:.1f}" x2="{width - pad_r}" y2="{yp:.1f}" />')
        lines.append(f'<text class="tick" x="{pad_l - 10}" y="{yp + 4:.1f}" text-anchor="end">{yv:.2f}</text>')

    for xv in [0, 2000, 4000, 6000, 8000, 10000]:
        xp = sx(xv)
        lines.append(f'<line class="grid" x1="{xp:.1f}" y1="{pad_t}" x2="{xp:.1f}" y2="{pad_t + plot_h}" />')
        lines.append(f'<text class="tick" x="{xp:.1f}" y="{pad_t + plot_h + 22}" text-anchor="middle">{xv:,}</text>')

    lines.append(f'<line class="axis" x1="{pad_l}" y1="{pad_t}" x2="{pad_l}" y2="{pad_t + plot_h}" />')
    lines.append(f'<line class="axis" x1="{pad_l}" y1="{pad_t + plot_h}" x2="{width - pad_r}" y2="{pad_t + plot_h}" />')
    lines.append(
        f'<text class="axis-label" x="{pad_l + plot_w / 2:.1f}" y="{height - 16}" text-anchor="middle">Ukuran Masukan (n = jumlah baris rating tourism_rating.csv dalam BST)</text>'
    )
    lines.append(
        f'<text class="axis-label" x="22" y="{pad_t + plot_h / 2:.1f}" text-anchor="middle" transform="rotate(-90 22 {pad_t + plot_h / 2:.1f})">Running Time Rata-rata (ms)</text>'
    )

    for label, color, dash, marker, pts in series:
        valid = [(sx(x), sy(y)) for x, y in pts if y is not None]
        if len(valid) >= 2:
            path_d = " ".join(f"{'M' if idx == 0 else 'L'} {px:.2f} {py:.2f}" for idx, (px, py) in enumerate(valid))
            dash_attr = f' stroke-dasharray="{dash}"' if dash else ""
            lines.append(f'<path d="{path_d}" fill="none" stroke="{color}" stroke-width="2.6"{dash_attr} />')
        for px, py in valid:
            if marker == "circle":
                lines.append(f'<circle cx="{px:.2f}" cy="{py:.2f}" r="4.2" fill="{color}" stroke="#fbfaf7" stroke-width="1.4" />')
            else:
                lines.append(
                    f'<polygon points="{px:.2f},{py - 5:.2f} {px + 5:.2f},{py:.2f} {px:.2f},{py + 5:.2f} {px - 5:.2f},{py:.2f}" fill="{color}" stroke="#fbfaf7" stroke-width="1.3" />'
                )

    lx, ly = pad_l + 16, pad_t + 14
    box_h = 18 + len(series) * 24
    lines.append(f'<rect x="{lx}" y="{ly}" width="310" height="{box_h}" rx="8" fill="#ffffff" fill-opacity="0.92" stroke="#dcd8ce" />')
    for idx, (label, color, dash, marker, _) in enumerate(series):
        row_y = ly + 22 + idx * 24
        dash_attr = f' stroke-dasharray="{dash}"' if dash else ""
        lines.append(f'<line x1="{lx + 14}" y1="{row_y - 4}" x2="{lx + 42}" y2="{row_y - 4}" stroke="{color}" stroke-width="2.6"{dash_attr} />')
        if marker == "circle":
            lines.append(f'<circle cx="{lx + 28}" cy="{row_y - 4}" r="4" fill="{color}" />')
        else:
            lines.append(f'<polygon points="{lx + 28},{row_y - 9} {lx + 33},{row_y - 4} {lx + 28},{row_y + 1} {lx + 23},{row_y - 4}" fill="{color}" />')
        lines.append(f'<text class="legend" x="{lx + 52}" y="{row_y}">{label}</text>')

    lines.append("</svg>")
    output_path.write_text("\n".join(lines), encoding="utf-8")


def main() -> None:
    RESULTS_DIR.mkdir(parents=True, exist_ok=True)
    raw_records, place_averages = load_rating_records()
    print(f"Loaded {len(raw_records)} rows strictly from {RATING_CSV.name} ({len(place_averages)} unique Place_Id).")

    default_rec_limit = sys.getrecursionlimit()
    sys.setrecursionlimit(25000)

    results: list[dict[str, object]] = []

    for scenario in SCENARIOS:
        for n in INPUT_SIZES:
            subset = raw_records[:n]
            bst = build_tree(subset, scenario)
            h = bst.height()
            ideal_h = math.floor(math.log2(n)) + 1 if n > 0 else 0

            for trav in TRAVERSALS:
                iter_fn = getattr(bst, f"{trav}_iterative")
                rec_fn = getattr(bst, f"{trav}_recursive")

                iter_ms, iter_stack, iter_out = measure_fn(iter_fn, n)
                rec_ms, rec_stack, rec_out = measure_fn(rec_fn, n)

                assert iter_out == rec_out, f"Mismatch on {scenario}/{trav}/n={n}"
                assert len(iter_out) == n, f"Expected {n} visited nodes, got {len(iter_out)}"

                exceeds_default_limit = rec_stack >= default_rec_limit - 20
                ratio = rec_ms / iter_ms if iter_ms > 0 else 1.0

                results.append(
                    {
                        "scenario": scenario,
                        "traversal": trav,
                        "n": n,
                        "tree_height": h,
                        "ideal_height": ideal_h,
                        "iterative_ms": round(iter_ms, 5),
                        "recursive_ms": round(rec_ms, 5),
                        "ratio_rec_over_iter": round(ratio, 3),
                        "iterative_max_stack": iter_stack,
                        "recursive_max_depth": rec_stack,
                        "exceeds_python_default_limit": exceeds_default_limit,
                    }
                )

    # Demo BST Pruning pada 437 Place_Id unik (agregat rata-rata rating murni dari tourism_rating.csv)
    bst_places = build_tree(place_averages, "balanced")
    found_high, visited_high = bst_places.search_rating_range_iterative(3.5, 5.0)
    search_summary = {
        "source_file": "tourism_rating.csv",
        "total_unique_places": len(place_averages),
        "bst_height_balanced": bst_places.height(),
        "query_avg_rating_range": [3.5, 5.0],
        "matched_count": len(found_high),
        "bst_nodes_visited": visited_high,
        "linear_scan_nodes": len(place_averages),
        "visited_reduction_pct": round((1 - visited_high / len(place_averages)) * 100, 1),
    }

    # Simpan CSV & JSON
    csv_path = RESULTS_DIR / "benchmark_results.csv"
    with csv_path.open("w", encoding="utf-8", newline="") as f:
        writer = csv.DictWriter(f, fieldnames=list(results[0].keys()))
        writer.writeheader()
        writer.writerows(results)

    json_path = RESULTS_DIR / "benchmark_results.json"
    json_path.write_text(
        json.dumps(
            {
                "source_file": "data/tourism_rating.csv",
                "python_version": sys.version.split()[0],
                "default_recursion_limit": default_rec_limit,
                "search_pruning_demo": search_summary,
                "results": results,
            },
            indent=2,
        ),
        encoding="utf-8",
    )

    def get_pts(scenario: str, trav: str, field: str) -> list[tuple[int, float | None]]:
        return [
            (int(r["n"]), float(r[field]))
            for r in results
            if r["scenario"] == scenario and r["traversal"] == trav
        ]

    generate_svg_chart(
        "Perbandingan Running Time Inorder Traversal — Best Case (Balanced BST)",
        "Dataset: tourism_rating.csv (n = 1 hingga 10.000) | Tinggi Pohon h = floor(log2 n) + 1 | O(n)",
        RESULTS_DIR / "grafik_balanced_inorder.svg",
        [
            ("Inorder Iteratif — O(n)", "#0d5c63", "", "circle", get_pts("balanced", "inorder", "iterative_ms")),
            ("Inorder Rekursif — O(n)", "#d96b27", "6 4", "diamond", get_pts("balanced", "inorder", "recursive_ms")),
        ],
    )

    generate_svg_chart(
        "Perbandingan Running Time Inorder Traversal — Worst Case (Skewed BST)",
        "Dataset: tourism_rating.csv Terurut Turun (h = n) | Rekursif Stack Overflow pada batas default (n >= 1.000)",
        RESULTS_DIR / "grafik_skewed_inorder.svg",
        [
            ("Inorder Iteratif (Heap Stack) — O(n)", "#0d5c63", "", "circle", get_pts("skewed", "inorder", "iterative_ms")),
            ("Inorder Rekursif (Call Stack) — O(n)", "#d96b27", "6 4", "diamond", get_pts("skewed", "inorder", "recursive_ms")),
        ],
    )

    generate_svg_chart(
        "Perbandingan Tiga Jenis Traversal (Preorder, Inorder, Postorder) — Balanced BST",
        "Dataset: tourism_rating.csv | Seluruh varian traversal iteratif dan rekursif tumbuh linier O(n)",
        RESULTS_DIR / "grafik_semua_traversal.svg",
        [
            ("Inorder Iteratif", "#0d5c63", "", "circle", get_pts("balanced", "inorder", "iterative_ms")),
            ("Inorder Rekursif", "#0d5c63", "5 4", "diamond", get_pts("balanced", "inorder", "recursive_ms")),
            ("Preorder Iteratif", "#2b7a4b", "", "circle", get_pts("balanced", "preorder", "iterative_ms")),
            ("Preorder Rekursif", "#2b7a4b", "5 4", "diamond", get_pts("balanced", "preorder", "recursive_ms")),
            ("Postorder Iteratif", "#d96b27", "", "circle", get_pts("balanced", "postorder", "iterative_ms")),
            ("Postorder Rekursif", "#d96b27", "5 4", "diamond", get_pts("balanced", "postorder", "recursive_ms")),
        ],
    )

    for sc_title, sc_key in [
        ("BALANCED BST (BEST CASE)", "balanced"),
        ("URUTAN ASLI tourism_rating.csv (AVERAGE CASE)", "dataset"),
        ("SKEWED BST (WORST CASE)", "skewed"),
    ]:
        print(f"\n=== RINGKASAN INORDER — {sc_title} ===")
        print(f"{'n':>6} | {'h':>5} | {'Iteratif (ms)':>13} | {'Rekursif (ms)':>13} | {'Rasio R/I':>9} | {'Stack(I/R)':>11}")
        for r in results:
            if r["scenario"] == sc_key and r["traversal"] == "inorder":
                print(
                    f"{r['n']:>6} | {r['tree_height']:>5} | {r['iterative_ms']:>13.5f} | "
                    f"{r['recursive_ms']:>13.5f} | {r['ratio_rec_over_iter']:>8.2f}x | "
                    f"{r['iterative_max_stack']:>5}/{r['recursive_max_depth']:<5}"
                )

    print("\n=== PERBANDINGAN 3 TRAVERSAL PADA n=10000 ===")
    for sc_key in ["balanced", "skewed"]:
        for tr in TRAVERSALS:
            r = next(x for x in results if x["scenario"] == sc_key and x["traversal"] == tr and x["n"] == 10000)
            print(
                f"{sc_key:8} | {tr:9} | h={r['tree_height']:5} | iter={r['iterative_ms']:7.4f}ms | "
                f"rec={r['recursive_ms']:7.4f}ms | R/I={r['ratio_rec_over_iter']:4.2f}x | "
                f"stack={r['iterative_max_stack']}/{r['recursive_max_depth']}"
            )

    print("\n=== DEMO PERCEPATAN PENCARIAN RATING BST (437 Place_Id dari tourism_rating.csv) ===")
    print(json.dumps(search_summary, indent=2))


if __name__ == "__main__":
    main()
