"""
Menghasilkan dokumen Microsoft Word (.docx) panduan belajar dan pemaknaan
Tugas Besar Analisis Kompleksitas Algoritma (Traversal BST Rating Pariwisata Indonesia)
berbasis data aktual tourism_rating.csv dan hasil benchmark empiris.
"""

from __future__ import annotations

import json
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
BENCH_JSON = ROOT / "benchmark" / "results" / "benchmark_results.json"
IMG_DIR = ROOT / "benchmark" / "results"
OUT_DOCX = ROOT / "Panduan_Belajar_dan_Makna_Tugas_Besar_AKA_BST.docx"

# Palet warna Nusantara Observatory (selaras dengan aplikasi web)
HEX_PRIMARY = "0D5C63"
HEX_PRIMARY_DARK = "094045"
HEX_ACCENT = "D96B27"
HEX_BG_TINT = "EEF5F5"
HEX_BG_WARM = "FDF3EB"
HEX_BG_CODE = "F4F6F7"
HEX_BORDER = "D5DADF"
HEX_ROW_ALT = "F8FAF9"

RGB_PRIMARY = RGBColor(0x0D, 0x5C, 0x63)
RGB_ACCENT = RGBColor(0xD9, 0x6B, 0x27)
RGB_DARK = RGBColor(0x15, 0x22, 0x29)
RGB_MUTED = RGBColor(0x52, 0x62, 0x6C)


def set_cell_shading(cell, fill_hex: str) -> None:
    shading = parse_xml(f'<w:shd {nsdecls("w")} w:fill="{fill_hex}"/>')
    cell._tc.get_or_add_tcPr().append(shading)


def set_cell_margins(cell, top=90, bottom=90, left=130, right=130) -> None:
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
    run_left = p.add_run("Panduan Belajar & Makna Tugas Besar AKA — BST Traversal (tourism_rating.csv)   |   Halaman ")
    run_left.font.name = "Segoe UI"
    run_left.font.size = Pt(8.5)
    run_left.font.color.rgb = RGB_MUTED

    fld = parse_xml(f'<w:fldSimple {nsdecls("w")} w:instr="PAGE"/>')
    p._p.append(fld)


def add_heading_styled(doc: Document, text: str, level: int = 1):
    p = doc.add_paragraph()
    if level == 1:
        p.paragraph_format.space_before = Pt(16)
        p.paragraph_format.space_after = Pt(6)
        p.paragraph_format.keep_with_next = True
        run = p.add_run(text)
        run.font.name = "Segoe UI"
        run.font.size = Pt(15)
        run.font.bold = True
        run.font.color.rgb = RGB_PRIMARY
        # Garis bawah tipis pada Heading 1
        pBdr = parse_xml(
            f'<w:pBdr {nsdecls("w")}>'
            f'  <w:bottom w:val="single" w:sz="10" w:space="4" w:color="{HEX_ACCENT}"/>'
            f"</w:pBdr>"
        )
        p._p.get_or_add_pPr().append(pBdr)
    elif level == 2:
        p.paragraph_format.space_before = Pt(12)
        p.paragraph_format.space_after = Pt(4)
        p.paragraph_format.keep_with_next = True
        run = p.add_run(text)
        run.font.name = "Segoe UI"
        run.font.size = Pt(12)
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
        run.font.color.rgb = RGB_ACCENT
    return p


def add_body(doc: Document, text: str, bold_prefix: str = "", space_after: float = 5.5):
    p = doc.add_paragraph()
    p.paragraph_format.space_before = Pt(0)
    p.paragraph_format.space_after = Pt(space_after)
    p.paragraph_format.line_spacing = 1.22
    if bold_prefix:
        rb = p.add_run(bold_prefix)
        rb.font.name = "Segoe UI"
        rb.font.size = Pt(10)
        rb.font.bold = True
        rb.font.color.rgb = RGB_DARK
    r = p.add_run(text)
    r.font.name = "Segoe UI"
    r.font.size = Pt(10)
    r.font.color.rgb = RGB_DARK
    return p


def add_bullet(doc: Document, bold_prefix: str, text: str):
    p = doc.add_paragraph(style="List Bullet")
    p.paragraph_format.space_before = Pt(0)
    p.paragraph_format.space_after = Pt(3.5)
    p.paragraph_format.line_spacing = 1.18
    if bold_prefix:
        rb = p.add_run(bold_prefix)
        rb.font.name = "Segoe UI"
        rb.font.size = Pt(9.8)
        rb.font.bold = True
        rb.font.color.rgb = RGB_DARK
    r = p.add_run(text)
    r.font.name = "Segoe UI"
    r.font.size = Pt(9.8)
    r.font.color.rgb = RGB_DARK
    return p


def add_callout(doc: Document, title: str, body_lines: list[str], warm: bool = False):
    tbl = doc.add_table(rows=1, cols=1)
    tbl.alignment = WD_TABLE_ALIGNMENT.CENTER
    cell = tbl.cell(0, 0)
    fill = HEX_BG_WARM if warm else HEX_BG_TINT
    accent = HEX_ACCENT if warm else HEX_PRIMARY
    set_cell_shading(cell, fill)
    set_cell_margins(cell, top=120, bottom=120, left=180, right=160)

    borders = parse_xml(
        f'<w:tcBorders {nsdecls("w")}>'
        f'  <w:left w:val="single" w:sz="24" w:space="0" w:color="{accent}"/>'
        f'  <w:top w:val="none"/><w:right w:val="none"/><w:bottom w:val="none"/>'
        f"</w:tcBorders>"
    )
    cell._tc.get_or_add_tcPr().append(borders)

    p0 = cell.paragraphs[0]
    p0.paragraph_format.space_before = Pt(0)
    p0.paragraph_format.space_after = Pt(4)
    rt = p0.add_run(title)
    rt.font.name = "Segoe UI"
    rt.font.size = Pt(10.2)
    rt.font.bold = True
    rt.font.color.rgb = RGB_ACCENT if warm else RGB_PRIMARY

    for idx, line in enumerate(body_lines):
        p = cell.add_paragraph()
        p.paragraph_format.space_before = Pt(0)
        p.paragraph_format.space_after = Pt(2 if idx < len(body_lines) - 1 else 0)
        p.paragraph_format.line_spacing = 1.18
        r = p.add_run(line)
        r.font.name = "Segoe UI"
        r.font.size = Pt(9.6)
        r.font.color.rgb = RGB_DARK

    sp = doc.add_paragraph()
    sp.paragraph_format.space_before = Pt(0)
    sp.paragraph_format.space_after = Pt(4)


def add_code_block(doc: Document, title: str, code: str):
    tbl = doc.add_table(rows=1, cols=1)
    tbl.alignment = WD_TABLE_ALIGNMENT.CENTER
    cell = tbl.cell(0, 0)
    set_cell_shading(cell, HEX_BG_CODE)
    set_cell_margins(cell, top=100, bottom=100, left=150, right=150)

    borders = parse_xml(
        f'<w:tcBorders {nsdecls("w")}>'
        f'  <w:left w:val="single" w:sz="12" w:space="0" w:color="{HEX_PRIMARY_DARK}"/>'
        f'  <w:top w:val="single" w:sz="4" w:space="0" w:color="{HEX_BORDER}"/>'
        f'  <w:right w:val="single" w:sz="4" w:space="0" w:color="{HEX_BORDER}"/>'
        f'  <w:bottom w:val="single" w:sz="4" w:space="0" w:color="{HEX_BORDER}"/>'
        f"</w:tcBorders>"
    )
    cell._tc.get_or_add_tcPr().append(borders)

    p0 = cell.paragraphs[0]
    p0.paragraph_format.space_after = Pt(4)
    rt = p0.add_run(title)
    rt.font.name = "Segoe UI"
    rt.font.size = Pt(9.2)
    rt.font.bold = True
    rt.font.color.rgb = RGB_PRIMARY

    p1 = cell.add_paragraph()
    p1.paragraph_format.space_before = Pt(0)
    p1.paragraph_format.space_after = Pt(0)
    p1.paragraph_format.line_spacing = 1.12
    rc = p1.add_run(code.strip("\n"))
    rc.font.name = "Consolas"
    rc.font.size = Pt(8.6)
    rc.font.color.rgb = RGB_DARK

    sp = doc.add_paragraph()
    sp.paragraph_format.space_after = Pt(4)


def add_styled_table(doc: Document, headers: list[str], rows: list[list[str]], col_widths_cm: list[float] | None = None):
    tbl = doc.add_table(rows=1 + len(rows), cols=len(headers))
    tbl.alignment = WD_TABLE_ALIGNMENT.CENTER
    set_table_borders(tbl)

    # Header row
    hdr_cells = tbl.rows[0].cells
    trPr = tbl.rows[0]._tr.get_or_add_trPr()
    trPr.append(parse_xml(f'<w:tblHeader {nsdecls("w")}/>'))

    for i, text in enumerate(headers):
        c = hdr_cells[i]
        set_cell_shading(c, HEX_PRIMARY)
        set_cell_margins(c, top=100, bottom=100, left=100, right=100)
        c.vertical_alignment = WD_ALIGN_VERTICAL.CENTER
        p = c.paragraphs[0]
        p.paragraph_format.space_before = Pt(0)
        p.paragraph_format.space_after = Pt(0)
        r = p.add_run(text)
        r.font.name = "Segoe UI"
        r.font.size = Pt(9.0)
        r.font.bold = True
        r.font.color.rgb = RGBColor(0xFF, 0xFF, 0xFF)
        if col_widths_cm:
            c.width = Cm(col_widths_cm[i])

    # Data rows
    for r_idx, row_vals in enumerate(rows):
        row_cells = tbl.rows[r_idx + 1].cells
        bg = HEX_ROW_ALT if r_idx % 2 == 1 else "FFFFFF"
        for c_idx, val in enumerate(row_vals):
            c = row_cells[c_idx]
            set_cell_shading(c, bg)
            set_cell_margins(c, top=75, bottom=75, left=100, right=100)
            c.vertical_alignment = WD_ALIGN_VERTICAL.CENTER
            p = c.paragraphs[0]
            p.paragraph_format.space_before = Pt(0)
            p.paragraph_format.space_after = Pt(0)
            r = p.add_run(val)
            r.font.name = "Segoe UI"
            r.font.size = Pt(8.8)
            r.font.color.rgb = RGB_DARK
            if c_idx == 0:
                r.font.bold = True
            if col_widths_cm:
                c.width = Cm(col_widths_cm[c_idx])

    sp = doc.add_paragraph()
    sp.paragraph_format.space_after = Pt(4)
    return tbl


def generate_png_charts(bench_data: dict) -> tuple[Path, Path]:
    """Menghasilkan 2 grafik PNG HiDPI (200 DPI) dari hasil benchmark aktual untuk disisipkan ke DOCX."""
    results = bench_data["results"]

    def series(sc: str, tr: str, field: str):
        pts = [(r["n"], r[field]) for r in results if r["scenario"] == sc and r["traversal"] == tr]
        pts.sort(key=lambda x: x[0])
        return [p[0] for p in pts], [p[1] for p in pts]

    # Grafik 1: Running Time Inorder pada 3 Skenario (Balanced, Dataset Asli, Skewed)
    fig, axes = plt.subplots(1, 3, figsize=(11.2, 3.6), dpi=200)
    fig.patch.set_facecolor("#FFFFFF")
    configs = [
        ("balanced", "Best Case: Balanced BST\n(h = 14 pada n = 10.000)"),
        ("dataset", "Average Case: Urutan CSV Asli\n(h = 2.109 pada n = 10.000)"),
        ("skewed", "Worst Case: Skewed BST\n(h = 10.000 pada n = 10.000)"),
    ]
    for ax, (sc, title) in zip(axes, configs):
        nx, iy = series(sc, "inorder", "iterative_ms")
        _, ry = series(sc, "inorder", "recursive_ms")
        ax.plot(nx, iy, "-o", color="#0D5C63", linewidth=2.1, markersize=4.5, label="Iteratif O(n)")
        ax.plot(nx, ry, "--D", color="#D96B27", linewidth=2.1, markersize=4.2, label="Rekursif O(n)")
        ax.set_title(title, fontsize=9.5, fontweight="bold", color="#152229", pad=8)
        ax.set_xlabel("Ukuran Input (n)", fontsize=8.5, color="#33414A")
        ax.grid(True, linestyle=":", alpha=0.55, color="#B8C2C8")
        ax.spines["top"].set_visible(False)
        ax.spines["right"].set_visible(False)
        ax.tick_params(labelsize=8)
        if sc == "balanced":
            ax.set_ylabel("Running Time Rata-rata (ms)", fontsize=8.5, color="#33414A")
        if sc == "skewed":
            ax.axvline(1000, color="#C0392B", linestyle=":", linewidth=1.3)
            ax.text(1250, max(ry) * 0.82, "Batas Default\nPython (n=1000)\nRecursionError!", fontsize=7.2, color="#C0392B", fontweight="bold")
        elif sc == "dataset":
            ax.axvline(5000, color="#C0392B", linestyle=":", linewidth=1.2)
            ax.text(5200, max(ry) * 0.78, "h > 1.000\n(Overflow!)", fontsize=7.2, color="#C0392B", fontweight="bold")
        ax.legend(fontsize=7.8, loc="upper left", frameon=True, facecolor="#FFFFFF", framealpha=0.9)

    fig.suptitle("Perbandingan Running Time Inorder Traversal (Iteratif vs Rekursif) — tourism_rating.csv", fontsize=11, fontweight="bold", color="#0D5C63", y=1.02)
    plt.tight_layout()
    chart1 = IMG_DIR / "docx_chart_running_time.png"
    fig.savefig(chart1, dpi=200, bbox_inches="tight")
    plt.close(fig)

    # Grafik 2: Perbandingan Kedalaman Stack Maksimum pada n = 10.000
    fig, ax = plt.subplots(figsize=(8.6, 3.6), dpi=200)
    fig.patch.set_facecolor("#FFFFFF")
    labels = [
        "Balanced\nInorder",
        "Dataset Asli\nInorder",
        "Skewed\nPreorder",
        "Skewed\nInorder",
        "Skewed\nPostorder",
    ]
    queries = [
        ("balanced", "inorder"),
        ("dataset", "inorder"),
        ("skewed", "preorder"),
        ("skewed", "inorder"),
        ("skewed", "postorder"),
    ]
    iter_stacks = []
    rec_stacks = []
    for sc, tr in queries:
        row = next(r for r in results if r["scenario"] == sc and r["traversal"] == tr and r["n"] == 10000)
        iter_stacks.append(row["iterative_max_stack"])
        rec_stacks.append(row["recursive_max_depth"])

    x = list(range(len(labels)))
    w = 0.36
    b1 = ax.bar([i - w / 2 for i in x], iter_stacks, width=w, color="#0D5C63", label="Iteratif (Heap Stack — Aman)")
    b2 = ax.bar([i + w / 2 for i in x], rec_stacks, width=w, color="#D96B27", label="Rekursif (Call Stack — Batas Terbatas)")
    ax.axhline(1000, color="#C0392B", linestyle="--", linewidth=1.3, label="Batas Default Call Stack Python (1.000)")
    ax.set_yscale("log")
    ax.set_ylim(0.7, 30000)
    ax.set_xticks(x)
    ax.set_xticklabels(labels, fontsize=8.8)
    ax.set_ylabel("Kedalaman Stack Maksimum (skala log)", fontsize=9, color="#33414A")
    ax.set_title("Perbandingan Penggunaan Memori Stack (Space Complexity O(h)) pada n = 10.000", fontsize=10.5, fontweight="bold", color="#0D5C63", pad=10)
    ax.grid(True, axis="y", linestyle=":", alpha=0.55)
    ax.spines["top"].set_visible(False)
    ax.spines["right"].set_visible(False)

    for bars in (b1, b2):
        for bar in bars:
            h_val = int(bar.get_height())
            ax.text(
                bar.get_x() + bar.get_width() / 2,
                h_val * 1.15,
                f"{h_val:,}",
                ha="center",
                va="bottom",
                fontsize=7.6,
                fontweight="bold",
                color="#152229",
            )

    ax.legend(fontsize=8, loc="upper left", frameon=True, facecolor="#FFFFFF")
    plt.tight_layout()
    chart2 = IMG_DIR / "docx_chart_stack_depth.png"
    fig.savefig(chart2, dpi=200, bbox_inches="tight")
    plt.close(fig)

    return chart1, chart2


def build_docx() -> None:
    bench_data = json.loads(BENCH_JSON.read_text(encoding="utf-8"))
    chart1_path, chart2_path = generate_png_charts(bench_data)

    doc = Document()

    # Konfigurasi halaman A4 dengan margin rapi
    for section in doc.sections:
        section.page_width = Cm(21.0)
        section.page_height = Cm(29.7)
        section.top_margin = Cm(2.0)
        section.bottom_margin = Cm(2.0)
        section.left_margin = Cm(2.2)
        section.right_margin = Cm(2.2)
        add_page_number_footer(section)

    # Set default Normal style
    normal = doc.styles["Normal"]
    normal.font.name = "Segoe UI"
    normal.font.size = Pt(10)
    normal.font.color.rgb = RGB_DARK

    # =========================================================================
    # BANNER JUDUL / COVER HEADER
    # =========================================================================
    banner = doc.add_table(rows=1, cols=1)
    banner.alignment = WD_TABLE_ALIGNMENT.CENTER
    bcell = banner.cell(0, 0)
    set_cell_shading(bcell, HEX_PRIMARY)
    set_cell_margins(bcell, top=220, bottom=220, left=220, right=220)

    p_eyebrow = bcell.paragraphs[0]
    p_eyebrow.paragraph_format.space_after = Pt(4)
    re = p_eyebrow.add_run("PANDUAN BELAJAR & PEMAKNAAN TUGAS BESAR  •  ANALISIS KOMPLEKSITAS ALGORITMA")
    re.font.name = "Segoe UI"
    re.font.size = Pt(8.5)
    re.font.bold = True
    re.font.color.rgb = RGBColor(0xFF, 0xDF, 0xC4)

    p_title = bcell.add_paragraph()
    p_title.paragraph_format.space_after = Pt(6)
    rt = p_title.add_run("Memahami Traversal Pohon Biner (BST) Berbasis Rating Pariwisata Indonesia: Dari Awal Hingga Maknanya")
    rt.font.name = "Segoe UI"
    rt.font.size = Pt(17.5)
    rt.font.bold = True
    rt.font.color.rgb = RGBColor(0xFF, 0xFF, 0xFF)

    p_sub = bcell.add_paragraph()
    p_sub.paragraph_format.space_after = Pt(0)
    rs = p_sub.add_run(
        "Bedah lengkap alur kerja, struktur data BST, perbandingan algoritma Iteratif vs Rekursif (Preorder, Inorder, Postorder — O(n)), "
        "makna hasil pengujian pada dataset tourism_rating.csv, serta panduan tanya-jawab presentasi."
    )
    rs.font.name = "Segoe UI"
    rs.font.size = Pt(9.8)
    rs.font.color.rgb = RGBColor(0xE6, 0xF3, 0xF4)

    doc.add_paragraph().paragraph_format.space_after = Pt(4)

    add_callout(
        doc,
        "Tujuan Dokumen Ini untuk Anda",
        [
            "Dokumen ini ditulis khusus agar Anda tidak sekadar mengumpulkan kode dan laporan, tetapi benar-benar mengerti APA yang kita bangun dari langkah pertama sampai terakhir, MENGAPA keputusan desain itu diambil, dan APA MAKNA ilmiahnya bagi mata kuliah Analisis Kompleksitas Algoritma (AKA).",
            "Setelah membaca panduan ini, Anda akan mampu menjelaskan struktur BST, membuktikan kompleksitas O(n) secara matematis, menjelaskan mengapa algoritma dengan kelas waktu sama bisa berbeda drastis saat dijalankan, serta menjawab pertanyaan kritis dosen saat presentasi."
        ],
        warm=False,
    )

    # =========================================================================
    # BAB 1: APA YANG KITA KERJAKAN DARI AWAL SAMPAI AKHIR?
    # =========================================================================
    add_heading_styled(doc, "1. Gambaran Besar: Apa yang Kita Kerjakan dari Awal Sampai Akhir?", level=1)
    add_body(
        doc,
        "Tugas Besar AKA meminta kita memilih satu topik algoritma, mengimplementasikan versi Iteratif dan Rekursifnya, "
        "membangun aplikasi sederhana dengan 5 fitur wajib, menguji running time pada berbagai ukuran masukan (misalnya 1 hingga 10.000) "
        "termasuk skenario terbaik dan terburuk, lalu menuangkan analisisnya dalam laporan."
    )
    add_body(
        doc,
        "Topik yang kita kerjakan adalah Traversal Pohon Biner (Preorder, Inorder, Postorder) — O(n) pada domain Pariwisata: "
        "menyusun data rating destinasi wisata Indonesia ke dalam Binary Search Tree (BST) berdasarkan rating menggunakan "
        "berkas tunggal tourism_rating.csv (10.000 baris data asli)."
    )

    add_heading_styled(doc, "1.1 Enam Tahapan Pengerjaan Proyek", level=2)
    add_styled_table(
        doc,
        ["Tahap", "Aktivitas yang Dikerjakan", "Berkas Utama", "Makna / Tujuannya"],
        [
            [
                "1. Persiapan Dataset",
                "Menyimpan data tunggal tourism_rating.csv (10.000 baris) dan mengolahnya menjadi modul siap pakai tanpa dependensi eksternal.",
                "data/tourism_rating.csv\nscripts/prepare_data.py\nweb/js/dataset.js",
                "Memastikan aplikasi dan benchmark memakai 100% data nyata (437 Place_Id unik, 300 User_Id, skala rating 1–5) dan bisa berjalan offline."
            ],
            [
                "2. Implementasi Struktur BST & 6 Traversal",
                "Membangun kelas RatingBST dengan kunci komposit (rating, recordId), 3 skenario pohon (Balanced, Dataset Asli, Skewed), serta 3 traversal Iteratif dan 3 traversal Rekursif.",
                "web/js/bst.js\nbenchmark/bst_benchmark.py",
                "Mewujudkan inti teori struktur data dan memastikan kedua pendekatan menghasilkan urutan output yang 100% identik."
            ],
            [
                "3. Benchmark Empiris Python & Grafik Laporan",
                "Mengukur waktu eksekusi rata-rata pada 11 ukuran input (1 s.d. 10.000) untuk 3 skenario × 3 traversal dengan timer nanodetik.",
                "benchmark/bst_benchmark.py\nbenchmark/results/*.csv & *.svg",
                "Membuktikan secara ilmiah kelas kompleksitas O(n), perbedaan faktor konstan, dan titik terjadinya RecursionError."
            ],
            [
                "4. Engine Pengukuran Web & Grafik Interaktif",
                "Membangun pengukuran adaptif (warm-up JIT + pengulangan) di browser serta grafik Canvas HiDPI dengan tooltip, skala linear/log, dan ekspor PNG/CSV.",
                "web/js/benchmark.js\nweb/js/charts.js",
                "Mengatasi keterbatasan resolusi timer browser agar hasil pengukuran di aplikasi web tetap presisi dan bisa diunduh untuk laporan."
            ],
            [
                "5. Antarmuka Web 4 Tab & Visualisasi Pohon",
                "Membuat UI web modern yang memenuhi 5 fitur wajib PDF + eksplorasi pencarian rating BST (BST Pruning) + animasi langkah pohon SVG.",
                "web/index.html\nweb/css/styles.css\nweb/js/tree_viz.js\nweb/js/app.js\nserver.py",
                "Memudahkan demonstrasi langsung saat presentasi sehingga dosen bisa melihat cara kerja stack, grafik, dan tabel secara interaktif."
            ],
            [
                "6. Laporan & Dokumentasi",
                "Menyusun laporan lengkap sesuai 7 komponen wajib PDF, README cara pakai, serta panduan belajar ini.",
                "LAPORAN_TUGAS_BESAR.md\nREADME.md",
                "Menyajikan pembuktian matematis, data empiris, dan argumen perbandingan efisiensi secara terstruktur."
            ],
        ],
        col_widths_cm=[2.6, 5.2, 4.0, 4.8],
    )

    # =========================================================================
    # BAB 2: MEMAHAMI MASALAH PARIWISATA & MENGAPA HARUS BST?
    # =========================================================================
    add_heading_styled(doc, "2. Memahami Studi Kasus: Mengapa Data Rating Disusun ke dalam BST?", level=1)
    add_body(
        doc,
        "Bayangkan Anda mengelola sebuah aplikasi pariwisata yang menerima 10.000 penilaian (rating) wisatawan untuk 437 tempat wisata. "
        "Jika seluruh data tersebut hanya disimpan dalam daftar biasa (array) yang tidak terurut, maka setiap kali pengguna ingin mencari "
        "destinasi dengan rating minimal 3,5 atau ingin menampilkan seluruh destinasi urut dari rating tertinggi, komputer terpaksa "
        "memeriksa seluruh elemen satu per satu dari awal sampai akhir — memakan waktu O(n) setiap kali ada pencarian."
    )
    add_body(
        doc,
        "Dengan menyusun data tersebut ke dalam Binary Search Tree (BST) berdasarkan rating, kita menerapkan satu aturan sederhana yang sangat kuat: "
        "untuk setiap simpul (node) di dalam pohon, semua data dengan rating lebih kecil diletakkan di cabang kiri, sedangkan semua data dengan "
        "rating lebih besar diletakkan di cabang kanan."
    )

    add_heading_styled(doc, "2.1 Mengapa Kita Menggunakan Kunci Komposit (Rating, Record_Id)?", level=2)
    add_body(
        doc,
        "Ini adalah detail desain yang sangat penting dan sering ditanyakan dosen! Pada berkas tourism_rating.csv, kolom Place_Ratings "
        "hanya memiliki 5 nilai bilangan bulat: 1, 2, 3, 4, dan 5 (terdapat sekitar 2.000 baris untuk masing-masing nilai bintang). "
        "Jika BST hanya memakai Rating sebagai kunci tunggal dan menimpa nilai yang sama, maka 10.000 baris data akan menyusut menjadi hanya 5 node saja!"
    )
    add_body(
        doc,
        "Solusinya, kita menggunakan kunci komposit (rating, recordId): bandingkan rating terlebih dahulu; jika rating-nya sama persis, "
        "bandingkan recordId-nya. Hasilnya, setiap baris dari 10.000 data tetap menjadi node unik di dalam BST, sifat keterurutan BST tetap terjaga "
        "secara ketat, dan hasil Inorder Traversal selalu terurut deterministik."
    )

    add_heading_styled(doc, "2.2 Bukti Nyata Manfaat BST: Pemangkasan Cabang (BST Pruning 90,2%)", level=2)
    add_body(
        doc,
        "Pada Tab 2 aplikasi web (Eksplorasi & Cari Rating BST), kita mengagregasi 437 Place_Id unik dari tourism_rating.csv "
        "(rata-rata rating berada di rentang 2,00 – 3,97) ke dalam Balanced BST setinggi h = 9. Ketika pengguna mencari destinasi ber-rating "
        "tinggi pada rentang 3,50 – 5,00:"
    )
    add_bullet(doc, "Tanpa BST (Linear Scan): ", "Komputer wajib memeriksa seluruh 437 destinasi satu per satu.")
    add_bullet(doc, "Dengan BST Pruning: ", "Jika rating suatu node lebih kecil dari 3,50, komputer langsung MEMBUANG seluruh subpohon kirinya tanpa perlu memeriksanya! Hasilnya, seluruh 37 destinasi unggulan ditemukan hanya dengan memeriksa 43 dari 437 node — menghemat 90,2% pemeriksaan!")

    # =========================================================================
    # BAB 3: MEMAKNAI PREORDER, INORDER, DAN POSTORDER
    # =========================================================================
    add_heading_styled(doc, "3. Memaknai Tiga Jenis Traversal Pohon Biner (Preorder, Inorder, Postorder)", level=1)
    add_body(
        doc,
        "Traversal adalah proses mengunjungi setiap simpul (node) di dalam pohon tepat satu kali dalam urutan tertentu. "
        "Karena jumlah simpul ada n dan setiap simpul dikunjungi tepat satu kali, maka ketiga jenis traversal ini sama-sama memiliki "
        "kompleksitas waktu O(n). Perbedaannya terletak pada KAPAN simpul induk (Root) diproses relatif terhadap anak kiri (Left) dan anak kanan (Right):"
    )

    add_styled_table(
        doc,
        ["Jenis Traversal", "Urutan Kunjungan", "Analogi Sederhana", "Kegunaan Nyata di Sistem Pariwisata BST"],
        [
            [
                "Inorder",
                "Left → Root → Right",
                "Membaca dari kiri ke kanan secara terurut (seperti membaca angka dari kecil ke besar).",
                "Menghasilkan daftar seluruh destinasi yang SUDAH TERURUT berdasarkan rating (terendah ke tertinggi, atau dibalik untuk peringkat teratas) tanpa perlu sorting ulang!"
            ],
            [
                "Preorder",
                "Root → Left → Right",
                "Mencatat ketua (induk) dulu, baru turun memeriksa anggota kiri dan kanan.",
                "Menyimpan (serialisasi) atau menyalin bentuk struktur BST ke berkas/memori agar saat dibangun ulang bentuk pohonnya tetap sama."
            ],
            [
                "Postorder",
                "Left → Right → Root",
                "Menyelesaikan seluruh anak buah dulu, baru melaporkan hasil totalnya ke induk.",
                "Agregasi statistik dari bawah ke atas (mis. menghitung jumlah destinasi atau rata-rata rating per subpohon) serta menghapus pohon dari memori dengan aman."
            ],
        ],
        col_widths_cm=[2.6, 3.3, 4.8, 5.9],
    )

    add_callout(
        doc,
        "Tips Menghafal Cepat Saat Ujian & Presentasi",
        [
            "Lihat awalan namanya — itu menunjukkan posisi ROOT:",
            "• PRE-order  → Root di AWAL  (Root, Left, Right)",
            "• IN-order   → Root di TENGAH (Left, Root, Right)  ← khusus BST, hasilnya selalu TERURUT!",
            "• POST-order → Root di AKHIR (Left, Right, Root)"
        ],
        warm=True,
    )

    # =========================================================================
    # BAB 4: ITERATIF VS REKURSIF — INTI MATA KULIAH AKA
    # =========================================================================
    add_heading_styled(doc, "4. Iteratif vs Rekursif: Sama-sama O(n), Mengapa Performanya Berbeda?", level=1)
    add_body(
        doc,
        "Inilah jantung dari mata kuliah Analisis Kompleksitas Algoritma. Secara teori asimtotik, baik traversal Iteratif maupun Rekursif "
        "berada pada kelas kompleksitas waktu yang sama persis, yaitu Θ(n) ∈ O(n). Mari kita lihat pembuktian ringkas keduanya:"
    )

    add_heading_styled(doc, "4.1 Pembuktian Kompleksitas Waktu (Mengapa Keduanya Θ(n)?)", level=2)
    add_bullet(
        doc,
        "Pendekatan Iteratif (Hitungan Operasi Dasar): ",
        "Setiap node dari n node dimasukkan (push) ke dalam Explicit Stack tepat 1 kali dan dikeluarkan (pop) tepat 1 kali. "
        "Tidak ada node yang masuk stack berulang-ulang. Maka total operasinya proporsional dengan n: T(n) = c₁·n + c₂·n + c₃·n = Θ(n)."
    )
    add_bullet(
        doc,
        "Pendekatan Rekursif (Relasi Rekurensi & Substitusi): ",
        "Jika subpohon kiri memiliki k node dan subpohon kanan memiliki (n − k − 1) node, maka relasi rekurensinya adalah "
        "T(n) = T(k) + T(n − k − 1) + c dengan basis T(0) = c₀. Dengan substitusi hipotesis T(m) = (c + c₀)m + c₀, variabel k saling meniadakan "
        "sehingga T(n) = (c + c₀)n + c₀ = Θ(n). Artinya, mau pohonnya seimbang atau miring sekalipun, jumlah kunjungan waktunya tetap linier O(n)."
    )

    add_code_block(
        doc,
        "Perbandingan Ringkas Kode Inorder (C++ Code::Blocks — list.cpp, hanya #include <iostream> & #include \"list.h\")",
        """// ITERATIF (list.cpp) — Explicit Stack manual di memori HEAP (tanpa <stack>/<vector>)
void inorderIterative(adrNode root) {
    Stack S;
    createStack(S);
    adrNode curr = root;
    while (curr != NULL || !isEmptyStack(S)) {
        while (curr != NULL) {
            push(S, curr);
            curr = curr->left;
        }
        curr = pop(S);
        visitNode(curr);
        curr = curr->right;
    }
}

// REKURSIF (list.cpp) — Menggunakan CALL STACK sistem secara otomatis (ringkas, tapi ada batas kedalaman)
void inorderRecursive(adrNode root) {
    if (root == NULL) return;
    inorderRecursive(root->left);
    visitNode(root);
    inorderRecursive(root->right);
}"""
    )

    add_heading_styled(doc, "4.2 Di Mana Letak Perbedaan Nyatanya? (Faktor Konstan & Memori Stack)", level=2)
    add_body(
        doc,
        "Jika keduanya sama-sama O(n), mengapa kita tetap perlu membandingkannya? Karena notasi Big-O menyembunyikan dua hal krusial "
        "yang sangat menentukan saat program berjalan di komputer nyata:"
    )
    add_bullet(
        doc,
        "1. Biaya Overhead Pemanggilan Fungsi (Faktor Konstan): ",
        "Setiap kali fungsi Rekursif memanggil dirinya sendiri, sistem harus membuat 'activation frame' baru di Call Stack "
        "(menyimpan alamat kembali, parameter fungsi, dan variabel lokal), lalu membersihkannya saat fungsi selesai. "
        "Sementara Iteratif hanya melakukan satu perulangan while dan operasi push/pop sederhana pada array di memori Heap. "
        "Akibatnya, faktor konstan Iteratif lebih kecil sehingga rata-rata 1,3× hingga 3,2× lebih cepat."
    )
    add_bullet(
        doc,
        "2. Lokasi Memori & Batas Call Stack (Space Complexity O(h)): ",
        "Kedua algoritma membutuhkan memori tumpukan (stack) sebesar tinggi pohon h, yaitu O(h). "
        "Pada Iteratif, stack disimpan di HEAP (kapasitas besar, ratusan megabyte hingga gigabyte). "
        "Pada Rekursif, stack disimpan di CALL STACK yang kapasitasnya sangat dibatasi sistem (di Python default hanya 1.000 tumpukan; "
        "di browser JavaScript V8 sekitar 8.000–10.000 tumpukan). Begitu tinggi pohon h melewati batas ini, program Rekursif langsung CRASH (Stack Overflow / RecursionError)!"
    )

    # =========================================================================
    # BAB 5: MAKNA 3 SKENARIO UJI & HASIL EMPIRIS tourism_rating.csv
    # =========================================================================
    add_heading_styled(doc, "5. Makna 3 Skenario Uji (Best, Average, Worst Case) & Fakta Empiris", level=1)
    add_body(
        doc,
        "Sesuai rubrik penilaian tertinggi ('mencakup skenario terbaik dan terburuk untuk kedua algoritma'), kita menguji 3 bentuk pohon "
        "yang berbeda dari dataset tourism_rating.csv yang sama persis (n = 1 hingga 10.000):"
    )

    add_bullet(
        doc,
        "Best Case — Balanced BST (Seimbang): ",
        "Data disisipkan dari nilai tengah (median) terlebih dahulu sehingga cabang kiri dan kanan selalu seimbang. "
        "Untuk 10.000 data, tinggi pohon hanya h = 14 (sesuai rumus ⌊log₂ 10.000⌋ + 1 = 14). Baik Iteratif maupun Rekursif sangat aman karena hanya memakai 13–14 tumpukan stack."
    )
    add_bullet(
        doc,
        "Average Case — Urutan Asli tourism_rating.csv: ",
        "Data disisipkan langsung sesuai urutan baris asli file CSV. Di sinilah muncul TEMUAN NYATA YANG SANGAT MENARIK: "
        "karena Place_Ratings hanya punya 5 angka (1–5) sementara recordId terus naik 1..10.000, pohon tidak terbentuk seimbang — melainkan membentuk "
        "5 rantai panjang ke kanan sehingga tingginya melonjak hingga h = 2.109 di n = 10.000! Akibatnya, bahkan di skenario rata-rata pun, "
        "Rekursif sudah terkena RecursionError di batas default Python (1.000) mulai n = 5.000 (h = 1.123), sedangkan Inorder Iteratif hanya memakai max_stack = 3 dan 2,10× lebih cepat!"
    )
    add_bullet(
        doc,
        "Worst Case — Skewed BST (Miring Penuh / Degenerate): ",
        "Terjadi jika data dimasukkan dalam keadaan sudah terurut (misalnya rating 5 → 1). Pohon berubah menjadi rantai lurus seperti linked list "
        "dengan tinggi maksimum h = n (10.000 tingkat!). Rekursif langsung gagal dengan RecursionError di Python mulai n = 1.000 dan Stack Overflow di browser pada n = 10.000, "
        "sedangkan Iteratif tetap menyelesaikan seluruh 10.000 node tanpa kendala dan 2,28× – 3,19× lebih cepat!"
    )

    # Tabel Ringkas Hasil Empiris n = 10.000
    add_heading_styled(doc, "5.1 Ringkasan Data Empiris pada n = 10.000 (tourism_rating.csv)", level=2)
    add_styled_table(
        doc,
        ["Skenario BST", "Traversal", "Tinggi (h)", "Iteratif (ms)", "Rekursif (ms)*", "Rasio R/I", "Max Stack (I / R)", "Status Batas Default"],
        [
            ["Best (Balanced)", "Inorder", "14", "1,3921", "1,8714", "1,34×", "13 / 14", "Keduanya Aman"],
            ["Best (Balanced)", "Preorder", "14", "1,3226", "2,3482", "1,77×", "13 / 14", "Keduanya Aman"],
            ["Best (Balanced)", "Postorder", "14", "2,7906", "2,1575", "0,77×", "14 / 14", "Keduanya Aman"],
            ["Average (CSV Asli)", "Inorder", "2.109", "1,7845", "3,7485", "2,10×", "3 / 2.109", "Rekursif OVERFLOW (>1000)"],
            ["Worst (Skewed)", "Inorder", "10.000", "1,7351", "3,9599", "2,28×", "10.000 / 10.000", "Rekursif OVERFLOW (>1000)"],
            ["Worst (Skewed)", "Preorder", "10.000", "1,3569", "4,3319", "3,19×", "1 / 10.000", "Rekursif OVERFLOW (>1000)"],
            ["Worst (Skewed)", "Postorder", "10.000", "2,2090", "4,0028", "1,81×", "10.000 / 10.000", "Rekursif OVERFLOW (>1000)"],
        ],
        col_widths_cm=[2.6, 1.8, 1.5, 1.8, 1.9, 1.4, 2.3, 3.3],
    )
    add_body(
        doc,
        "*Catatan: Pada Python, batas rekursi sementara dinaikkan (sys.setrecursionlimit(25000)) agar kurva waktu hingga n = 10.000 tetap bisa diukur. "
        "Pada pengaturan bawaan Python (1.000) maupun browser (V8 pada n = 10.000 Skewed), algoritma Rekursif berhenti karena Stack Overflow.",
        space_after=8,
    )

    # Sisipkan Grafik 1
    p_img1 = doc.add_paragraph()
    p_img1.alignment = WD_ALIGN_PARAGRAPH.CENTER
    p_img1.paragraph_format.space_after = Pt(3)
    p_img1.add_run().add_picture(str(chart1_path), width=Inches(6.45))

    p_cap1 = doc.add_paragraph()
    p_cap1.alignment = WD_ALIGN_PARAGRAPH.CENTER
    p_cap1.paragraph_format.space_after = Pt(10)
    rc1 = p_cap1.add_run("Gambar 1. Grafik Running Time Inorder Traversal pada 3 skenario BST (tourism_rating.csv, n = 1 s.d. 10.000). Kedua kurva tumbuh linier O(n), namun Rekursif lebih lambat dan menabrak batas Call Stack pada Average & Worst Case.")
    rc1.font.name = "Segoe UI"
    rc1.font.size = Pt(8.5)
    rc1.font.italic = True
    rc1.font.color.rgb = RGB_MUTED

    # Sisipkan Grafik 2
    p_img2 = doc.add_paragraph()
    p_img2.alignment = WD_ALIGN_PARAGRAPH.CENTER
    p_img2.paragraph_format.space_after = Pt(3)
    p_img2.add_run().add_picture(str(chart2_path), width=Inches(5.9))

    p_cap2 = doc.add_paragraph()
    p_cap2.alignment = WD_ALIGN_PARAGRAPH.CENTER
    p_cap2.paragraph_format.space_after = Pt(8)
    rc2 = p_cap2.add_run("Gambar 2. Perbandingan kedalaman Stack maksimum (O(h), skala logaritmik) pada n = 10.000. Garis putus merah menunjukkan batas default Call Stack Python (1.000).")
    rc2.font.name = "Segoe UI"
    rc2.font.size = Pt(8.5)
    rc2.font.italic = True
    rc2.font.color.rgb = RGB_MUTED

    add_callout(
        doc,
        "Nuansa Analitis yang Bikin Dosen Terkesan: Mengapa Postorder Rekursif Sempat Menang di Balanced BST?",
        [
            "Perhatikan baris ke-3 tabel di atas: pada Balanced BST (h = 14), Postorder Rekursif (2,16 ms) sedikit lebih cepat dibanding Postorder Iteratif 1-Stack (2,79 ms).",
            "Maknanya: ketika pohon sangat dangkal (h = 14), biaya pemanggilan fungsi rekursif sangat kecil, sedangkan Postorder Iteratif 1-Stack harus melakukan pengecekan ekstra (peek puncak stack dan membandingkan pointer lastVisited dengan anak kanan) di setiap simpul. Namun begitu pohon menjadi miring (Skewed, h = 10.000), overhead 10.000 frame call stack langsung membuat Rekursif kalah telak (4,00 ms vs 2,21 ms) sekaligus rawan crash!"
        ],
        warm=False,
    )

    # =========================================================================
    # BAB 6: CARA KERJA APLIKASI WEB & PANDUAN DEMO PRESENTASI
    # =========================================================================
    add_heading_styled(doc, "6. Cara Kerja Aplikasi Web & Panduan Demo Saat Presentasi", level=1)
    add_body(
        doc,
        "Aplikasi web dijalankan lewat perintah 'python server.py' (membuka http://127.0.0.1:8080/) atau langsung membuka web/index.html. "
        "Di balik layar, modul benchmark.js melakukan warm-up JIT (agar mesin JavaScript sudah teroptimasi) dan pengulangan adaptif "
        "(menjalankan traversal berkali-kali lalu membagi total waktu dengan jumlah pengulangan) sehingga waktu mikrodetik tetap terbaca akurat "
        "dan tidak menampilkan angka nol semu (0,0000 ms)."
    )
    add_body(doc, "Urutan demo 3 menit yang paling efektif saat presentasi di kelas:", bold_prefix="")
    add_bullet(doc, "Menit 1 — Tab 1 (Benchmark & Grafik): ", "Tunjukkan hasil Balanced BST (keduanya tumbuh linier O(n)), lalu ubah skenario ke 'Worst Case — Skewed BST' dan klik 'Jalankan Seri Lengkap'. Tunjukkan langsung di layar saat Rekursif memunculkan badge merah '✕ Stack Overflow' di n = 10.000 sementara Iteratif sukses! Tunjukkan juga toggle 'Stack (O(h))' dan 'Unduh PNG / CSV'.")
    add_bullet(doc, "Menit 2 — Tab 2 (Eksplorasi & Cari Rating BST): ", "Tunjukkan bagaimana 437 Place_Id unik dari tourism_rating.csv dicari pada rentang rating 3,5 – 5,0 hanya dengan memeriksa 43/437 node (90,2% cabang dipangkas!), lalu klik tombol 'Detail' untuk menampilkan grafik distribusi bintang ★1–★5.")
    add_bullet(doc, "Menit 3 — Tab 3 & Tab 4 (Visualisasi Pohon & Pseudocode): ", "Klik tombol 'Mulai' atau 'Langkah' pada Tab 3 agar dosen melihat animasi pergerakan node aktif dan isi Explicit Stack / Call Stack secara nyata, lalu tutup dengan tabel kesimpulan di Tab 4.")

    # =========================================================================
    # BAB 7: HIKMAH PEMBELAJARAN & BANK TANYA-JAWAB (Q&A) DOSEN
    # =========================================================================
    add_heading_styled(doc, "7. Hikmah Pembelajaran & Bank Tanya-Jawab (Q&A) Presentasi", level=1)
    add_callout(
        doc,
        "Inti Pelajaran Terbesar dari Tugas Besar Ini",
        [
            "1. Big-O (O(n)) menceritakan BAGAIMANA waktu tumbuh saat data membesar, tetapi TIDAK menceritakan seluruh kisah di dunia nyata — faktor konstan dan cara penggunaan memori (Heap vs Call Stack) sama pentingnya.",
            "2. Struktur data (seimbang vs miring) sangat memengaruhi perilaku algoritma: data nyata seperti tourism_rating.csv yang punya banyak rating duplikat bisa membuat BST standar miring parah (h = 2.109) tanpa disadari.",
            "3. Pemilihan algoritma yang tepat bergantung pada konteks: Iteratif unggul dalam keamanan memori dan kecepatan produksi; Rekursif unggul dalam kejelasan kode bila tinggi pohon dijamin logaritmik (mis. AVL / Red-Black Tree)."
        ],
        warm=True,
    )

    add_heading_styled(doc, "7.1 Pertanyaan yang Sering Ditanyakan Dosen & Cara Menjawabnya", level=2)
    qas = [
        (
            "Q1: Kalau Iteratif dan Rekursif sama-sama O(n), kenapa kalian bilang Iteratif lebih efisien?",
            "Secara asimtotik keduanya memang sama-sama Θ(n) karena setiap node dikunjungi tepat satu kali. Namun secara empiris Iteratif lebih efisien pada dua hal: (1) faktor konstannya lebih kecil (1,3× – 3,2× lebih cepat) karena tidak ada overhead pembuatan activation frame fungsi, dan (2) jauh lebih aman dari sisi memori karena Explicit Stack berada di Heap, bukan di Call Stack yang terbatas."
        ),
        (
            "Q2: Mengapa pada skenario Average Case (urutan asli tourism_rating.csv) tinggi pohon bisa sampai 2.109?",
            "Karena pada tourism_rating.csv nilai Place_Ratings hanya ada 5 angka bulat (1 sampai 5), sedangkan ID barisnya terus naik dari 1 sampai 10.000. Saat dimasukkan ke BST dengan kunci komposit (rating, recordId), entri dengan rating yang sama selalu masuk ke cabang kanan node sebelumnya sehingga membentuk rantai panjang. Itulah mengapa BST biasa tanpa penyeimbang rentan miring pada data rating diskrit."
        ),
        (
            "Q3: Kapan algoritma Rekursif tetap layak dipilih dibanding Iteratif?",
            "Rekursif sangat layak dipilih ketika keterbacaan dan kemudahan pemeliharaan kode menjadi prioritas (karena hanya 3–5 baris kode), DENGAN SYARAT struktur pohonnya dijamin seimbang otomatis (seperti AVL Tree atau Red-Black Tree) sehingga tinggi pohon h selalu O(log n) — untuk 1 juta data pun tingginya hanya ~20, jauh dari batas Call Stack."
        ),
        (
            "Q4: Mengapa di kode kalian ada 3 jenis traversal (Preorder, Inorder, Postorder)? Apa bedanya?",
            "Ketiganya sama-sama mengunjungi seluruh n node dalam waktu O(n), tetapi menghasilkan urutan yang melayani kebutuhan berbeda: Inorder menghasilkan daftar destinasi terurut berdasarkan rating; Preorder memetakan struktur dari akar untuk serialisasi/cloning pohon; Postorder memproses anak sebelum induk untuk agregasi statistik subpohon atau penghapusan memori."
        ),
        (
            "Q5: Bagaimana cara membuktikan bahwa relasi rekurensi traversal rekursif menghasilkan Θ(n)?",
            "Relasi rekurensinya adalah T(n) = T(k) + T(n − k − 1) + c dengan basis T(0) = c₀, di mana k adalah jumlah node di subpohon kiri. Dengan metode substitusi T(m) = (c + c₀)m + c₀, nilai k saling menghilangkan sehingga selalu menghasilkan (c + c₀)n + c₀ = Θ(n), tidak peduli apakah pohonnya seimbang (k ≈ n/2) maupun miring total (k = n − 1)."
        ),
        (
            "Q6: Apa manfaat menyusun data rating ke dalam BST kalau traversal-nya sendiri tetap O(n)?",
            "Traversal memang O(n) karena tujuannya mengunjungi SELURUH node (misalnya mengekspor semua data terurut dengan Inorder). Manfaat percepatan BST terlihat pada operasi PENCARIAN rating tertentu atau rentang rating (BST Pruning): pada 437 Place_Id unik dari tourism_rating.csv, mencari destinasi dengan rata-rata rating 3,5–5,0 hanya memeriksa 43 dari 437 node — memangkas 90,2% pemeriksaan dibanding array biasa."
        ),
    ]
    for q, a in qas:
        add_body(doc, "", bold_prefix=q, space_after=1.5)
        add_body(doc, a, bold_prefix="Jawab: ", space_after=6.5)

    doc.save(str(OUT_DOCX))
    size_kb = OUT_DOCX.stat().st_size / 1024
    print(f"Successfully created {OUT_DOCX} ({size_kb:.1f} KB)")


if __name__ == "__main__":
    build_docx()
