"""
Menghasilkan dokumen Microsoft Word (.docx) untuk Bagian 5 (Grafik & Tabel
Perbandingan Running Time) dan Bagian 6 (Analisis Perbandingan Kedua Algoritma)
Tugas Besar Analisis Kompleksitas Algoritma berbasis data aktual benchmark_results.csv.
"""

from __future__ import annotations

import csv
from pathlib import Path

import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt

from docx import Document
from docx.enum.table import WD_ALIGN_VERTICAL, WD_TABLE_ALIGNMENT
from docx.enum.text import WD_ALIGN_PARAGRAPH
from docx.oxml import OxmlElement, parse_xml
from docx.oxml.ns import nsdecls, qn
from docx.shared import Cm, Inches, Pt, RGBColor

ROOT = Path(__file__).resolve().parent.parent
BENCH_CSV = ROOT / "benchmark" / "results" / "benchmark_results.csv"
IMG_DIR = ROOT / "benchmark" / "results"
CHART_TIME_PNG = IMG_DIR / "laporan_chart_running_time.png"
CHART_STACK_PNG = IMG_DIR / "docx_chart_stack_depth.png"
OUT_DOCX = ROOT / "Bagian_5_dan_6_Grafik_dan_Analisis_AKA_BST.docx"

# Palet warna konsisten dengan laporan & aplikasi web
HEX_PRIMARY = "0D5C63"
HEX_ACCENT = "D96B27"
HEX_BG_TINT = "EEF5F5"
HEX_BG_WARM = "FDF3EB"
HEX_BORDER = "D5DADF"
HEX_ROW_ALT = "F8FAF9"

RGB_PRIMARY = RGBColor(0x0D, 0x5C, 0x63)
RGB_ACCENT = RGBColor(0xD9, 0x6B, 0x27)
RGB_DARK = RGBColor(0x15, 0x22, 0x29)
RGB_MUTED = RGBColor(0x52, 0x62, 0x6C)
RGB_DANGER = RGBColor(0xB9, 0x1C, 0x1C)


def set_cell_shading(cell, fill_hex: str) -> None:
    shading = parse_xml(f'<w:shd {nsdecls("w")} w:fill="{fill_hex}"/>')
    cell._tc.get_or_add_tcPr().append(shading)


def set_cell_margins(cell, top=75, bottom=75, left=105, right=105) -> None:
    tcPr = cell._tc.get_or_add_tcPr()
    tcMar = OxmlElement("w:tcMar")
    for m, val in [("top", top), ("bottom", bottom), ("left", left), ("right", right)]:
        node = OxmlElement(f"w:{m}")
        node.set(qn("w:w"), str(val))
        node.set(qn("w:type"), "dxa")
        tcMar.append(node)
    tcPr.append(tcMar)


def set_table_borders(table, color_hex: str = HEX_BORDER) -> None:
    tblPr = table._tbl.tblPr
    borders = parse_xml(
        f'<w:tblBorders {nsdecls("w")}>'
        f'  <w:top w:val="single" w:sz="6" w:space="0" w:color="{color_hex}"/>'
        f'  <w:bottom w:val="single" w:sz="8" w:space="0" w:color="{HEX_PRIMARY}"/>'
        f'  <w:insideH w:val="single" w:sz="4" w:space="0" w:color="{color_hex}"/>'
        f'  <w:left w:val="none"/>'
        f'  <w:right w:val="none"/>'
        f'  <w:insideV w:val="none"/>'
        f"</w:tblBorders>"
    )
    tblPr.append(borders)


def add_page_number_footer(section) -> None:
    footer = section.footer
    p = footer.paragraphs[0]
    p.alignment = WD_ALIGN_PARAGRAPH.RIGHT
    run_left = p.add_run(
        "Laporan Tugas Besar AKA — Bagian 5 & 6 (BST Traversal tourism_rating.csv)   |   Halaman "
    )
    run_left.font.name = "Segoe UI"
    run_left.font.size = Pt(8.5)
    run_left.font.color.rgb = RGB_MUTED
    fld = parse_xml(f'<w:fldSimple {nsdecls("w")} w:instr="PAGE"/>')
    p._p.append(fld)


def add_heading_styled(doc: Document, text: str, level: int = 1):
    p = doc.add_paragraph()
    if level == 1:
        p.paragraph_format.space_before = Pt(14)
        p.paragraph_format.space_after = Pt(6)
        p.paragraph_format.keep_with_next = True
        run = p.add_run(text)
        run.font.name = "Segoe UI"
        run.font.size = Pt(14.5)
        run.font.bold = True
        run.font.color.rgb = RGB_PRIMARY
        pBdr = parse_xml(
            f'<w:pBdr {nsdecls("w")}>'
            f'  <w:bottom w:val="single" w:sz="10" w:space="4" w:color="{HEX_ACCENT}"/>'
            f"</w:pBdr>"
        )
        p._p.get_or_add_pPr().append(pBdr)
    elif level == 2:
        p.paragraph_format.space_before = Pt(11)
        p.paragraph_format.space_after = Pt(4)
        p.paragraph_format.keep_with_next = True
        run = p.add_run(text)
        run.font.name = "Segoe UI"
        run.font.size = Pt(11.5)
        run.font.bold = True
        run.font.color.rgb = RGB_DARK
    else:
        p.paragraph_format.space_before = Pt(8)
        p.paragraph_format.space_after = Pt(3)
        p.paragraph_format.keep_with_next = True
        run = p.add_run(text)
        run.font.name = "Segoe UI"
        run.font.size = Pt(10.5)
        run.font.bold = True
        run.font.color.rgb = RGB_PRIMARY
    return p


def add_rich_paragraph(
    doc: Document,
    segments: list[tuple[str, bool, bool, RGBColor | None]],
    space_after: float = 5,
    left_indent_cm: float = 0.0,
    bullet: bool = False,
):
    p = doc.add_paragraph(style="List Bullet" if bullet else None)
    p.paragraph_format.space_before = Pt(0)
    p.paragraph_format.space_after = Pt(space_after)
    p.paragraph_format.line_spacing = 1.15
    if left_indent_cm > 0 and not bullet:
        p.paragraph_format.left_indent = Cm(left_indent_cm)
    for text, bold, italic, color in segments:
        r = p.add_run(text)
        r.font.name = "Segoe UI"
        r.font.size = Pt(10)
        r.bold = bold
        r.italic = italic
        r.font.color.rgb = color if color is not None else RGB_DARK
    return p


def add_callout(doc: Document, title: str, body: str, fill_hex: str = HEX_BG_TINT, border_hex: str = HEX_PRIMARY):
    tbl = doc.add_table(rows=1, cols=1)
    tbl.alignment = WD_TABLE_ALIGNMENT.CENTER
    cell = tbl.cell(0, 0)
    set_cell_shading(cell, fill_hex)
    set_cell_margins(cell, top=110, bottom=110, left=160, right=140)
    tcPr = cell._tc.get_or_add_tcPr()
    borders = parse_xml(
        f'<w:tcBorders {nsdecls("w")}>'
        f'  <w:left w:val="single" w:sz="24" w:space="0" w:color="{border_hex}"/>'
        f'  <w:top w:val="none"/><w:right w:val="none"/><w:bottom w:val="none"/>'
        f"</w:tcBorders>"
    )
    tcPr.append(borders)
    p = cell.paragraphs[0]
    p.paragraph_format.space_before = Pt(0)
    p.paragraph_format.space_after = Pt(2)
    r_title = p.add_run(title + "\n")
    r_title.font.name = "Segoe UI"
    r_title.font.size = Pt(9.8)
    r_title.bold = True
    r_title.font.color.rgb = RGB_PRIMARY if border_hex == HEX_PRIMARY else RGB_ACCENT
    r_body = p.add_run(body)
    r_body.font.name = "Segoe UI"
    r_body.font.size = Pt(9.5)
    r_body.font.color.rgb = RGB_DARK

    sp = doc.add_paragraph()
    sp.paragraph_format.space_before = Pt(0)
    sp.paragraph_format.space_after = Pt(4)


def add_styled_table(
    doc: Document,
    headers: list[str],
    rows: list[list[str]],
    alignments: list[WD_ALIGN_PARAGRAPH],
    col_widths_cm: list[float],
    font_size: float = 8.8,
):
    tbl = doc.add_table(rows=1 + len(rows), cols=len(headers))
    tbl.alignment = WD_TABLE_ALIGNMENT.CENTER
    tbl.autofit = False
    set_table_borders(tbl)

    # Header row
    hdr_row = tbl.rows[0]
    trPr = hdr_row._tr.get_or_add_trPr()
    trPr.append(parse_xml(f'<w:tblHeader {nsdecls("w")}/>'))
    for idx, text in enumerate(headers):
        cell = hdr_row.cells[idx]
        cell.width = Cm(col_widths_cm[idx])
        cell.vertical_alignment = WD_ALIGN_VERTICAL.CENTER
        set_cell_shading(cell, HEX_PRIMARY)
        set_cell_margins(cell, top=80, bottom=80, left=80, right=80)
        p = cell.paragraphs[0]
        p.alignment = alignments[idx]
        p.paragraph_format.space_before = Pt(0)
        p.paragraph_format.space_after = Pt(0)
        r = p.add_run(text)
        r.font.name = "Segoe UI"
        r.font.size = Pt(font_size)
        r.bold = True
        r.font.color.rgb = RGBColor(0xFF, 0xFF, 0xFF)

    # Data rows
    for r_idx, row_vals in enumerate(rows):
        row = tbl.rows[r_idx + 1]
        bg = HEX_ROW_ALT if r_idx % 2 == 1 else "FFFFFF"
        for c_idx, val in enumerate(row_vals):
            cell = row.cells[c_idx]
            cell.width = Cm(col_widths_cm[c_idx])
            cell.vertical_alignment = WD_ALIGN_VERTICAL.CENTER
            set_cell_shading(cell, bg)
            set_cell_margins(cell, top=60, bottom=60, left=80, right=80)
            p = cell.paragraphs[0]
            p.alignment = alignments[c_idx]
            p.paragraph_format.space_before = Pt(0)
            p.paragraph_format.space_after = Pt(0)
            r = p.add_run(val)
            r.font.name = "Segoe UI"
            r.font.size = Pt(font_size)
            if "Overflow" in val:
                r.bold = True
                r.font.color.rgb = RGB_DANGER
            else:
                r.font.color.rgb = RGB_DARK

    sp = doc.add_paragraph()
    sp.paragraph_format.space_before = Pt(0)
    sp.paragraph_format.space_after = Pt(4)
    return tbl


def generate_clean_running_time_chart() -> None:
    """Membuat grafik perbandingan running time bersih tanpa label bertumpuk."""
    data: dict[str, list[dict]] = {"balanced": [], "dataset": [], "skewed": []}
    with BENCH_CSV.open("r", encoding="utf-8") as f:
        for row in csv.DictReader(f):
            if row["traversal"] == "inorder" and row["scenario"] in data:
                data[row["scenario"]].append(
                    {
                        "n": int(row["n"]),
                        "iter": float(row["iterative_ms"]),
                        "rec": float(row["recursive_ms"]),
                    }
                )

    fig, axes = plt.subplots(1, 3, figsize=(13.5, 4.4), dpi=220)
    specs = [
        ("balanced", "Best Case: Balanced BST\n(h = 14 pada n = 10.000)", None, None),
        ("dataset", "Average Case: Urutan CSV Asli\n(h = 2.109 pada n = 10.000)", 5000, "h > 1.000\n(Overflow!)"),
        ("skewed", "Worst Case: Skewed BST\n(h = 10.000 pada n = 10.000)", 1000, "Batas Default\nPython (1.000)\nRecursionError!"),
    ]

    for ax, (key, title, vline_x, vline_label) in zip(axes, specs):
        pts = sorted(data[key], key=lambda d: d["n"])
        xs = [p["n"] for p in pts]
        yi = [p["iter"] for p in pts]
        yr = [p["rec"] for p in pts]

        ax.plot(xs, yi, "-o", color="#0D5C63", linewidth=2.2, markersize=5, label="Iteratif O(n)")
        ax.plot(xs, yr, "--D", color="#D96B27", linewidth=2.2, markersize=5, label="Rekursif O(n)")

        if vline_x is not None:
            ax.axvline(vline_x, color="#B91C1C", linestyle=":", linewidth=1.6)
            ymax = max(yr)
            if key == "skewed":
                # Letakkan anotasi di sebelah kanan garis, di bawah legend agar tidak bertumpuk
                ax.text(
                    vline_x + 350,
                    ymax * 0.62,
                    vline_label,
                    color="#B91C1C",
                    fontsize=8.5,
                    fontweight="bold",
                    va="center",
                    bbox=dict(boxstyle="round,pad=0.25", facecolor="#FEF2F2", edgecolor="#FECACA", alpha=0.92),
                )
            else:
                ax.text(
                    vline_x + 250,
                    ymax * 0.78,
                    vline_label,
                    color="#B91C1C",
                    fontsize=8.5,
                    fontweight="bold",
                    va="center",
                    bbox=dict(boxstyle="round,pad=0.25", facecolor="#FEF2F2", edgecolor="#FECACA", alpha=0.92),
                )

        ax.set_title(title, fontsize=10.5, fontweight="bold", color="#152229", pad=10)
        ax.set_xlabel("Ukuran Input (n)", fontsize=9.5, color="#33414A")
        if ax is axes[0]:
            ax.set_ylabel("Running Time Rata-rata (ms)", fontsize=9.5, color="#33414A")
        ax.grid(True, linestyle=":", alpha=0.55, color="#CBD5E1")
        ax.spines["top"].set_visible(False)
        ax.spines["right"].set_visible(False)
        ax.legend(loc="upper left", frameon=True, fontsize=8.5, facecolor="white", framealpha=0.95)

    fig.suptitle(
        "Perbandingan Running Time Inorder Traversal (Iteratif vs Rekursif) — tourism_rating.csv",
        fontsize=12.5,
        fontweight="bold",
        color="#0D5C63",
        y=0.99,
    )
    plt.tight_layout(rect=[0, 0, 1, 0.94])
    fig.savefig(CHART_TIME_PNG, dpi=220, bbox_inches="tight")
    plt.close(fig)


def build_docx() -> None:
    generate_clean_running_time_chart()

    doc = Document()

    # Pengaturan margin halaman A4
    section = doc.sections[0]
    section.page_width = Cm(21.0)
    section.page_height = Cm(29.7)
    section.top_margin = Cm(2.0)
    section.bottom_margin = Cm(2.0)
    section.left_margin = Cm(2.0)
    section.right_margin = Cm(2.0)
    add_page_number_footer(section)

    # Banner Judul Dokumen
    banner = doc.add_table(rows=1, cols=1)
    banner.alignment = WD_TABLE_ALIGNMENT.CENTER
    bcell = banner.cell(0, 0)
    set_cell_shading(bcell, HEX_PRIMARY)
    set_cell_margins(bcell, top=160, bottom=160, left=200, right=200)
    bp = bcell.paragraphs[0]
    bp.paragraph_format.space_before = Pt(0)
    bp.paragraph_format.space_after = Pt(4)
    r1 = bp.add_run("LAPORAN TUGAS BESAR ANALISIS KOMPLEKSITAS ALGORITMA\n")
    r1.font.name = "Segoe UI"
    r1.font.size = Pt(9.5)
    r1.bold = True
    r1.font.color.rgb = RGBColor(0xD5, 0xEC, 0xEE)
    r2 = bp.add_run("Bagian 5 & Bagian 6: Grafik Perbandingan Running Time dan Analisis Perbandingan Algoritma\n")
    r2.font.name = "Segoe UI"
    r2.font.size = Pt(14)
    r2.bold = True
    r2.font.color.rgb = RGBColor(0xFF, 0xFF, 0xFF)
    r3 = bp.add_run(
        "Traversal Pohon Biner (Iteratif vs Rekursif) pada Binary Search Tree (BST) Rating Destinasi Pariwisata Indonesia (tourism_rating.csv)"
    )
    r3.font.name = "Segoe UI"
    r3.font.size = Pt(9.5)
    r3.italic = True
    r3.font.color.rgb = RGBColor(0xE8, 0xF4, 0xF5)

    # =========================================================================
    # BAGIAN 5
    # =========================================================================
    add_heading_styled(doc, "5. Grafik dan Tabel Perbandingan Running Time", level=1)

    add_rich_paragraph(
        doc,
        [
            ("Pengujian dijalankan pada 11 ukuran masukan (", False, False, None),
            ("n = 1 hingga n = 10.000", True, False, None),
            (") menggunakan dataset asli ", False, False, None),
            ("tourism_rating.csv", False, True, None),
            (" melalui ", False, False, None),
            ("benchmark/bst_benchmark.py", False, True, None),
            (" (timer presisi tinggi ", False, False, None),
            ("perf_counter_ns()", False, True, None),
            (") dan diverifikasi secara ", False, False, None),
            ("real-time", False, True, None),
            (" pada aplikasi web. Seluruh urutan keluaran traversal iteratif dan rekursif terverifikasi ", False, False, None),
            ("100% identik", True, False, RGB_PRIMARY),
            (".", False, False, None),
        ],
    )

    # Tabel A: Balanced BST
    add_heading_styled(doc, "5.1 Tabel Hasil Pengukuran Inorder — Best Case (Balanced BST)", level=2)

    headers_a = [
        "Input Size (n)",
        "Tinggi (h)",
        "Iteratif (ms)",
        "Rekursif (ms)",
        "Rasio R / I",
        "Max Stack\n(Iter / Rek)",
        "Keterangan",
    ]
    rows_a = [
        ["1", "1", "0,00036", "0,00081", "2,23×", "1 / 1", "Aman"],
        ["10", "4", "0,00222", "0,00298", "1,34×", "3 / 4", "Aman"],
        ["20", "5", "0,00369", "0,00466", "1,26×", "4 / 5", "Aman"],
        ["50", "6", "0,00818", "0,01006", "1,23×", "5 / 6", "Aman"],
        ["100", "7", "0,02125", "0,02006", "0,94×", "6 / 7", "Fluktuasi tipis di skala µs"],
        ["200", "8", "0,03438", "0,03665", "1,07×", "7 / 8", "Aman"],
        ["437", "9", "0,06481", "0,07222", "1,11×", "8 / 9", "Jumlah destinasi (Place_Id) unik"],
        ["1.000", "10", "0,17182", "0,17499", "1,02×", "9 / 10", "Aman"],
        ["2.000", "11", "0,27014", "0,46793", "1,73×", "10 / 11", "Iteratif mulai unggul jelas"],
        ["5.000", "13", "0,71291", "0,96940", "1,36×", "12 / 13", "Aman"],
        ["10.000", "14", "1,39213", "1,87144", "1,34×", "13 / 14", "Iteratif lebih cepat 1,34×"],
    ]
    add_styled_table(
        doc,
        headers_a,
        rows_a,
        [
            WD_ALIGN_PARAGRAPH.RIGHT,
            WD_ALIGN_PARAGRAPH.RIGHT,
            WD_ALIGN_PARAGRAPH.RIGHT,
            WD_ALIGN_PARAGRAPH.RIGHT,
            WD_ALIGN_PARAGRAPH.CENTER,
            WD_ALIGN_PARAGRAPH.CENTER,
            WD_ALIGN_PARAGRAPH.LEFT,
        ],
        [2.0, 1.5, 2.1, 2.1, 1.7, 2.3, 5.3],
    )

    # Tabel B: Average Case & Worst Case
    add_heading_styled(
        doc,
        "5.2 Tabel Hasil Pengukuran Inorder — Average Case (Urutan Asli CSV) & Worst Case (Skewed BST 5 → 1)",
        level=2,
    )

    headers_b = [
        "Input\n(n)",
        "Avg:\nh",
        "Avg Iter\n(ms)",
        "Avg Rek\n(ms)",
        "Skewed:\nh",
        "Skewed\nIter (ms)",
        "Skewed\nRek (ms)*",
        "Status Rekursif\n(Limit Python 1.000)",
    ]
    rows_b = [
        ["1", "1", "0,00035", "0,00451", "1", "0,00034", "0,00475", "Aman"],
        ["10", "5", "0,00215", "0,00270", "10", "0,00173", "0,00268", "Aman"],
        ["50", "17", "0,00881", "0,01232", "50", "0,00717", "0,00930", "Aman"],
        ["100", "31", "0,01779", "0,01872", "100", "0,01948", "0,02019", "Aman"],
        ["200", "56", "0,03669", "0,04088", "200", "0,03264", "0,05286", "Aman"],
        ["437", "122", "0,08003", "0,10363", "437", "0,06468", "0,17695", "Aman"],
        ["1.000", "270", "0,22864", "0,31753", "1.000", "0,15345", "0,39404", "Overflow pada Skewed"],
        ["2.000", "500", "0,32457", "0,69248", "2.000", "0,30761", "0,85061", "Overflow pada Skewed"],
        ["5.000", "1.123", "1,00899", "2,03829", "5.000", "0,87111", "2,03889", "Overflow pada Avg & Skewed"],
        ["10.000", "2.109", "1,78447", "3,74846", "10.000", "1,73511", "3,95990", "Overflow pada Avg & Skewed"],
    ]
    add_styled_table(
        doc,
        headers_b,
        rows_b,
        [
            WD_ALIGN_PARAGRAPH.RIGHT,
            WD_ALIGN_PARAGRAPH.RIGHT,
            WD_ALIGN_PARAGRAPH.RIGHT,
            WD_ALIGN_PARAGRAPH.RIGHT,
            WD_ALIGN_PARAGRAPH.RIGHT,
            WD_ALIGN_PARAGRAPH.RIGHT,
            WD_ALIGN_PARAGRAPH.RIGHT,
            WD_ALIGN_PARAGRAPH.LEFT,
        ],
        [1.4, 1.3, 1.8, 1.8, 1.5, 1.9, 1.9, 5.4],
        font_size=8.4,
    )

    add_rich_paragraph(
        doc,
        [
            ("*Catatan: ", True, True, RGB_MUTED),
            (
                "Pengukuran rekursif untuk kedalaman pohon h ≥ 1.000 dilakukan dengan menaikkan sys.setrecursionlimit(25000) secara manual agar kurva asimtotik penuh hingga n = 10.000 tetap dapat diamati.",
                False,
                True,
                RGB_MUTED,
            ),
        ],
        space_after=8,
    )

    # Grafik
    add_heading_styled(doc, "5.3 Grafik Perbandingan Running Time dan Penggunaan Memori Stack", level=2)

    p_img1 = doc.add_paragraph()
    p_img1.alignment = WD_ALIGN_PARAGRAPH.CENTER
    p_img1.paragraph_format.space_before = Pt(4)
    p_img1.paragraph_format.space_after = Pt(2)
    p_img1.add_run().add_picture(str(CHART_TIME_PNG), width=Inches(6.6))

    p_cap1 = doc.add_paragraph()
    p_cap1.alignment = WD_ALIGN_PARAGRAPH.CENTER
    p_cap1.paragraph_format.space_after = Pt(8)
    rc1 = p_cap1.add_run(
        "Gambar 5.1 Grafik Perbandingan Running Time Inorder Traversal (Iteratif vs Rekursif) pada Best Case, Average Case, dan Worst Case (n = 1 s.d. 10.000)."
    )
    rc1.font.name = "Segoe UI"
    rc1.font.size = Pt(8.8)
    rc1.italic = True
    rc1.font.color.rgb = RGB_MUTED

    if CHART_STACK_PNG.exists():
        p_img2 = doc.add_paragraph()
        p_img2.alignment = WD_ALIGN_PARAGRAPH.CENTER
        p_img2.paragraph_format.space_before = Pt(4)
        p_img2.paragraph_format.space_after = Pt(2)
        p_img2.add_run().add_picture(str(CHART_STACK_PNG), width=Inches(6.3))

        p_cap2 = doc.add_paragraph()
        p_cap2.alignment = WD_ALIGN_PARAGRAPH.CENTER
        p_cap2.paragraph_format.space_after = Pt(8)
        rc2 = p_cap2.add_run(
            "Gambar 5.2 Perbandingan Kedalaman Stack Maksimum (Space Complexity O(h)) pada n = 10.000 terhadap Batas Default Call Stack Python (1.000 frame)."
        )
        rc2.font.name = "Segoe UI"
        rc2.font.size = Pt(8.8)
        rc2.italic = True
        rc2.font.color.rgb = RGB_MUTED

    # =========================================================================
    # BAGIAN 6
    # =========================================================================
    add_heading_styled(doc, "6. Analisis Perbandingan Kedua Algoritma", level=1)

    # 6.1
    add_heading_styled(doc, "6.1 Perbandingan Umum (Pertumbuhan Linear O(n) dan Konsistensi Kecepatan)", level=2)
    add_rich_paragraph(
        doc,
        [
            ("Pertumbuhan Linear Θ(n): ", True, False, RGB_PRIMARY),
            (
                "Baik algoritma iteratif maupun rekursif menunjukkan tren pertumbuhan waktu eksekusi yang linear terhadap ukuran masukan n, sesuai dengan kompleksitas waktu asimtotik O(n). Pada Balanced BST Inorder, peningkatan jumlah node sebesar 10× dari n = 1.000 ke n = 10.000 menaikkan waktu eksekusi iteratif dari ",
                False,
                False,
                None,
            ),
            ("0,17182 ms menjadi 1,39213 ms (≈ 8,1×)", True, False, None),
            (", dan rekursif dari ", False, False, None),
            ("0,17499 ms menjadi 1,87144 ms (≈ 10,7×)", True, False, None),
            (".", False, False, None),
        ],
        bullet=True,
    )
    add_rich_paragraph(
        doc,
        [
            ("Konsistensi Kecepatan: ", True, False, RGB_PRIMARY),
            ("Secara keseluruhan, ", False, False, None),
            ("algoritma iteratif konsisten lebih cepat", True, False, None),
            (
                " pada hampir semua skenario dengan keunggulan 1,34× hingga 3,19× pada n = 10.000 (misalnya Inorder Balanced 1,39 ms vs 1,87 ms; Inorder Skewed 1,74 ms vs 3,96 ms; dan Preorder Skewed 1,36 ms vs 4,33 ms).",
                False,
                False,
                None,
            ),
        ],
        bullet=True,
    )
    add_rich_paragraph(
        doc,
        [
            ("Pengecualian Khusus (Postorder pada Balanced BST): ", True, False, RGB_PRIMARY),
            (
                "Pada Balanced BST (h = 14, n = 10.000), Postorder Rekursif (2,1575 ms) sedikit lebih cepat dibanding Postorder Iteratif 1-stack (2,7906 ms, rasio 0,77×). Namun begitu pohon menjadi miring (Skewed BST, h = 10.000), Postorder Iteratif kembali unggul ",
                False,
                False,
                None,
            ),
            ("1,81× lebih cepat", True, False, None),
            (" (2,2090 ms vs 4,0028 ms).", False, False, None),
        ],
        bullet=True,
    )

    # 6.2
    add_heading_styled(doc, "6.2 Penyebab Perbedaan (Overhead Pemanggilan Fungsi vs Explicit Stack)", level=2)
    add_rich_paragraph(
        doc,
        [
            ("Overhead Rekursif: ", True, False, RGB_ACCENT),
            (
                "Setiap kunjungan node pada versi rekursif menimbulkan pemanggilan fungsi baru yang harus mengalokasikan dan membebaskan activation frame (menyimpan alamat kembali, parameter, dan variabel lokal) pada call stack. Biaya konstan per node inilah yang membuat kurva rekursif lebih curam meskipun kelas asimtotiknya sama-sama Θ(n).",
                False,
                False,
                None,
            ),
        ],
        bullet=True,
    )
    add_rich_paragraph(
        doc,
        [
            ("Efisiensi Iteratif: ", True, False, RGB_PRIMARY),
            (
                "Versi iteratif hanya menggunakan perulangan while dengan struktur explicit stack (array/list di memori heap) yang melakukan operasi push dan pop sederhana tanpa alokasi frame fungsi.",
                False,
                False,
                None,
            ),
        ],
        bullet=True,
    )
    add_rich_paragraph(
        doc,
        [
            ("Alasan Postorder Iteratif Lebih Lambat di Pohon Seimbang: ", True, False, RGB_DARK),
            (
                "Implementasi Postorder Iteratif 1-stack membutuhkan operasi peek pada elemen puncak stack serta pengecekan pointer lastVisited di setiap iterasi. Saat pohon dangkal (h = 14), biaya logika tambahan ini sedikit lebih besar daripada overhead rekursi; tetapi saat kedalaman pohon membesar, biaya call stack rekursi mendominasi sehingga iteratif jauh lebih cepat.",
                False,
                False,
                None,
            ),
        ],
        bullet=True,
    )

    # 6.3
    add_heading_styled(doc, "6.3 Pengaruh Bentuk Pohon (Balanced vs Urutan Asli CSV vs Skewed)", level=2)
    add_rich_paragraph(
        doc,
        [
            ("Best Case (Balanced BST, h = ⌊log₂ n⌋ + 1): ", True, False, RGB_PRIMARY),
            (
                "Untuk n = 10.000, tinggi pohon hanya h = 14. Kedua algoritma berjalan aman dengan kebutuhan ruang sangat kecil (O(log n): 13–14 frame).",
                False,
                False,
                None,
            ),
        ],
        bullet=True,
    )
    add_rich_paragraph(
        doc,
        [
            ("Average Case (Urutan Asli tourism_rating.csv): ", True, False, RGB_ACCENT),
            (
                "Meskipun data tidak diurutkan secara eksplisit, Place_Ratings hanya memiliki 5 nilai diskrit (1–5) sementara record_id naik monoton (1..10.000). Akibatnya, penyisipan langsung membentuk 5 rantai panjang ke kanan dengan tinggi pohon mencapai ",
                False,
                False,
                None,
            ),
            ("h = 1.123 pada n = 5.000 dan h = 2.109 pada n = 10.000", True, False, None),
            (". Dampaknya, versi rekursif sudah mengalami ", False, False, None),
            ("RecursionError pada batas default Python (1.000)", True, False, RGB_DANGER),
            (
                " mulai n = 5.000, sedangkan versi iteratif Inorder hanya memakai max_stack = 3 dan berjalan 2,10× lebih cepat.",
                False,
                False,
                None,
            ),
        ],
        bullet=True,
    )
    add_rich_paragraph(
        doc,
        [
            ("Worst Case (Skewed BST, Rating Terurut 5 → 1, h = n): ", True, False, RGB_DANGER),
            (
                "Pohon terdegenerasi menjadi rantai linear dengan kedalaman h = n. Rekursif langsung gagal (Call Stack Overflow / RecursionError) mulai n = 1.000 di Python default dan pada n = 10.000 di engine JavaScript browser (V8). Sebaliknya, ",
                False,
                False,
                None,
            ),
            ("algoritma iteratif tetap stabil tanpa error", True, False, RGB_PRIMARY),
            (" di seluruh ukuran masukan karena explicit stack dialokasikan di memori heap.", False, False, None),
        ],
        bullet=True,
    )

    # 6.4
    add_heading_styled(doc, "6.4 Hubungan dengan Tujuan Topik (Struktur BST untuk Pencarian Rating)", level=2)
    add_rich_paragraph(
        doc,
        [
            ("Kesesuaian dengan Teori O(h): ", True, False, RGB_PRIMARY),
            (
                "Penyusunan data destinasi wisata ke dalam BST berdasarkan kunci komposit (Rating, Record_Id) memungkinkan pencarian rentang rating memanfaatkan sifat pemangkasan cabang (BST Pruning) dengan kompleksitas O(h + k), bukan pemindaian linear O(n).",
                False,
                False,
                None,
            ),
        ],
        bullet=True,
    )
    add_rich_paragraph(
        doc,
        [
            ("Bukti Empiris pada Dataset Pariwisata: ", True, False, RGB_PRIMARY),
            (
                "Pada 437 destinasi wisata unik (Place_Id) yang diagregasi rata-rata ratingnya ke dalam Balanced BST (h = 9), pencarian destinasi ber-rating tinggi (3,5 – 5,0) menemukan seluruh ",
                False,
                False,
                None,
            ),
            ("37 destinasi hanya dengan memeriksa 43 dari 437 node — menghemat 90,2%", True, False, None),
            (" pemeriksaan dibandingkan pencarian linear.", False, False, None),
        ],
        bullet=True,
    )
    add_rich_paragraph(
        doc,
        [
            ("Peran Traversal & Rekomendasi: ", True, False, RGB_PRIMARY),
            (
                "Setelah BST terbentuk, Inorder Traversal menghasilkan seluruh destinasi secara terurut berdasarkan rating tanpa algoritma sorting tambahan; Preorder mendukung serialisasi/kloning struktur indeks; dan Postorder mendukung agregasi statistik bottom-up. Dengan hasil pengujian ini, ",
                False,
                False,
                None,
            ),
            ("traversal iteratif terbukti paling andal", True, False, None),
            (
                " untuk diterapkan pada sistem rating pariwisata berskala besar, sedangkan rekursif hanya aman jika dipasangkan dengan pohon seimbang otomatis (AVL atau Red-Black Tree).",
                False,
                False,
                None,
            ),
        ],
        bullet=True,
    )

    # 6.5
    add_heading_styled(doc, "6.5 Keterbatasan Pengujian", level=2)

    add_callout(
        doc,
        "Klarifikasi Skala Dataset Asli (tourism_rating.csv)",
        "Seluruh pengujian n = 1 hingga n = 10.000 menggunakan 100% data asli dari berkas tourism_rating.csv (bukan data sintetis). Angka ~400 pada statistik dataset merujuk pada jumlah destinasi wisata unik, yaitu 437 Place_Id yang dinilai oleh 300 wisatawan.",
        fill_hex=HEX_BG_WARM,
        border_hex=HEX_ACCENT,
    )

    add_rich_paragraph(
        doc,
        [
            ("1. Karakteristik Distribusi Dataset: ", True, False, None),
            (
                "Dataset asli tourism_rating.csv terdiri dari 10.000 baris penilaian dari 300 wisatawan terhadap 437 destinasi wisata unik (Place_Id) dengan nilai rating bilangan bulat diskrit 1–5. Banyaknya nilai duplikat mengharuskan penggunaan kunci komposit (Rating, Record_Id) dan menyebabkan BST standar mudah miring jika dimasukkan secara berurutan tanpa penyeimbang.",
                False,
                False,
                None,
            ),
        ],
    )
    add_rich_paragraph(
        doc,
        [
            ("2. Fluktuasi Pengukuran pada Input Kecil: ", True, False, None),
            (
                "Pada n ≤ 100, waktu eksekusi berada pada orde mikrodetik (0,0003–0,02 ms) sehingga rentan terhadap noise penjadwalan CPU, cache, dan garbage collector runtime (terlihat misalnya pada n = 100 Balanced BST di mana selisih iteratif dan rekursif hanya 0,001 ms).",
                False,
                False,
                None,
            ),
        ],
    )
    add_rich_paragraph(
        doc,
        [
            ("3. Batas Recursion Limit Bawaan Runtime: ", True, False, None),
            (
                "Pengukuran kurva rekursif pada skenario Average Case (n ≥ 5.000) dan Skewed BST (n ≥ 1.000) memerlukan penyesuaian manual sys.setrecursionlimit(25000) di Python agar proses tidak berhenti akibat RecursionError, yang tidak mencerminkan kondisi aman pada konfigurasi produksi standar.",
                False,
                False,
                None,
            ),
        ],
    )
    add_rich_paragraph(
        doc,
        [
            ("4. Tanpa Self-Balancing: ", True, False, None),
            (
                "Implementasi menggunakan BST standar (unbalanced) agar skenario Best Case, Average Case, dan Worst Case dapat diamati secara kontras; pada implementasi produksi nyata, penggunaan AVL Tree atau Red-Black Tree disarankan untuk menjaga tinggi pohon tetap O(log n).",
                False,
                False,
                None,
            ),
        ],
    )

    doc.save(OUT_DOCX)
    print(f"Berhasil membuat dokumen: {OUT_DOCX}")


if __name__ == "__main__":
    build_docx()
