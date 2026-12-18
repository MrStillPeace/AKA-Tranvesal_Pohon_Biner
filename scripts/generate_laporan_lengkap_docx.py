"""
Menghasilkan dokumen Microsoft Word (.docx) lengkap dan terverifikasi untuk
Laporan Tugas Besar Analisis Kompleksitas Algoritma (Telkom University)
dengan mempertahankan struktur asli laporan pengguna (Cover + Bab 1 s.d. Bab 5)
serta memperbaiki seluruh temuan layout, penomoran, konsistensi data,
pseudocode, tabel 3 traversal, dan referensi.
"""

from __future__ import annotations

import csv
from pathlib import Path

import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt
import matplotlib.patches as patches
import numpy as np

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
CHART_3TRAV_PNG = IMG_DIR / "docx_chart_traversals_10k.png"
LOGO_PNG = IMG_DIR / "telkom_university_logo.png"
OUT_DOCX = ROOT / "Laporan_Tugas_Besar_AKA_BST_Revisi.docx"

# Palet warna
HEX_PRIMARY = "0D5C63"
HEX_BORDER = "C9D2D7"
HEX_ROW_ALT = "F5F8F8"
HEX_CODE_BG = "F4F6F8"
HEX_CODE_BORDER = "D0D7DE"

RGB_DARK = RGBColor(0x11, 0x11, 0x11)
RGB_MUTED = RGBColor(0x44, 0x44, 0x44)
RGB_WHITE = RGBColor(0xFF, 0xFF, 0xFF)
RGB_DANGER = RGBColor(0xB9, 0x1C, 0x1C)
RGB_LINK = RGBColor(0x11, 0x55, 0xCC)

FONT_BODY = "Times New Roman"
FONT_TABLE = "Calibri"
FONT_CODE = "Consolas"


def load_benchmark_rows() -> dict[tuple[str, str, int], dict[str, str]]:
    data: dict[tuple[str, str, int], dict[str, str]] = {}
    with BENCH_CSV.open("r", encoding="utf-8", newline="") as f:
        for row in csv.DictReader(f):
            key = (row["scenario"], row["traversal"], int(row["n"]))
            data[key] = row
    return data


def fmt_int(val: int) -> str:
    return f"{val:,}".replace(",", ".")


def fmt_dec(val: float, digits: int = 5) -> str:
    return f"{val:.{digits}f}".replace(".", ",")


def generate_telkom_logo(output_path: Path) -> None:
    """Membuat ilustrasi emblem Telkom University resolusi tinggi untuk sampul."""
    fig, ax = plt.subplots(figsize=(3.2, 3.6), dpi=300)
    ax.set_xlim(0, 10)
    ax.set_ylim(0, 11.2)
    ax.axis("off")
    fig.patch.set_alpha(0.0)
    ax.patch.set_alpha(0.0)

    # Buku terbuka merah di atas
    left_wing = patches.Polygon(
        [(2.6, 9.7), (4.95, 9.25), (4.95, 8.2), (2.75, 8.6)],
        closed=True,
        facecolor="#D71920",
        edgecolor="none",
    )
    right_wing = patches.Polygon(
        [(7.4, 9.7), (5.05, 9.25), (5.05, 8.2), (7.25, 8.6)],
        closed=True,
        facecolor="#A6192E",
        edgecolor="none",
    )
    ax.add_patch(left_wing)
    ax.add_patch(right_wing)

    # Huruf U abu-abu bergaya perisai
    outer_u = patches.FancyBboxPatch(
        (3.15, 4.75),
        3.7,
        3.25,
        boxstyle="round,pad=0.05,rounding_size=1.35",
        facecolor="#808285",
        edgecolor="none",
    )
    # Tutup lengkungan atas agar flat di bagian atas U
    top_bar_l = patches.Rectangle((3.10, 6.7), 1.3, 1.35, facecolor="#808285", edgecolor="none")
    top_bar_r = patches.Rectangle((5.60, 6.7), 1.3, 1.35, facecolor="#808285", edgecolor="none")
    inner_cut = patches.FancyBboxPatch(
        (4.35, 5.85),
        1.3,
        2.35,
        boxstyle="round,pad=0.05,rounding_size=0.55",
        facecolor="white",
        edgecolor="none",
    )
    inner_top_cut = patches.Rectangle((4.30, 7.1), 1.4, 1.2, facecolor="white", edgecolor="none")

    for p in (outer_u, top_bar_l, top_bar_r, inner_cut, inner_top_cut):
        ax.add_patch(p)

    # Aksen sisi kanan gelap pada perisai U
    accent_r = patches.Rectangle((5.75, 6.0), 1.15, 2.05, facecolor="#58595B", edgecolor="none", alpha=0.45)
    ax.add_patch(accent_r)

    # Teks Telkom University
    ax.text(
        5.0,
        3.35,
        "Telkom",
        ha="center",
        va="center",
        fontsize=34,
        fontweight="bold",
        color="#3D3935",
        family="DejaVu Sans",
    )
    ax.text(
        5.0,
        1.85,
        "University",
        ha="center",
        va="center",
        fontsize=24,
        fontweight="normal",
        color="#58595B",
        family="DejaVu Sans",
    )

    fig.savefig(output_path, dpi=300, bbox_inches="tight", pad_inches=0.05, transparent=True)
    plt.close(fig)


def generate_3traversal_chart(data: dict[tuple[str, str, int], dict[str, str]], output_path: Path) -> None:
    """Membuat grafik batang perbandingan Preorder, Inorder, Postorder pada n = 10.000."""
    fig, axes = plt.subplots(1, 2, figsize=(10.5, 4.0), dpi=300)
    traversals = ["inorder", "preorder", "postorder"]
    labels = ["Inorder", "Preorder", "Postorder"]
    x = np.arange(len(labels))
    w = 0.34

    panels = [
        ("balanced", "Balanced BST (h = 14, n = 10.000)"),
        ("skewed", "Skewed BST (h = 10.000, n = 10.000)"),
    ]

    for ax, (scen, title) in zip(axes, panels):
        iter_vals = [float(data[(scen, t, 10000)]["iterative_ms"]) for t in traversals]
        rec_vals = [float(data[(scen, t, 10000)]["recursive_ms"]) for t in traversals]

        b1 = ax.bar(x - w / 2, iter_vals, width=w, label="Iteratif (Explicit Stack)", color="#0D5C63")
        b2 = ax.bar(x + w / 2, rec_vals, width=w, label="Rekursif (Call Stack)", color="#D96B27")

        for bar in b1:
            h = bar.get_height()
            ax.text(bar.get_x() + bar.get_width() / 2, h + 0.08, f"{h:.2f}".replace(".", ","),
                    ha="center", va="bottom", fontsize=8.5, fontweight="bold", color="#0D5C63")
        for bar in b2:
            h = bar.get_height()
            ax.text(bar.get_x() + bar.get_width() / 2, h + 0.08, f"{h:.2f}".replace(".", ","),
                    ha="center", va="bottom", fontsize=8.5, fontweight="bold", color="#D96B27")

        ax.set_title(title, fontsize=10.5, fontweight="bold", color="#152229", pad=10)
        ax.set_xticks(x)
        ax.set_xticklabels(labels, fontsize=9.5)
        ax.set_ylabel("Running Time Rata-rata (ms)", fontsize=9.5)
        ax.set_ylim(0, max(max(iter_vals), max(rec_vals)) * 1.22)
        ax.grid(axis="y", linestyle="--", alpha=0.35)
        ax.spines["top"].set_visible(False)
        ax.spines["right"].set_visible(False)
        ax.legend(frameon=False, fontsize=8.5, loc="upper left")

    fig.suptitle(
        "Perbandingan Running Time Tiga Jenis Traversal pada n = 10.000 (tourism_rating.csv)",
        fontsize=11.5,
        fontweight="bold",
        color="#0D5C63",
        y=1.02,
    )
    plt.tight_layout()
    fig.savefig(output_path, dpi=300, bbox_inches="tight")
    plt.close(fig)


# =============================================================================
# Helper XML python-docx
# =============================================================================
def set_cell_shading(cell, fill_hex: str) -> None:
    shading = parse_xml(f'<w:shd {nsdecls("w")} w:fill="{fill_hex}"/>')
    cell._tc.get_or_add_tcPr().append(shading)


def set_cell_margins(cell, top=65, bottom=65, left=90, right=90) -> None:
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
        f'  <w:top w:val="single" w:sz="6" w:space="0" w:color="{HEX_PRIMARY}"/>'
        f'  <w:bottom w:val="single" w:sz="8" w:space="0" w:color="{HEX_PRIMARY}"/>'
        f'  <w:insideH w:val="single" w:sz="4" w:space="0" w:color="{color_hex}"/>'
        f'  <w:left w:val="none"/>'
        f'  <w:right w:val="none"/>'
        f'  <w:insideV w:val="none"/>'
        f"</w:tblBorders>"
    )
    tblPr.append(borders)


def prevent_row_split(row) -> None:
    trPr = row._tr.get_or_add_trPr()
    trPr.append(OxmlElement("w:cantSplit"))


def repeat_header_row(row) -> None:
    trPr = row._tr.get_or_add_trPr()
    trPr.append(OxmlElement("w:tblHeader"))


def set_col_widths(table, widths_cm: list[float]) -> None:
    table.autofit = False
    for row in table.rows:
        for idx, w in enumerate(widths_cm):
            row.cells[idx].width = Cm(w)


def add_chapter_heading(doc: Document, text: str) -> None:
    p = doc.add_paragraph()
    p.alignment = WD_ALIGN_PARAGRAPH.LEFT
    p.paragraph_format.space_before = Pt(14)
    p.paragraph_format.space_after = Pt(6)
    p.paragraph_format.keep_with_next = True
    r = p.add_run(text)
    r.font.name = FONT_BODY
    r.font.size = Pt(12)
    r.bold = True
    r.font.color.rgb = RGB_DARK


def add_sub_heading(doc: Document, text: str, space_before: float = 10) -> None:
    p = doc.add_paragraph()
    p.alignment = WD_ALIGN_PARAGRAPH.LEFT
    p.paragraph_format.left_indent = Cm(0.5)
    p.paragraph_format.space_before = Pt(space_before)
    p.paragraph_format.space_after = Pt(4)
    p.paragraph_format.keep_with_next = True
    r = p.add_run(text)
    r.font.name = FONT_BODY
    r.font.size = Pt(11.5)
    r.bold = True
    r.font.color.rgb = RGB_DARK


def add_body_paragraph(
    doc: Document,
    text: str,
    first_line_indent_cm: float = 0.8,
    left_indent_cm: float = 0.5,
    space_after: float = 6,
    italic: bool = False,
    bold: bool = False,
    align=WD_ALIGN_PARAGRAPH.JUSTIFY,
) -> None:
    p = doc.add_paragraph()
    p.alignment = align
    p.paragraph_format.left_indent = Cm(left_indent_cm)
    p.paragraph_format.first_line_indent = Cm(first_line_indent_cm)
    p.paragraph_format.space_before = Pt(0)
    p.paragraph_format.space_after = Pt(space_after)
    p.paragraph_format.line_spacing = 1.15
    r = p.add_run(text)
    r.font.name = FONT_BODY
    r.font.size = Pt(11.5)
    r.italic = italic
    r.bold = bold
    r.font.color.rgb = RGB_DARK


def add_analysis_point(doc: Document, title: str, body: str) -> None:
    """Menambahkan sub-poin analisis (- Judul + paragraf isi) dengan keep_with_next agar tidak terpisah halaman."""
    p_title = doc.add_paragraph()
    p_title.alignment = WD_ALIGN_PARAGRAPH.LEFT
    p_title.paragraph_format.left_indent = Cm(1.2)
    p_title.paragraph_format.first_line_indent = Cm(-0.45)
    p_title.paragraph_format.space_before = Pt(3)
    p_title.paragraph_format.space_after = Pt(2)
    p_title.paragraph_format.line_spacing = 1.15
    p_title.paragraph_format.keep_with_next = True
    r1 = p_title.add_run("-   " + title)
    r1.font.name = FONT_BODY
    r1.font.size = Pt(11.5)
    r1.font.color.rgb = RGB_DARK

    p_body = doc.add_paragraph()
    p_body.alignment = WD_ALIGN_PARAGRAPH.JUSTIFY
    p_body.paragraph_format.left_indent = Cm(1.2)
    p_body.paragraph_format.space_before = Pt(0)
    p_body.paragraph_format.space_after = Pt(5)
    p_body.paragraph_format.line_spacing = 1.15
    r2 = p_body.add_run(body)
    r2.font.name = FONT_BODY
    r2.font.size = Pt(11.5)
    r2.font.color.rgb = RGB_DARK


def add_code_block(doc: Document, title: str, code_text: str) -> None:
    p_cap = doc.add_paragraph()
    p_cap.alignment = WD_ALIGN_PARAGRAPH.LEFT
    p_cap.paragraph_format.left_indent = Cm(0.5)
    p_cap.paragraph_format.space_before = Pt(6)
    p_cap.paragraph_format.space_after = Pt(2)
    p_cap.paragraph_format.keep_with_next = True
    rc = p_cap.add_run(title)
    rc.font.name = FONT_BODY
    rc.font.size = Pt(10.5)
    rc.bold = True
    rc.font.color.rgb = RGB_DARK

    tbl = doc.add_table(rows=1, cols=1)
    tbl.alignment = WD_TABLE_ALIGNMENT.CENTER
    cell = tbl.cell(0, 0)
    cell.width = Cm(15.0)
    set_cell_shading(cell, HEX_CODE_BG)
    set_cell_margins(cell, top=80, bottom=80, left=140, right=120)
    prevent_row_split(tbl.rows[0])

    tcPr = cell._tc.get_or_add_tcPr()
    tcBorders = parse_xml(
        f'<w:tcBorders {nsdecls("w")}>'
        f'  <w:top w:val="single" w:sz="4" w:space="0" w:color="{HEX_CODE_BORDER}"/>'
        f'  <w:bottom w:val="single" w:sz="4" w:space="0" w:color="{HEX_CODE_BORDER}"/>'
        f'  <w:left w:val="single" w:sz="16" w:space="0" w:color="{HEX_PRIMARY}"/>'
        f'  <w:right w:val="single" w:sz="4" w:space="0" w:color="{HEX_CODE_BORDER}"/>'
        f"</w:tcBorders>"
    )
    tcPr.append(tcBorders)

    p = cell.paragraphs[0]
    p.alignment = WD_ALIGN_PARAGRAPH.LEFT
    p.paragraph_format.space_before = Pt(0)
    p.paragraph_format.space_after = Pt(0)
    p.paragraph_format.line_spacing = 1.08
    r = p.add_run(code_text.strip("\n"))
    r.font.name = FONT_CODE
    r.font.size = Pt(8.8)
    r.font.color.rgb = RGB_DARK


def add_styled_table(
    doc: Document,
    headers: list[str],
    rows: list[list[str]],
    widths_cm: list[float],
    alignments: list[int],
    danger_col_idx: int | None = None,
) -> None:
    tbl = doc.add_table(rows=1 + len(rows), cols=len(headers))
    tbl.alignment = WD_TABLE_ALIGNMENT.CENTER
    set_table_borders(tbl)

    # Header row
    hdr_row = tbl.rows[0]
    repeat_header_row(hdr_row)
    prevent_row_split(hdr_row)
    for j, text in enumerate(headers):
        cell = hdr_row.cells[j]
        set_cell_shading(cell, HEX_PRIMARY)
        set_cell_margins(cell, top=75, bottom=75, left=70, right=70)
        cell.vertical_alignment = WD_ALIGN_VERTICAL.CENTER
        p = cell.paragraphs[0]
        p.alignment = alignments[j]
        p.paragraph_format.space_before = Pt(0)
        p.paragraph_format.space_after = Pt(0)
        p.paragraph_format.line_spacing = 1.05
        r = p.add_run(text)
        r.font.name = FONT_TABLE
        r.font.size = Pt(8.8)
        r.bold = True
        r.font.color.rgb = RGB_WHITE

    # Body rows
    for i, row_vals in enumerate(rows):
        row = tbl.rows[i + 1]
        prevent_row_split(row)
        bg = HEX_ROW_ALT if i % 2 == 1 else "FFFFFF"
        for j, val in enumerate(row_vals):
            cell = row.cells[j]
            set_cell_shading(cell, bg)
            set_cell_margins(cell, top=55, bottom=55, left=70, right=70)
            cell.vertical_alignment = WD_ALIGN_VERTICAL.CENTER
            p = cell.paragraphs[0]
            p.alignment = alignments[j]
            p.paragraph_format.space_before = Pt(0)
            p.paragraph_format.space_after = Pt(0)
            p.paragraph_format.line_spacing = 1.05
            r = p.add_run(val)
            r.font.name = FONT_TABLE
            r.font.size = Pt(8.8)
            is_danger = (
                danger_col_idx is not None
                and j == danger_col_idx
                and "Overflow" in val
            )
            r.bold = is_danger or (j == 0 and val in ("10.000", "Balanced (h=14)", "Skewed (h=10.000)"))
            r.font.color.rgb = RGB_DANGER if is_danger else RGB_DARK

    set_col_widths(tbl, widths_cm)


def add_figure(doc: Document, img_path: Path, width_cm: float, caption: str) -> None:
    p_img = doc.add_paragraph()
    p_img.alignment = WD_ALIGN_PARAGRAPH.CENTER
    p_img.paragraph_format.space_before = Pt(8)
    p_img.paragraph_format.space_after = Pt(3)
    p_img.paragraph_format.keep_with_next = True
    p_img.add_run().add_picture(str(img_path), width=Cm(width_cm))

    p_cap = doc.add_paragraph()
    p_cap.alignment = WD_ALIGN_PARAGRAPH.CENTER
    p_cap.paragraph_format.space_before = Pt(0)
    p_cap.paragraph_format.space_after = Pt(10)
    p_cap.paragraph_format.line_spacing = 1.1
    r = p_cap.add_run(caption)
    r.font.name = FONT_BODY
    r.font.size = Pt(10)
    r.italic = True
    r.font.color.rgb = RGB_MUTED


def add_page_number_footer(section) -> None:
    section.different_first_page_header_footer = True
    footer = section.footer
    p = footer.paragraphs[0]
    p.alignment = WD_ALIGN_PARAGRAPH.CENTER
    r = p.add_run("Halaman ")
    r.font.name = FONT_BODY
    r.font.size = Pt(9.5)
    r.font.color.rgb = RGB_MUTED
    fld = parse_xml(f'<w:fldSimple {nsdecls("w")} w:instr="PAGE"/>')
    p._p.append(fld)


def build_document() -> None:
    data = load_benchmark_rows()
    generate_telkom_logo(LOGO_PNG)
    generate_3traversal_chart(data, CHART_3TRAV_PNG)

    doc = Document()

    # Pengaturan halaman A4 & margin standar akademis 2.54 cm
    sec = doc.sections[0]
    sec.page_width = Cm(21.0)
    sec.page_height = Cm(29.7)
    sec.top_margin = Cm(2.54)
    sec.bottom_margin = Cm(2.54)
    sec.left_margin = Cm(2.54)
    sec.right_margin = Cm(2.54)
    add_page_number_footer(sec)

    # =========================================================================
    # HALAMAN 1: SAMPUL (COVER)
    # =========================================================================
    p_title = doc.add_paragraph()
    p_title.alignment = WD_ALIGN_PARAGRAPH.CENTER
    p_title.paragraph_format.space_before = Pt(12)
    p_title.paragraph_format.space_after = Pt(28)
    p_title.paragraph_format.line_spacing = 1.3
    rt = p_title.add_run(
        "Perbandingan Running Time Algoritma Iteratif dan Rekursif\n"
        "pada Traversal Preorder, Inorder, dan Postorder untuk\n"
        "Penyusunan Data Destinasi Wisata ke dalam Binary Search Tree\n"
        "Berdasarkan Rating"
    )
    rt.font.name = FONT_BODY
    rt.font.size = Pt(14)
    rt.bold = True
    rt.font.color.rgb = RGB_DARK

    p_oleh = doc.add_paragraph()
    p_oleh.alignment = WD_ALIGN_PARAGRAPH.CENTER
    p_oleh.paragraph_format.space_before = Pt(6)
    p_oleh.paragraph_format.space_after = Pt(10)
    ro = p_oleh.add_run("Oleh:")
    ro.font.name = FONT_BODY
    ro.font.size = Pt(12)
    ro.bold = True

    members = [
        "1.  Ahmad Aldiansyah - 103012500116",
        "2.  Haekal Catur Pratama - 103012500215",
        "3.  Ahmad Rifki Dwi Putra Singgih - 103012530057",
    ]
    for m in members:
        pm = doc.add_paragraph()
        pm.alignment = WD_ALIGN_PARAGRAPH.CENTER
        pm.paragraph_format.space_before = Pt(0)
        pm.paragraph_format.space_after = Pt(6)
        rm = pm.add_run(m)
        rm.font.name = FONT_BODY
        rm.font.size = Pt(12)
        rm.bold = True

    meta_lines = [
        ("Mata Kuliah: Analisis Kompleksitas Algoritma", 30, 6),
        ("Kelas: IF-49-11", 0, 6),
        ("Kode Dosen: OAS", 0, 26),
    ]
    for text, sb, sa in meta_lines:
        p = doc.add_paragraph()
        p.alignment = WD_ALIGN_PARAGRAPH.CENTER
        p.paragraph_format.space_before = Pt(sb)
        p.paragraph_format.space_after = Pt(sa)
        r = p.add_run(text)
        r.font.name = FONT_BODY
        r.font.size = Pt(12)

    p_logo = doc.add_paragraph()
    p_logo.alignment = WD_ALIGN_PARAGRAPH.CENTER
    p_logo.paragraph_format.space_before = Pt(8)
    p_logo.paragraph_format.space_after = Pt(28)
    p_logo.add_run().add_picture(str(LOGO_PNG), width=Cm(5.0))

    footer_lines = [
        "PROGRAM STUDI S1 INFORMATIKA",
        "TELKOM UNIVERSITY",
        "2026",
    ]
    for fl in footer_lines:
        p = doc.add_paragraph()
        p.alignment = WD_ALIGN_PARAGRAPH.CENTER
        p.paragraph_format.space_before = Pt(0)
        p.paragraph_format.space_after = Pt(6)
        r = p.add_run(fl)
        r.font.name = FONT_BODY
        r.font.size = Pt(13)
        r.bold = True

    doc.add_page_break()

    # =========================================================================
    # BAB 1. DESKRIPSI STUDI KASUS PERMASALAHAN
    # =========================================================================
    add_chapter_heading(doc, "1.   Deskripsi Studi Kasus Permasalahan")

    add_body_paragraph(
        doc,
        "Indonesia memiliki ribuan destinasi wisata yang tersebar di berbagai daerah. Wisatawan sering ingin "
        "mencari destinasi dengan tingkat rating tertentu, misalnya destinasi dengan rating minimal 3,5, tetapi "
        "pencarian pada daftar biasa membutuhkan waktu yang bertambah seiring banyaknya data. Setiap pencarian "
        "harus memeriksa seluruh elemen dari awal hingga akhir, sehingga waktunya bertumbuh secara linear terhadap "
        "jumlah data.",
    )
    add_body_paragraph(
        doc,
        "Studi kasus ini menggunakan berkas tourism_rating.csv dari Indonesia Tourism Destination Dataset (Kaggle). "
        "Berkas tersebut berisi 10.000 baris penilaian dari 300 wisatawan terhadap 437 destinasi wisata unik "
        "(Place_Id), dengan rating berupa bilangan bulat 1 sampai 5. Setiap penilaian disimpan sebagai node dalam "
        "Binary Search Tree (BST) dengan rating sebagai kunci. Karena rating hanya memiliki lima nilai dan banyak "
        "baris memiliki rating yang sama, kunci dibuat dalam bentuk komposit (Rating, Record_Id) agar setiap node "
        "tetap unik dan sifat urutan BST tetap terjaga.",
    )
    add_body_paragraph(
        doc,
        "Untuk membandingkan algoritma pada kondisi yang berbeda, pengujian menggunakan tiga bentuk pohon dari "
        "data yang sama. Pada skenario best case, data disisipkan dimulai dari nilai median sehingga pohon yang "
        "terbentuk seimbang. Keseimbangan ini dibentuk saat penyisipan awal dan tidak dijaga secara otomatis pada "
        "penyisipan berikutnya. Pada skenario average case, data disisipkan sesuai urutan baris asli dalam berkas "
        "CSV. Pada skenario worst case, data disisipkan dalam urutan rating yang sudah terurut sehingga pohon "
        "menjadi miring. Pengujian untuk ukuran input n = 1 sampai n = 10.000 seluruhnya menggunakan data asli, "
        "sehingga tidak diperlukan data sintetis.",
    )

    # =========================================================================
    # BAB 2. DESKRIPSI ALGORITMA ITERATIF DAN REKURSIF
    # =========================================================================
    add_chapter_heading(doc, "2.   Deskripsi Algoritma Iteratif dan Rekursif")

    add_body_paragraph(
        doc,
        "Permasalahan dalam studi kasus ini adalah menyusun data destinasi wisata ke dalam Binary Search Tree "
        "(BST) berdasarkan rating, agar pencarian destinasi dengan rating tertentu dapat dilakukan lebih cepat. "
        "Setelah data tersusun, algoritma traversal pohon biner digunakan untuk menelusuri seluruh isi pohon. "
        "Traversal ini dibutuhkan untuk menampilkan atau memverifikasi seluruh destinasi yang tersimpan dalam pohon.",
    )
    add_body_paragraph(
        doc,
        "Traversal pohon biner adalah proses mengunjungi setiap node tepat satu kali dalam urutan tertentu. "
        "Terdapat tiga urutan yang dibandingkan, yaitu preorder, inorder, dan postorder. Preorder mengunjungi "
        "akar, subtree kiri, lalu subtree kanan. Inorder mengunjungi subtree kiri, akar, lalu subtree kanan. "
        "Postorder mengunjungi subtree kiri, subtree kanan, lalu akar. Pada BST, inorder menghasilkan daftar "
        "destinasi yang terurut menaik berdasarkan rating, sehingga cocok digunakan untuk menampilkan seluruh "
        "destinasi dari rating terendah ke tertinggi.",
    )
    add_body_paragraph(
        doc,
        "Setiap urutan diimplementasikan dalam dua versi. Versi rekursif memanggil dirinya sendiri untuk setiap "
        "subtree, sehingga setiap pemanggilan disimpan pada call stack sistem dan kedalaman rekursi bergantung "
        "pada tinggi pohon. Versi iteratif menggunakan stack eksplisit yang dikelola sendiri oleh program. Pada "
        "preorder, akar dimasukkan ke stack dan anak kanan didorong lebih dulu agar anak kiri diproses terlebih "
        "dahulu. Pada inorder, program turun ke kiri sambil menyimpan node di stack, lalu memproses node dan "
        "berpindah ke kanan. Pada postorder, versi iteratif menggunakan satu stack dan sebuah pointer lastVisited. "
        "Program menelusuri ke kiri sambil menyimpan node di stack. Jika anak kanan dari puncak stack ada dan belum "
        "dikunjungi, program berpindah ke anak kanan tersebut. Jika tidak, akar diproses, ditandai sebagai "
        "lastVisited, lalu di-pop dari stack.",
    )
    add_body_paragraph(
        doc,
        "Pencarian destinasi dengan rating tertentu tidak memerlukan traversal penuh. Pencarian dilakukan dengan "
        "menelusuri BST dari akar dan membandingkan rating pada setiap node, sehingga waktunya bergantung pada "
        "tinggi pohon, yaitu O(h). Dengan demikian, traversal digunakan untuk menampilkan atau memverifikasi isi "
        "pohon, sedangkan struktur BST yang mempercepat pencarian.",
    )
    add_body_paragraph(
        doc,
        "Pengukuran running time dilakukan dengan mencatat waktu eksekusi traversal saja, tidak termasuk "
        "pembangunan pohon, menggunakan perf_counter_ns() pada skrip benchmark Python (benchmark/bst_benchmark.py). "
        "Setiap pengukuran dihitung rata-ratanya dari beberapa kali pengulangan sesuai ukuran masukan, yaitu "
        "400 kali untuk n ≤ 20, 150 kali untuk n ≤ 200, 40 kali untuk n ≤ 1.000, 15 kali untuk n ≤ 5.000, dan "
        "7 kali untuk n = 10.000. Selain benchmark Python, kebenaran hasil dan perilaku traversal juga diverifikasi "
        "secara real-time pada aplikasi web interaktif berbasis JavaScript (web/index.html) dengan jumlah "
        "pengulangan adaptif setelah tahap warm-up, sehingga waktu mikrodetik tetap dapat terbaca dengan akurat.",
    )

    add_body_paragraph(
        doc,
        "Implementasi kode referensi pada bahasa C++ disusun mengikuti struktur proyek modular Code::Blocks "
        "yang terdiri atas tiga berkas terpisah, yaitu list.h (deklarasi struktur data dan prototipe fungsi), "
        "list.cpp (implementasi primitif BST, Explicit Stack manual berbasis linked list di memori heap, serta "
        "algoritma traversal iteratif dan rekursif), dan main.cpp (program utama). Sesuai ketentuan perkuliahan, "
        "pustaka standar yang disertakan dibatasi hanya menggunakan #include <iostream> serta header proyek "
        "#include \"list.h\" tanpa memakai kontainer STL seperti <stack> maupun <vector>.",
    )

    add_code_block(
        doc,
        "Kode Program 2.1 File Header list.h — Struktur Node BST, Explicit Stack, dan Prototipe (C++ Code::Blocks)",
        """#ifndef LIST_H_INCLUDED
#define LIST_H_INCLUDED

#include <iostream>
using namespace std;

struct infotype {
    int rating;
    int recordId;
    int placeId;
};

typedef struct Node *adrNode;
struct Node {
    infotype info;
    adrNode left;
    adrNode right;
};

// Explicit Stack manual berbasis Linked List (memori heap, tanpa <stack>)
typedef struct StackElmt *adrStack;
struct StackElmt {
    adrNode data;
    adrStack next;
};

struct Stack {
    adrStack top;
};

// Primitif BST & Explicit Stack
adrNode createNode(int rating, int recordId, int placeId);
int compareKey(infotype a, infotype b);
void insertBST(adrNode &root, adrNode p);
void visitNode(adrNode p);
void createStack(Stack &S);
bool isEmptyStack(Stack S);
void push(Stack &S, adrNode p);
adrNode pop(Stack &S);
adrNode peek(Stack S);

// Traversal Iteratif & Rekursif
void inorderIterative(adrNode root);
void preorderIterative(adrNode root);
void postorderIterative(adrNode root);
void inorderRecursive(adrNode root);
void preorderRecursive(adrNode root);
void postorderRecursive(adrNode root);

#endif // LIST_H_INCLUDED""",
    )

    add_code_block(
        doc,
        "Kode Program 2.2 File list.cpp — Primitif Kunci Komposit, Explicit Stack, dan Traversal Iteratif (C++ Code::Blocks)",
        """#include "list.h"

int compareKey(infotype a, infotype b) {
    if (a.rating != b.rating) return a.rating - b.rating;
    return a.recordId - b.recordId;
}

void createStack(Stack &S) { S.top = NULL; }
bool isEmptyStack(Stack S) { return S.top == NULL; }

void push(Stack &S, adrNode p) {
    adrStack elm = new StackElmt;
    elm->data = p;
    elm->next = S.top;
    S.top = elm;
}

adrNode pop(Stack &S) {
    if (isEmptyStack(S)) return NULL;
    adrStack elm = S.top;
    adrNode val = elm->data;
    S.top = elm->next;
    delete elm;
    return val;
}

adrNode peek(Stack S) {
    return isEmptyStack(S) ? NULL : S.top->data;
}

// 1. Inorder Iteratif — O(n) waktu, O(h) ruang heap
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

// 2. Preorder Iteratif — O(n) waktu, O(h) ruang heap
void preorderIterative(adrNode root) {
    if (root == NULL) return;
    Stack S;
    createStack(S);
    push(S, root);
    while (!isEmptyStack(S)) {
        adrNode curr = pop(S);
        visitNode(curr);
        if (curr->right != NULL) push(S, curr->right);
        if (curr->left  != NULL) push(S, curr->left);
    }
}

// 3. Postorder Iteratif (1-Stack + lastVisited) — O(n) waktu, O(h) ruang heap
void postorderIterative(adrNode root) {
    Stack S;
    createStack(S);
    adrNode curr = root;
    adrNode lastVisited = NULL;
    while (curr != NULL || !isEmptyStack(S)) {
        if (curr != NULL) {
            push(S, curr);
            curr = curr->left;
        } else {
            adrNode topNode = peek(S);
            if (topNode->right != NULL && lastVisited != topNode->right) {
                curr = topNode->right;
            } else {
                visitNode(topNode);
                lastVisited = topNode;
                pop(S);
            }
        }
    }
}""",
    )

    add_code_block(
        doc,
        "Kode Program 2.3 File list.cpp (Lanjutan) & main.cpp — Traversal Rekursif dan Program Utama (C++ Code::Blocks)",
        """// --- Lanjutan list.cpp: Traversal Rekursif (Implicit Call Stack) ---
// 1. Inorder Rekursif — T(n) = T(k) + T(n - k - 1) + c = Θ(n)
void inorderRecursive(adrNode root) {
    if (root == NULL) return;
    inorderRecursive(root->left);
    visitNode(root);
    inorderRecursive(root->right);
}

// 2. Preorder Rekursif — T(n) = T(k) + T(n - k - 1) + c = Θ(n)
void preorderRecursive(adrNode root) {
    if (root == NULL) return;
    visitNode(root);
    preorderRecursive(root->left);
    preorderRecursive(root->right);
}

// 3. Postorder Rekursif — T(n) = T(k) + T(n - k - 1) + c = Θ(n)
void postorderRecursive(adrNode root) {
    if (root == NULL) return;
    postorderRecursive(root->left);
    postorderRecursive(root->right);
    visitNode(root);
}

// --- File: main.cpp ---
#include "list.h"

int main() {
    adrNode root = NULL;
    insertBST(root, createNode(3, 1, 179));
    insertBST(root, createNode(2, 2, 344));
    insertBST(root, createNode(5, 3, 5));
    insertBST(root, createNode(3, 4, 373));

    cout << "Inorder Iteratif : "; inorderIterative(root); cout << endl;
    cout << "Inorder Rekursif : "; inorderRecursive(root); cout << endl;
    return 0;
}""",
    )

    add_body_paragraph(
        doc,
        "Secara teoretis, kedua versi traversal memiliki kompleksitas waktu asimtotik Θ(n) ∈ O(n) karena setiap "
        "dari n node dikunjungi tepat satu kali. Pada versi iteratif, setiap node di-push tepat satu kali dan "
        "di-pop tepat satu kali ke dalam explicit stack (pada Postorder 1-stack, setiap node di-peek paling banyak "
        "dua kali), sehingga T_iter(n) = (c1 + c2 + c3)n = Θ(n) dengan kompleksitas ruang S_iter(n) = O(h) di "
        "memori heap. Pada versi rekursif, jika suatu pohon berukuran n memiliki k node di subpohon kiri dan "
        "(n − k − 1) node di subpohon kanan (0 ≤ k ≤ n − 1), relasi rekurensinya adalah T(0) = c0 dan "
        "T(n) = T(k) + T(n − k − 1) + c. Dengan metode substitusi T(m) = (c + c0)m + c0, diperoleh "
        "T(n) = [(c + c0)k + c0] + [(c + c0)(n − k − 1) + c0] + c = (c + c0)n + c0 = Θ(n). Perbedaan utama kedua "
        "pendekatan terletak pada penggunaan ruang O(h) (call stack pada versi rekursif vs explicit stack pada "
        "versi iteratif) serta konstanta overhead pemanggilan fungsi.",
        space_after=8,
    )

    # =========================================================================
    # BAB 3. ANALISIS PERBANDINGAN KEDUA ALGORITMA
    # =========================================================================
    add_chapter_heading(doc, "3.   Analisis Perbandingan Kedua Algoritma")

    add_sub_heading(doc, "3.1 Perbandingan Umum (Pertumbuhan Linear O(n) dan Konsistensi Kecepatan)")
    add_analysis_point(
        doc,
        "Pertumbuhan Linear Θ(n)",
        "Baik algoritma iteratif maupun rekursif menunjukkan tren pertumbuhan waktu eksekusi yang linear terhadap "
        "ukuran masukan n, sesuai dengan kompleksitas waktu asimtotik O(n). Pada Balanced BST Inorder, peningkatan "
        "jumlah node sebesar 10× dari n = 1.000 ke n = 10.000 menaikkan waktu eksekusi iteratif dari 0,17182 ms "
        "menjadi 1,39213 ms (≈ 8,1×), dan rekursif dari 0,17499 ms menjadi 1,87144 ms (≈ 10,7×).",
    )
    add_analysis_point(
        doc,
        "Konsistensi Kecepatan",
        "Secara keseluruhan, algoritma iteratif konsisten lebih cepat pada hampir semua skenario dengan keunggulan "
        "1,34× hingga 3,19× pada n = 10.000 (misalnya Inorder Balanced 1,39 ms vs 1,87 ms; Inorder Skewed 1,74 ms "
        "vs 3,96 ms; dan Preorder Skewed 1,36 ms vs 4,33 ms, sebagaimana dirangkum pada Tabel 4.3).",
    )
    add_analysis_point(
        doc,
        "Pengecualian Khusus (Postorder pada Balanced BST)",
        "Pada Balanced BST (h = 14, n = 10.000), Postorder Rekursif (2,1575 ms) sedikit lebih cepat dibanding "
        "Postorder Iteratif 1-stack (2,7906 ms, rasio 0,77×). Namun begitu pohon menjadi miring (Skewed BST, "
        "h = 10.000), Postorder Iteratif kembali unggul 1,81× lebih cepat (2,2090 ms vs 4,0028 ms).",
    )

    add_sub_heading(doc, "3.2 Penyebab Perbedaan (Overhead Pemanggilan Fungsi vs Explicit Stack)")
    add_analysis_point(
        doc,
        "Overhead Rekursif",
        "Setiap kunjungan node pada versi rekursif menimbulkan pemanggilan fungsi baru yang harus mengalokasikan "
        "dan membebaskan activation frame (menyimpan alamat kembali, parameter, dan variabel lokal) pada call "
        "stack. Biaya konstan per node inilah yang membuat kurva rekursif lebih curam meskipun kelas asimtotiknya "
        "sama-sama Θ(n).",
    )
    add_analysis_point(
        doc,
        "Efisiensi Iteratif",
        "Versi iteratif hanya menggunakan perulangan while dengan struktur explicit stack (array/list di memori "
        "heap) yang melakukan operasi push dan pop sederhana tanpa alokasi frame fungsi.",
    )
    add_analysis_point(
        doc,
        "Alasan Postorder Iteratif Lebih Lambat di Pohon Seimbang",
        "Implementasi Postorder Iteratif 1-stack membutuhkan operasi peek pada elemen puncak stack serta pengecekan "
        "pointer lastVisited di setiap iterasi. Saat pohon dangkal (h = 14), biaya logika tambahan ini sedikit "
        "lebih besar daripada overhead rekursi; tetapi saat kedalaman pohon membesar, biaya call stack rekursi "
        "mendominasi sehingga iteratif jauh lebih cepat.",
    )

    add_sub_heading(doc, "3.3 Pengaruh Bentuk Pohon (Balanced vs Urutan Asli CSV vs Skewed)")
    add_analysis_point(
        doc,
        "Best Case (Balanced BST, h = ⌊log₂ n⌋ + 1)",
        "Untuk n = 10.000, tinggi pohon hanya h = 14. Kedua algoritma berjalan aman dengan kebutuhan ruang sangat "
        "kecil (O(log n): 13–14 frame).",
    )
    add_analysis_point(
        doc,
        "Average Case (Urutan Asli tourism_rating.csv)",
        "Meskipun data tidak diurutkan secara eksplisit, Place_Ratings hanya memiliki 5 nilai diskrit (1–5) "
        "sementara record_id naik monoton (1..10.000). Akibatnya, penyisipan langsung membentuk 5 rantai panjang "
        "ke kanan dengan tinggi pohon mencapai h = 1.123 pada n = 5.000 dan h = 2.109 pada n = 10.000. Dampaknya, "
        "versi rekursif sudah mengalami RecursionError pada batas default Python (1.000) mulai n = 5.000, sedangkan "
        "versi iteratif Inorder hanya memakai max_stack = 3 dan berjalan 2,10× lebih cepat.",
    )
    add_analysis_point(
        doc,
        "Worst Case (Skewed BST, Rating Terurut 5 → 1, h = n)",
        "Pohon terdegenerasi menjadi rantai linear dengan kedalaman h = n. Rekursif langsung gagal (Call Stack "
        "Overflow / RecursionError) mulai n = 1.000 di Python default dan pada n = 10.000 di engine JavaScript "
        "browser (V8). Sebaliknya, algoritma iteratif tetap stabil tanpa error di seluruh ukuran masukan karena "
        "explicit stack dialokasikan di memori heap.",
    )

    add_sub_heading(doc, "3.4 Hubungan dengan Tujuan Topik (Struktur BST untuk Pencarian Rating)")
    add_analysis_point(
        doc,
        "Kesesuaian dengan Teori O(h)",
        "Penyusunan data destinasi wisata ke dalam BST berdasarkan kunci komposit (Rating, Record_Id) memungkinkan "
        "pencarian rentang rating memanfaatkan sifat pemangkasan cabang (BST Pruning) dengan kompleksitas O(h + k), "
        "bukan pemindaian linear O(n).",
    )
    add_analysis_point(
        doc,
        "Bukti Empiris pada Dataset Pariwisata",
        "Pada 437 destinasi wisata unik (Place_Id) yang diagregasi rata-rata ratingnya ke dalam Balanced BST "
        "(h = 9), pencarian destinasi ber-rating tinggi (3,5 – 5,0) menemukan seluruh 37 destinasi hanya dengan "
        "memeriksa 43 dari 437 node — menghemat 90,2% pemeriksaan dibandingkan pencarian linear.",
    )
    add_analysis_point(
        doc,
        "Peran Traversal & Rekomendasi",
        "Setelah BST terbentuk, Inorder Traversal menghasilkan seluruh destinasi secara terurut berdasarkan rating "
        "tanpa algoritma sorting tambahan; Preorder mendukung serialisasi/kloning struktur indeks; dan Postorder "
        "mendukung agregasi statistik bottom-up. Dengan hasil pengujian ini, traversal iteratif terbukti paling "
        "andal untuk diterapkan pada sistem rating pariwisata berskala besar, sedangkan rekursif hanya aman jika "
        "dipasangkan dengan pohon seimbang otomatis (AVL atau Red-Black Tree).",
    )

    add_sub_heading(doc, "3.5 Keterbatasan Pengujian")
    add_analysis_point(
        doc,
        "Karakteristik Distribusi Dataset",
        "Dataset asli tourism_rating.csv terdiri dari 10.000 baris penilaian dari 300 wisatawan terhadap 437 "
        "destinasi wisata unik (Place_Id) dengan nilai rating bilangan bulat diskrit 1–5. Banyaknya nilai duplikat "
        "mengharuskan penggunaan kunci komposit (Rating, Record_Id) dan menyebabkan BST standar mudah miring jika "
        "dimasukkan secara berurutan tanpa penyeimbang.",
    )
    add_analysis_point(
        doc,
        "Fluktuasi Pengukuran pada Input Kecil",
        "Pada n ≤ 100, waktu eksekusi berada pada orde mikrodetik (0,0003–0,02 ms) sehingga rentan terhadap noise "
        "penjadwalan CPU, cache, dan garbage collector runtime (terlihat misalnya pada n = 100 Balanced BST di mana "
        "selisih iteratif dan rekursif hanya 0,001 ms).",
    )
    add_analysis_point(
        doc,
        "Batas Recursion Limit Bawaan Runtime",
        "Pengukuran rekursif pada skenario Average Case (n ≥ 5.000) dan Skewed BST (n ≥ 1.000) memerlukan "
        "penyesuaian manual sys.setrecursionlimit(25000) di Python agar proses tidak berhenti akibat RecursionError, "
        "yang tidak mencerminkan kondisi aman pada konfigurasi produksi standar.",
    )
    add_analysis_point(
        doc,
        "Tanpa Self-Balancing",
        "Implementasi menggunakan BST standar (unbalanced) agar skenario Best Case, Average Case, dan Worst Case "
        "dapat diamati secara kontras; pada implementasi produksi nyata, penggunaan AVL Tree atau Red-Black Tree "
        "disarankan untuk menjaga tinggi pohon tetap O(log n).",
    )

    # =========================================================================
    # BAB 4. GRAFIK PERBANDINGAN RUNNING TIME
    # =========================================================================
    add_chapter_heading(doc, "4.   Grafik Perbandingan Running Time")

    add_body_paragraph(
        doc,
        "Pengujian dijalankan pada 11 ukuran masukan (n = 1 hingga n = 10.000) menggunakan dataset asli "
        "tourism_rating.csv melalui benchmark/bst_benchmark.py (timer presisi tinggi perf_counter_ns()) dan "
        "diverifikasi secara real-time pada aplikasi web. Seluruh urutan keluaran traversal iteratif dan rekursif "
        "terverifikasi 100% identik.",
        first_line_indent_cm=0.0,
    )

    # 4.1 Tabel Best Case (mulai di halaman baru agar tabel 11 baris utuh tidak terpecah 1 baris di bawah halaman)
    doc.add_page_break()
    add_sub_heading(doc, "4.1 Tabel Hasil Pengukuran Inorder — Best Case (Balanced BST)", space_before=0)
    sizes_all = [1, 10, 20, 50, 100, 200, 437, 1000, 2000, 5000, 10000]
    notes_41 = {
        100: "Fluktuasi tipis di skala μs",
        437: "Jumlah destinasi (Place_Id) unik",
        2000: "Iteratif mulai unggul jelas",
        10000: "Iteratif lebih cepat 1,34×",
    }
    rows_41 = []
    for n in sizes_all:
        r = data[("balanced", "inorder", n)]
        rows_41.append([
            fmt_int(n),
            fmt_int(int(r["tree_height"])),
            fmt_dec(float(r["iterative_ms"]), 5),
            fmt_dec(float(r["recursive_ms"]), 5),
            fmt_dec(float(r["ratio_rec_over_iter"]), 2) + "×",
            f'{r["iterative_max_stack"]} / {r["recursive_max_depth"]}',
            notes_41.get(n, "Aman"),
        ])

    add_styled_table(
        doc,
        headers=[
            "Input Size\n(n)",
            "Tinggi\n(h)",
            "Iteratif\n(ms)",
            "Rekursif\n(ms)",
            "Rasio\nR / I",
            "Max Stack\n(Iter / Rek)",
            "Keterangan",
        ],
        rows=rows_41,
        widths_cm=[1.9, 1.4, 2.0, 2.0, 1.6, 2.2, 4.8],
        alignments=[
            WD_ALIGN_PARAGRAPH.RIGHT,
            WD_ALIGN_PARAGRAPH.RIGHT,
            WD_ALIGN_PARAGRAPH.RIGHT,
            WD_ALIGN_PARAGRAPH.RIGHT,
            WD_ALIGN_PARAGRAPH.CENTER,
            WD_ALIGN_PARAGRAPH.CENTER,
            WD_ALIGN_PARAGRAPH.LEFT,
        ],
    )

    # 4.2 Tabel Average & Worst Case (11 baris lengkap termasuk n = 20!)
    add_sub_heading(
        doc,
        "4.2 Tabel Hasil Pengukuran Inorder — Average Case (Urutan Asli CSV) & Worst Case (Skewed BST 5 → 1)",
        space_before=12,
    )
    rows_42 = []
    for n in sizes_all:
        ra = data[("dataset", "inorder", n)]
        rs = data[("skewed", "inorder", n)]
        avg_ov = ra["exceeds_python_default_limit"] == "True"
        sk_ov = rs["exceeds_python_default_limit"] == "True"
        if avg_ov and sk_ov:
            status = "Overflow pada Avg & Skewed"
        elif sk_ov:
            status = "Overflow pada Skewed"
        else:
            status = "Aman"
        rows_42.append([
            fmt_int(n),
            fmt_int(int(ra["tree_height"])),
            fmt_dec(float(ra["iterative_ms"]), 5),
            fmt_dec(float(ra["recursive_ms"]), 5),
            fmt_int(int(rs["tree_height"])),
            fmt_dec(float(rs["iterative_ms"]), 5),
            fmt_dec(float(rs["recursive_ms"]), 5),
            status,
        ])

    add_styled_table(
        doc,
        headers=[
            "Input\n(n)",
            "Avg:\nh",
            "Avg Iter\n(ms)",
            "Avg Rek\n(ms)",
            "Skewed:\nh",
            "Skewed Iter\n(ms)",
            "Skewed Rek\n(ms)*",
            "Status Rekursif\n(Limit Python 1.000)",
        ],
        rows=rows_42,
        widths_cm=[1.5, 1.3, 1.85, 1.85, 1.6, 1.9, 1.9, 4.0],
        alignments=[
            WD_ALIGN_PARAGRAPH.RIGHT,
            WD_ALIGN_PARAGRAPH.RIGHT,
            WD_ALIGN_PARAGRAPH.RIGHT,
            WD_ALIGN_PARAGRAPH.RIGHT,
            WD_ALIGN_PARAGRAPH.RIGHT,
            WD_ALIGN_PARAGRAPH.RIGHT,
            WD_ALIGN_PARAGRAPH.RIGHT,
            WD_ALIGN_PARAGRAPH.LEFT,
        ],
        danger_col_idx=7,
    )

    add_body_paragraph(
        doc,
        "*Catatan: Pengukuran rekursif untuk kedalaman pohon h ≥ 1.000 dilakukan dengan menaikkan "
        "sys.setrecursionlimit(25000) secara manual agar kurva asimtotik penuh hingga n = 10.000 tetap dapat diamati.",
        first_line_indent_cm=0.0,
        left_indent_cm=0.5,
        space_after=8,
        italic=True,
    )

    # 4.3 Tabel Perbandingan Tiga Jenis Traversal pada n = 10.000
    doc.add_page_break()
    add_sub_heading(
        doc,
        "4.3 Tabel Perbandingan Tiga Jenis Traversal (Preorder, Inorder, Postorder) pada n = 10.000",
        space_before=0,
    )
    rows_43 = []
    for scen, scen_label in [("balanced", "Balanced (h=14)"), ("skewed", "Skewed (h=10.000)")]:
        for trav, trav_label in [("inorder", "Inorder"), ("preorder", "Preorder"), ("postorder", "Postorder")]:
            r = data[(scen, trav, 10000)]
            rows_43.append([
                scen_label,
                trav_label,
                fmt_dec(float(r["iterative_ms"]), 4),
                fmt_dec(float(r["recursive_ms"]), 4),
                fmt_dec(float(r["ratio_rec_over_iter"]), 2) + "×",
                f'{fmt_int(int(r["iterative_max_stack"]))} / {fmt_int(int(r["recursive_max_depth"]))}',
            ])

    add_styled_table(
        doc,
        headers=[
            "Skenario BST",
            "Jenis Traversal",
            "Iteratif (ms)",
            "Rekursif (ms)",
            "Rasio R / I",
            "Max Stack (Iter / Rek)",
        ],
        rows=rows_43,
        widths_cm=[3.4, 2.6, 2.3, 2.3, 2.0, 3.3],
        alignments=[
            WD_ALIGN_PARAGRAPH.LEFT,
            WD_ALIGN_PARAGRAPH.LEFT,
            WD_ALIGN_PARAGRAPH.RIGHT,
            WD_ALIGN_PARAGRAPH.RIGHT,
            WD_ALIGN_PARAGRAPH.CENTER,
            WD_ALIGN_PARAGRAPH.CENTER,
        ],
    )

    # 4.4 Grafik Perbandingan Running Time dan Penggunaan Memori Stack
    add_sub_heading(
        doc,
        "4.4 Grafik Perbandingan Running Time dan Penggunaan Memori Stack",
        space_before=12,
    )

    add_figure(
        doc,
        CHART_TIME_PNG,
        width_cm=15.6,
        caption=(
            "Gambar 4.1 Grafik Perbandingan Running Time Inorder Traversal (Iteratif vs Rekursif) "
            "pada Best Case, Average Case, dan Worst Case (n = 1 s.d. 10.000)."
        ),
    )
    add_figure(
        doc,
        CHART_STACK_PNG,
        width_cm=15.0,
        caption=(
            "Gambar 4.2 Perbandingan Kedalaman Stack Maksimum (Space Complexity O(h)) pada n = 10.000 "
            "terhadap Batas Default Call Stack Python (1.000 frame)."
        ),
    )
    add_figure(
        doc,
        CHART_3TRAV_PNG,
        width_cm=15.4,
        caption=(
            "Gambar 4.3 Perbandingan Running Time Tiga Jenis Traversal (Inorder, Preorder, Postorder) "
            "antara Versi Iteratif dan Rekursif pada Balanced BST dan Skewed BST (n = 10.000)."
        ),
    )

    # =========================================================================
    # BAB 5. REFERENSI
    # =========================================================================
    add_chapter_heading(doc, "5.   Referensi")

    p_ref_intro = doc.add_paragraph()
    p_ref_intro.alignment = WD_ALIGN_PARAGRAPH.LEFT
    p_ref_intro.paragraph_format.left_indent = Cm(0.5)
    p_ref_intro.paragraph_format.space_before = Pt(0)
    p_ref_intro.paragraph_format.space_after = Pt(4)
    p_ref_intro.paragraph_format.line_spacing = 1.15
    p_ref_intro.paragraph_format.keep_with_next = True
    r_ri = p_ref_intro.add_run("Berikut referensi yang kami gunakan dalam mengerjakan tugas besar ini:")
    r_ri.font.name = FONT_BODY
    r_ri.font.size = Pt(11.5)
    r_ri.font.color.rgb = RGB_DARK

    refs = [
        (
            "1. ",
            "Prabowo, A. (2021). Indonesia Tourism Destination Dataset (tourism_rating.csv). Kaggle Datasets. ",
            "https://www.kaggle.com/datasets/aprabowo/indonesia-tourism-destination",
        ),
        (
            "2. ",
            "Cormen, T. H., Leiserson, C. E., Rivest, R. L., & Stein, C. (2022). Introduction to Algorithms "
            "(4th ed.). Cambridge, MA: MIT Press.",
            "",
        ),
        (
            "3. ",
            "Levitin, A. (2012). Introduction to the Design and Analysis of Algorithms (3rd ed.). "
            "Boston, MA: Pearson Education.",
            "",
        ),
        (
            "4. ",
            "Sedgewick, R., & Wayne, K. (2011). Algorithms (4th ed.). Upper Saddle River, NJ: "
            "Addison-Wesley Professional.",
            "",
        ),
        (
            "5. ",
            "Python Software Foundation. (2026). time.perf_counter_ns & sys.setrecursionlimit — Python 3.11 "
            "Documentation. ",
            "https://docs.python.org/3/",
        ),
        (
            "6. ",
            "MDN Web Docs. (2026). Performance.now() — Web APIs. ",
            "https://developer.mozilla.org/en-US/docs/Web/API/Performance/now",
        ),
    ]

    for num, text, url in refs:
        p = doc.add_paragraph()
        p.alignment = WD_ALIGN_PARAGRAPH.LEFT
        p.paragraph_format.left_indent = Cm(1.2)
        p.paragraph_format.first_line_indent = Cm(-0.55)
        p.paragraph_format.space_before = Pt(0)
        p.paragraph_format.space_after = Pt(5)
        p.paragraph_format.line_spacing = 1.15
        r_num = p.add_run(num)
        r_num.font.name = FONT_BODY
        r_num.font.size = Pt(11.5)
        r_txt = p.add_run(text)
        r_txt.font.name = FONT_BODY
        r_txt.font.size = Pt(11.5)
        if url:
            r_url = p.add_run(url)
            r_url.font.name = FONT_BODY
            r_url.font.size = Pt(11.5)
            r_url.font.color.rgb = RGB_LINK
            r_url.underline = True

    out_cb = ROOT / "Laporan_Tugas_Besar_AKA_BST_CodeBlocks_CPP.docx"
    doc.save(str(out_cb))
    print(f"Berhasil membuat dokumen revisi C++ Code::Blocks: {out_cb}")
    for target_path in (ROOT / "Laporan_Tugas_Besar_AKA_BST_Revisi_CPP.docx", OUT_DOCX):
        try:
            doc.save(str(target_path))
            print(f"Berhasil memperbarui: {target_path}")
        except PermissionError:
            print(f"Peringatan: {target_path.name} sedang terbuka di aplikasi lain; gunakan {out_cb.name}")


if __name__ == "__main__":
    build_document()
