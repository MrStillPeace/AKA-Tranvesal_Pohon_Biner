"""
Benchmark Empiris Traversal Binary Search Tree (BST) Berbasis Rating Destinasi Wisata
Indonesia Tourism Destination Dataset

Mengimplementasikan dan membandingkan algoritma Traversal Pohon Biner:
- Preorder, Inorder, Postorder (Iteratif vs Rekursif) — O(n)
pada berbagai ukuran masukan (1, 10, 20, ..., 10000) dan 3 skenario struktur BST:
- Best Case: Balanced BST (h = floor(log2 n))
- Average Case: Urutan Asli Dataset
- Worst Case: Skewed / Degenerate BST (h = n - 1)
"""

from __future__ import annotations

import csv
import json
import math
import sys
import time
from dataclasses import dataclass
from pathlib import Path
from typing import Callable

ROOT = Path(__file__).resolve().parent.parent
DATA_DIR = ROOT / "data"
RESULTS_DIR = ROOT / "benchmark" / "results"

INPUT_SIZES = [1, 10, 20, 50, 100, 200, 437, 1000, 2000, 5000, 10000]
TRAVERSALS = ["inorder", "preorder", "postorder"]
SCENARIOS = ["balanced", "dataset", "skewed"]


@dataclass(slots=True)
class TourismRecord:
    record_id: int
    place_id: int
    name: str
    city: str
    category: str
    rating: float


class BSTNode:
    __slots__ = ("rating", "record_id", "data", "left", "right")

    def __init__(self, record: TourismRecord) -> None:
        self.rating: float = record.rating
        self.record_id: int = record.record_id
        self.data: TourismRecord = record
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
    """Binary Search Tree destinasi wisata dengan kunci komposit (rating, record_id)."""

    def __init__(self) -> None:
        self.root: BSTNode | None = None
        self.size: int = 0

    def insert_iterative(self, record: TourismRecord) -> None:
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

    def build_balanced(self, records: list[TourismRecord]) -> None:
        """Best Case: membangun Balanced BST dari data terurut (median-first, iteratif)."""
        sorted_recs = sorted(records, key=lambda r: (r.rating, r.record_id))
        n = len(sorted_recs)
        self.size = n
        if n == 0:
            self.root = None
            return

        mid = (n - 1) // 2
        self.root = BSTNode(sorted_recs[mid])
        # Stack: (parent_node, is_left, lo, hi)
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

    def build_dataset_order(self, records: list[TourismRecord]) -> None:
        """Average Case: menyisipkan data sesuai urutan asli dataset."""
        self.root = None
        self.size = 0
        for rec in records:
            self.insert_iterative(rec)

    def build_skewed(self, records: list[TourismRecord]) -> None:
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
    # PENCARIAN DESTINASI BERDASARKAN RENTANG RATING (BST PRUNING)
    # =========================================================================
    def search_rating_range_iterative(self, min_r: float, max_r: float) -> tuple[list[TourismRecord], int]:
        found: list[TourismRecord] = []
        visited = 0
        if self.root is None:
            return found, visited
        stack: list[BSTNode] = []
        curr: BSTNode | None = self.root
        while curr is not None or stack:
            while curr is not None:
                visited += 1
                if curr.rating >= min_r:
                    stack.append(curr)
                    curr = curr.left
                else:
                    curr = curr.right
            if not stack:
                break
            node = stack.pop()
            if min_r <= node.rating <= max_r:
                found.append(node.data)
            if node.rating <= max_r:
                curr = node.right
            else:
                curr = None
        return found, visited


def load_tourism_records() -> list[TourismRecord]:
    """
    Memuat 437 destinasi asli dari tourism_with_id.csv, dan memperluasnya hingga
    10.000 entri asli menggunakan tourism_rating.csv (join berdasarkan Place_Id).
    """
    places: dict[int, TourismRecord] = {}
    base_list: list[TourismRecord] = []

    with (DATA_DIR / "tourism_with_id.csv").open("r", encoding="utf-8-sig", newline="") as f:
        for row in csv.DictReader(f):
            pid = int(row["Place_Id"])
            rec = TourismRecord(
                record_id=pid,
                place_id=pid,
                name=row["Place_Name"].strip(),
                city=row["City"].strip(),
                category=row["Category"].strip(),
                rating=float(row["Rating"]),
            )
            places[pid] = rec
            base_list.append(rec)

    all_records = list(base_list)
    next_id = len(base_list) + 1
    with (DATA_DIR / "tourism_rating.csv").open("r", encoding="utf-8-sig", newline="") as f:
        for row in csv.DictReader(f):
            if len(all_records) >= 10000:
                break
            pid = int(row["Place_Id"])
            user_rating = float(row["Place_Ratings"])
            place = places.get(pid)
            if place is None:
                continue
            # Rating komposit antara rating destinasi & rating pengguna agar distribusi realistis
            blended_rating = round(place.rating * 0.7 + user_rating * 0.3, 2)
            all_records.append(
                TourismRecord(
                    record_id=next_id,
                    place_id=pid,
                    name=place.name,
                    city=place.city,
                    category=place.category,
                    rating=blended_rating,
                )
            )
            next_id += 1

    return all_records


def measure_fn(fn: Callable[[], tuple[list[int], int]], n: int) -> tuple[float, int, list[int]]:
    """Mengukur rata-rata running time (ms) dengan pengulangan adaptif presisi tinggi."""
    reps = 400 if n <= 20 else 150 if n <= 200 else 40 if n <= 1000 else 15 if n <= 5000 else 7
    # Warm-up 1 kali
    sample_res, max_stack = fn()
    start = time.perf_counter_ns()
    for _ in range(reps):
        fn()
    elapsed_ns = time.perf_counter_ns() - start
    avg_ms = (elapsed_ns / reps) / 1_000_000.0
    return avg_ms, max_stack, sample_res


def build_tree(records: list[TourismRecord], scenario: str) -> RatingBST:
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
    rows: list[dict[str, object]],
    title: str,
    subtitle: str,
    output_path: Path,
    series: list[tuple[str, str, str, str, list[tuple[int, float | None]]]],
) -> None:
    """
    Membuat grafik SVG vektor bersih & akurat untuk disisipkan ke dalam laporan.
    series: list of (label, color, dasharray, marker, [(n, ms_or_None), ...])
    """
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

    # Grid Y (5 ticks)
    for i in range(6):
        yv = (max_y / 5) * i
        yp = sy(yv)
        lines.append(f'<line class="grid" x1="{pad_l}" y1="{yp:.1f}" x2="{width - pad_r}" y2="{yp:.1f}" />')
        lines.append(f'<text class="tick" x="{pad_l - 10}" y="{yp + 4:.1f}" text-anchor="end">{yv:.2f}</text>')

    # Grid X (0, 2000, 4000, 6000, 8000, 10000)
    x_ticks = [0, 2000, 4000, 6000, 8000, 10000]
    for xv in x_ticks:
        xp = sx(xv)
        lines.append(f'<line class="grid" x1="{xp:.1f}" y1="{pad_t}" x2="{xp:.1f}" y2="{pad_t + plot_h}" />')
        lines.append(f'<text class="tick" x="{xp:.1f}" y="{pad_t + plot_h + 22}" text-anchor="middle">{xv:,}</text>')

    # Axes
    lines.append(f'<line class="axis" x1="{pad_l}" y1="{pad_t}" x2="{pad_l}" y2="{pad_t + plot_h}" />')
    lines.append(f'<line class="axis" x1="{pad_l}" y1="{pad_t + plot_h}" x2="{width - pad_r}" y2="{pad_t + plot_h}" />')

    # Axis labels
    lines.append(
        f'<text class="axis-label" x="{pad_l + plot_w / 2:.1f}" y="{height - 16}" text-anchor="middle">Ukuran Masukan (n = jumlah node destinasi dalam BST)</text>'
    )
    lines.append(
        f'<text class="axis-label" x="22" y="{pad_t + plot_h / 2:.1f}" text-anchor="middle" transform="rotate(-90 22 {pad_t + plot_h / 2:.1f})">Running Time Rata-rata (ms)</text>'
    )

    # Plot series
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

    # Legend box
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
    records = load_tourism_records()
    print(f"Loaded {len(records)} real tourism records for BST benchmark.")

    default_rec_limit = sys.getrecursionlimit()
    # Naikkan batas rekursi untuk pengukuran lengkap hingga n=10000 pada Skewed BST
    sys.setrecursionlimit(25000)

    results: list[dict[str, object]] = []

    for scenario in SCENARIOS:
        for n in INPUT_SIZES:
            subset = records[:n]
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

                # Cek apakah akan terkena RecursionError pada batas default Python (1000)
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

    # Uji percepatan pencarian rating pada 437 destinasi asli (BST Pruning vs Linear Scan)
    bst_437 = build_tree(records[:437], "balanced")
    found_high, visited_high = bst_437.search_rating_range_iterative(4.7, 5.0)
    search_summary = {
        "total_destinations": 437,
        "bst_height_balanced": bst_437.height(),
        "query_range": [4.7, 5.0],
        "matched_count": len(found_high),
        "bst_nodes_visited": visited_high,
        "linear_scan_nodes": 437,
        "visited_reduction_pct": round((1 - visited_high / 437) * 100, 1),
    }

    # Simpan CSV
    csv_path = RESULTS_DIR / "benchmark_results.csv"
    with csv_path.open("w", encoding="utf-8", newline="") as f:
        writer = csv.DictWriter(f, fieldnames=list(results[0].keys()))
        writer.writeheader()
        writer.writerows(results)

    # Simpan JSON
    json_path = RESULTS_DIR / "benchmark_results.json"
    json_path.write_text(
        json.dumps(
            {
                "python_version": sys.version.split()[0],
                "default_recursion_limit": default_rec_limit,
                "search_pruning_demo": search_summary,
                "results": results,
            },
            indent=2,
        ),
        encoding="utf-8",
    )

    # Generate 3 SVG Charts
    def get_pts(scenario: str, trav: str, field: str) -> list[tuple[int, float | None]]:
        return [
            (int(r["n"]), float(r[field]))
            for r in results
            if r["scenario"] == scenario and r["traversal"] == trav
        ]

    generate_svg_chart(
        results,
        "Perbandingan Running Time Inorder Traversal — Best Case (Balanced BST)",
        "Indonesia Tourism Dataset (n = 1 hingga 10.000) | Tinggi Pohon h = floor(log2 n) + 1 | Kompleksitas Waktu O(n)",
        RESULTS_DIR / "grafik_balanced_inorder.svg",
        [
            ("Inorder Iteratif — O(n)", "#0d5c63", "", "circle", get_pts("balanced", "inorder", "iterative_ms")),
            ("Inorder Rekursif — O(n)", "#d96b27", "6 4", "diamond", get_pts("balanced", "inorder", "recursive_ms")),
        ],
    )

    generate_svg_chart(
        results,
        "Perbandingan Running Time Inorder Traversal — Worst Case (Skewed BST)",
        "Data Terurut Turun (h = n) | Kedua stack O(n), namun Rekursif Stack Overflow pada batas default (n >= 1.000)",
        RESULTS_DIR / "grafik_skewed_inorder.svg",
        [
            ("Inorder Iteratif (Heap Stack) — O(n)", "#0d5c63", "", "circle", get_pts("skewed", "inorder", "iterative_ms")),
            ("Inorder Rekursif (Call Stack) — O(n)", "#d96b27", "6 4", "diamond", get_pts("skewed", "inorder", "recursive_ms")),
        ],
    )

    generate_svg_chart(
        results,
        "Perbandingan Tiga Jenis Traversal (Preorder, Inorder, Postorder) — Balanced BST",
        "Seluruh varian traversal iteratif dan rekursif menunjukkan pertumbuhan linear O(n)",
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

    # Cetak ringkasan tabel Inorder Balanced & Skewed
    print("\n=== RINGKASAN BENCHMARK INORDER (BALANCED BST - BEST CASE) ===")
    print(f"{'n':>6} | {'h':>5} | {'Iteratif (ms)':>13} | {'Rekursif (ms)':>13} | {'Rasio R/I':>9} | {'Stack(I/R)':>11}")
    for r in results:
        if r["scenario"] == "balanced" and r["traversal"] == "inorder":
            print(
                f"{r['n']:>6} | {r['tree_height']:>5} | {r['iterative_ms']:>13.5f} | "
                f"{r['recursive_ms']:>13.5f} | {r['ratio_rec_over_iter']:>8.2f}x | "
                f"{r['iterative_max_stack']:>4}/{r['recursive_max_depth']:<4}"
            )

    print("\n=== RINGKASAN BENCHMARK INORDER (SKEWED BST - WORST CASE) ===")
    print(f"{'n':>6} | {'h':>5} | {'Iteratif (ms)':>13} | {'Rekursif (ms)':>13} | {'Rasio R/I':>9} | {'Default Limit?':>14}")
    for r in results:
        if r["scenario"] == "skewed" and r["traversal"] == "inorder":
            flag = "OVERFLOW (>1000)" if r["exceeds_python_default_limit"] else "Aman"
            print(
                f"{r['n']:>6} | {r['tree_height']:>5} | {r['iterative_ms']:>13.5f} | "
                f"{r['recursive_ms']:>13.5f} | {r['ratio_rec_over_iter']:>8.2f}x | {flag:>14}"
            )

    print("\n=== DEMO PERCEPATAN PENCARIAN RATING BST (437 Destinasi) ===")
    print(json.dumps(search_summary, indent=2))
    print(f"\nSaved CSV, JSON, and 3 SVG charts to {RESULTS_DIR}")


if __name__ == "__main__":
    main()
