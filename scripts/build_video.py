"""
build_video.py — Merender 10 slide Full HD (1920x1080) bergaya Nusantara Observatory
(termasuk diagram BST, pseudocode, tabel empiris, dan 2 grafik PNG aktual) lalu
menggabungkannya dengan narasi suara Bahasa Indonesia (video/audio/*.mp3) menjadi
satu berkas video MP4: Video_Penjelasan_Tugas_Besar_AKA_BST.mp4.
"""

from __future__ import annotations

import json
import subprocess
import textwrap
from pathlib import Path

import imageio_ffmpeg
from PIL import Image, ImageDraw, ImageFont

ROOT = Path(__file__).resolve().parent.parent
AUDIO_MANIFEST = ROOT / "video" / "audio" / "manifest.json"
SLIDES_DIR = ROOT / "video" / "slides"
CLIPS_DIR = ROOT / "video" / "clips"
RESULTS_DIR = ROOT / "benchmark" / "results"
OUT_MP4 = ROOT / "Video_Penjelasan_Tugas_Besar_AKA_BST.mp4"

W, H = 1920, 1080

# Palet Nusantara Observatory
C_BG = (246, 244, 238)
C_WHITE = (255, 255, 255)
C_SUBTLE = (250, 248, 244)
C_TINT = (232, 244, 245)
C_WARM = (253, 240, 230)
C_DANGER_BG = (253, 234, 232)
C_PRIMARY = (13, 92, 99)
C_PRIMARY_DARK = (9, 60, 66)
C_ACCENT = (217, 107, 39)
C_SUCCESS = (27, 122, 76)
C_DANGER = (192, 57, 43)
C_TEXT = (21, 34, 41)
C_MUTED = (82, 98, 108)
C_BORDER = (218, 213, 201)
C_CODE_BG = (22, 34, 41)
C_CODE_TXT = (237, 243, 245)
C_CODE_ACC = (158, 217, 222)


def load_font(name: str, size: int) -> ImageFont.FreeTypeFont:
    candidates = {
        "sans": [r"C:\Windows\Fonts\segoeui.ttf", r"C:\Windows\Fonts\arial.ttf"],
        "sans_bold": [r"C:\Windows\Fonts\segoeuib.ttf", r"C:\Windows\Fonts\arialbd.ttf"],
        "sans_semi": [r"C:\Windows\Fonts\seguisb.ttf", r"C:\Windows\Fonts\segoeuib.ttf"],
        "mono": [r"C:\Windows\Fonts\consola.ttf", r"C:\Windows\Fonts\cour.ttf"],
        "mono_bold": [r"C:\Windows\Fonts\consolab.ttf", r"C:\Windows\Fonts\consola.ttf"],
    }
    for path in candidates.get(name, []):
        if Path(path).exists():
            return ImageFont.truetype(path, size)
    return ImageFont.load_default()


F_EYEBROW = load_font("sans_bold", 22)
F_TITLE = load_font("sans_bold", 48)
F_H2 = load_font("sans_bold", 32)
F_H3 = load_font("sans_bold", 26)
F_BODY = load_font("sans", 26)
F_BODY_B = load_font("sans_bold", 26)
F_SMALL = load_font("sans", 22)
F_SMALL_B = load_font("sans_bold", 22)
F_TINY = load_font("sans_semi", 19)
F_MONO = load_font("mono", 22)
F_MONO_B = load_font("mono_bold", 24)
F_BIG_NUM = load_font("mono_bold", 54)


def draw_wrapped(draw: ImageDraw.ImageDraw, xy: tuple[int, int], text: str, font, fill, max_width: int, line_gap: int = 8) -> int:
    x, y = xy
    words = text.split()
    lines = []
    curr = ""
    for w in words:
        test = (curr + " " + w).strip()
        bbox = draw.textbbox((0, 0), test, font=font)
        if bbox[2] - bbox[0] <= max_width or not curr:
            curr = test
        else:
            lines.append(curr)
            curr = w
    if curr:
        lines.append(curr)
    for line in lines:
        draw.text((x, y), line, font=font, fill=fill)
        bbox = draw.textbbox((0, 0), line, font=font)
        y += (bbox[3] - bbox[1]) + line_gap
    return y


def draw_card(draw: ImageDraw.ImageDraw, box: tuple[int, int, int, int], fill=C_WHITE, outline=C_BORDER, radius=20, width=2):
    draw.rounded_rectangle(box, radius=radius, fill=fill, outline=outline, width=width)


def make_base_slide(scene_idx: int, total_scenes: int, chapter: str, title: str, subtitle: str = "") -> tuple[Image.Image, ImageDraw.ImageDraw]:
    img = Image.new("RGB", (W, H), C_BG)
    draw = ImageDraw.Draw(img)

    # Top header band
    draw.rectangle((0, 0, W, 178), fill=C_PRIMARY_DARK)
    draw.rectangle((0, 178, W, 186), fill=C_ACCENT)

    # Pill chapter
    draw.rounded_rectangle((72, 28, 520, 68), radius=20, fill=(26, 114, 122))
    draw.text((94, 34), chapter, font=F_EYEBROW, fill=(255, 226, 200))

    # Course badge right
    badge_txt = "Tugas Besar AKA  •  tourism_rating.csv"
    bw = draw.textbbox((0, 0), badge_txt, font=F_SMALL_B)[2]
    draw.text((W - 72 - bw, 36), badge_txt, font=F_SMALL_B, fill=(195, 226, 228))

    # Title
    draw.text((72, 82), title, font=F_TITLE, fill=C_WHITE)
    if subtitle:
        draw.text((72, 140), subtitle, font=F_SMALL, fill=(212, 236, 238))

    # Footer progress bar
    draw.rectangle((0, H - 56, W, H), fill=C_WHITE)
    draw.line((0, H - 56, W, H - 56), fill=C_BORDER, width=2)
    prog_w = int(((scene_idx + 1) / total_scenes) * (W - 144))
    draw.rounded_rectangle((72, H - 32, W - 72, H - 18), radius=7, fill=(230, 228, 220))
    draw.rounded_rectangle((72, H - 32, 72 + prog_w, H - 18), radius=7, fill=C_PRIMARY)

    return img, draw


def draw_mini_bst(draw: ImageDraw.ImageDraw, cx: int, top_y: int, nodes: list[tuple[int, int, str, str, tuple[int, int, int]]], edges: list[tuple[int, int]]):
    # nodes: (dx, dy, rating_lbl, sub_lbl, fill_color)
    for u, v in edges:
        x1, y1 = cx + nodes[u][0], top_y + nodes[u][1]
        x2, y2 = cx + nodes[v][0], top_y + nodes[v][1]
        draw.line((x1, y1, x2, y2), fill=(135, 152, 162), width=4)
    for dx, dy, rlbl, slbl, fill in nodes:
        x, y = cx + dx, top_y + dy
        r = 38
        draw.ellipse((x - r, y - r, x + r, y + r), fill=fill, outline=C_PRIMARY_DARK, width=3)
        tw = draw.textbbox((0, 0), rlbl, font=F_SMALL_B)[2]
        txt_c = C_WHITE if fill != C_WHITE else C_TEXT
        draw.text((x - tw // 2, y - 18), rlbl, font=F_SMALL_B, fill=txt_c)
        sw = draw.textbbox((0, 0), slbl, font=F_TINY)[2]
        draw.text((x - sw // 2, y + 6), slbl, font=F_TINY, fill=(230, 245, 245) if fill != C_WHITE else C_MUTED)


def render_slide(idx: int, total: int, sc: dict) -> Path:
    sid = sc["id"]
    img, draw = make_base_slide(idx, total, sc["chapter"], sc["title"])

    if sid == "01_pembukaan":
        # Left hero card
        draw_card(draw, (72, 226, 1140, 960), fill=C_WHITE)
        draw.text((112, 264), "Topik & Fokus Proyek", font=F_H2, fill=C_PRIMARY)
        y = draw_wrapped(
            draw,
            (112, 322),
            "Menyusun data penilaian (rating) destinasi pariwisata Indonesia ke dalam struktur Binary Search Tree (BST) dan membandingkan secara empiris efisiensi algoritma Traversal Pohon Biner (Preorder, Inorder, Postorder — O(n)) berbasis Iteratif vs Rekursif.",
            F_BODY,
            C_TEXT,
            980,
            10,
        )
        draw_card(draw, (112, y + 26, 1098, y + 235), fill=C_TINT, outline=C_PRIMARY, width=2)
        draw.text((144, y + 48), "Yang Akan Kita Pelajari di Video Ini:", font=F_H3, fill=C_PRIMARY)
        pts = [
            "1. Mengapa data rating pariwisata perlu disusun ke dalam BST & kunci komposit.",
            "2. Makna Preorder, Inorder, dan Postorder + bukti BST Pruning 90,2%.",
            "3. Pembuktian matematis O(n) & mengapa Rekursif bisa Stack Overflow!",
            "4. Hasil pengujian nyata (Best, Average, Worst Case) & tur aplikasi web.",
        ]
        py = y + 92
        for p in pts:
            draw.text((144, py), p, font=F_SMALL, fill=C_TEXT)
            py += 34

        # Right KPI 2x2 grid for tourism_rating.csv
        draw.text((1188, 232), "Sumber Data Tunggal: tourism_rating.csv", font=F_H3, fill=C_ACCENT)
        kpis = [
            ("10.000", "Baris Data Rating", "User_Id, Place_Id, Place_Ratings", C_PRIMARY),
            ("437", "Place_Id Unik", "Destinasi wisata Indonesia", C_ACCENT),
            ("300", "User_Id Unik", "Wisatawan pemberi rating", C_PRIMARY),
            ("1 – 5", "Skala Rating", "Rata-rata per tempat: 2,00 – 3,97", C_SUCCESS),
        ]
        for k_i, (val, lbl, sub, col) in enumerate(kpis):
            col_i = k_i % 2
            row_i = k_i // 2
            x0 = 1184 + col_i * 340
            y0 = 286 + row_i * 316
            draw_card(draw, (x0, y0, x0 + 318, y0 + 286), fill=C_WHITE, outline=C_BORDER)
            draw.rectangle((x0 + 24, y0 + 24, x0 + 96, y0 + 32), fill=col)
            draw.text((x0 + 24, y0 + 56), val, font=F_BIG_NUM, fill=col)
            draw.text((x0 + 24, y0 + 144), lbl, font=F_H3, fill=C_TEXT)
            draw_wrapped(draw, (x0 + 24, y0 + 188), sub, F_SMALL, C_MUTED, 272, 6)

    elif sid == "02_mengapa_bst":
        # Left: Array vs BST comparison
        draw_card(draw, (72, 226, 930, 620), fill=C_WHITE)
        draw.text((110, 260), "Array Biasa vs Binary Search Tree (BST)", font=F_H2, fill=C_PRIMARY)
        draw_card(draw, (110, 320, 890, 445), fill=C_DANGER_BG, outline=C_DANGER, width=2)
        draw.text((136, 338), "Array Tak Terurut: Cari Rating → O(n)", font=F_H3, fill=C_DANGER)
        draw_wrapped(draw, (136, 378), "Harus memeriksa seluruh 10.000 baris satu per satu setiap kali ada pencarian atau permintaan urutan rating.", F_SMALL, C_TEXT, 725)

        draw_card(draw, (110, 470, 890, 595), fill=C_TINT, outline=C_PRIMARY, width=2)
        draw.text((136, 488), "Binary Search Tree (BST): Kiri < Root < Kanan", font=F_H3, fill=C_PRIMARY)
        draw_wrapped(draw, (136, 528), "Cabang yang tidak relevan langsung dipangkas! Inorder traversal otomatis menghasilkan daftar terurut.", F_SMALL, C_TEXT, 725)

        # Bottom Left: Composite Key Callout
        draw_card(draw, (72, 650, 930, 960), fill=C_WARM, outline=C_ACCENT, width=3)
        draw.text((110, 682), "Detail Kunci: Mengapa Pakai Kunci Komposit (Rating, Record_Id)?", font=F_H3, fill=C_ACCENT)
        draw_wrapped(
            draw,
            (110, 728),
            "Pada tourism_rating.csv, nilai Place_Ratings hanya angka bulat 1, 2, 3, 4, atau 5 (~2.000 baris per bintang). Tanpa tie-breaker Record_Id, 10.000 data akan kolaps menjadi 5 simpul saja!",
            F_BODY,
            C_TEXT,
            785,
            8,
        )
        draw.rounded_rectangle((110, 876, 890, 932), radius=10, fill=C_CODE_BG)
        draw.text((134, 890), "compare(a, b) = (a.rating != b.rating) ? a.rating - b.rating : a.id - b.id", font=F_MONO, fill=C_CODE_ACC)

        # Right: Visual BST Diagram
        draw_card(draw, (966, 226, 1848, 960), fill=C_WHITE)
        draw.text((1004, 260), "Ilustrasi Struktur BST Berbasis Rating", font=F_H2, fill=C_PRIMARY)
        draw.text((1004, 308), "Setiap node: (★ Rating, #Record_Id) — Kiri lebih kecil, Kanan lebih besar", font=F_SMALL, fill=C_MUTED)
        nodes = [
            (0, 60, "★3", "#500", C_PRIMARY),
            (-210, 210, "★2", "#210", (27, 122, 130)),
            (210, 210, "★4", "#740", C_ACCENT),
            (-310, 370, "★1", "#045", C_WHITE),
            (-110, 370, "★2", "#488", C_WHITE),
            (110, 370, "★4", "#612", C_WHITE),
            (310, 370, "★5", "#992", C_SUCCESS),
        ]
        edges = [(0, 1), (0, 2), (1, 3), (1, 4), (2, 5), (2, 6)]
        draw_mini_bst(draw, 1407, 390, nodes, edges)
        draw.text((1060, 865), "← Subpohon Kiri (Rating ≤ 3)", font=F_SMALL_B, fill=C_PRIMARY)
        draw.text((1465, 865), "Subpohon Kanan (Rating ≥ 3) →", font=F_SMALL_B, fill=C_ACCENT)

    elif sid == "03_bst_pruning":
        # Visual Pruning Demo
        draw_card(draw, (72, 226, 1140, 960), fill=C_WHITE)
        draw.text((112, 260), "Simulasi BST Pruning: Cari Destinasi Rata-rata Rating 3,5 – 5,0", font=F_H2, fill=C_PRIMARY)
        draw.text((112, 306), "437 Place_Id unik (agregat murni tourism_rating.csv) dalam Balanced BST (tinggi h = 9)", font=F_SMALL, fill=C_MUTED)

        # Draw pruned vs explored tree
        nodes = [
            (0, 60, "★3.05", "Root", C_PRIMARY),
            (-220, 210, "★2.60", "SKIP", (215, 220, 224)),
            (220, 210, "★3.52", "COCOK", C_SUCCESS),
            (-320, 370, "★2.20", "SKIP", (230, 233, 236)),
            (-120, 370, "★2.85", "SKIP", (230, 233, 236)),
            (120, 370, "★3.40", "Cek", C_ACCENT),
            (320, 370, "★3.97", "COCOK", C_SUCCESS),
        ]
        edges = [(0, 1), (0, 2), (1, 3), (1, 4), (2, 5), (2, 6)]
        draw_mini_bst(draw, 606, 395, nodes, edges)

        # Cross out left branch
        draw.rounded_rectangle((170, 845, 560, 912), radius=12, fill=C_DANGER_BG, outline=C_DANGER, width=2)
        draw.text((196, 864), "✕ Seluruh cabang kiri (< 3,5) DIPANGKAS!", font=F_SMALL_B, fill=C_DANGER)
        draw.rounded_rectangle((620, 845, 1080, 912), radius=12, fill=(231, 246, 238), outline=C_SUCCESS, width=2)
        draw.text((648, 864), "✓ Hanya cabang kanan (≥ 3,5) ditelusuri", font=F_SMALL_B, fill=C_SUCCESS)

        # Right side metrics
        draw_card(draw, (1180, 226, 1848, 520), fill=C_PRIMARY_DARK)
        draw.text((1224, 260), "PENGHEMATAN PEMINDAIAN", font=F_EYEBROW, fill=(255, 224, 195))
        draw.text((1224, 305), "90,2%", font=load_font("mono_bold", 96), fill=C_WHITE)
        draw_wrapped(draw, (1224, 424), "Cabang pohon dipangkas secara otomatis tanpa perlu memeriksa seluruh destinasi.", F_SMALL, (220, 240, 242), 580)

        stats = [
            ("Linear Scan (Array)", "437 / 437 node diperiksa", C_DANGER),
            ("BST Range Search", "Hanya 43 / 437 node diperiksa", C_SUCCESS),
            ("Hasil Ditemukan", "37 destinasi terbaik (rating ≥ 3,50)", C_PRIMARY),
        ]
        sy = 556
        for lbl, val, col in stats:
            draw_card(draw, (1180, sy, 1848, sy + 116), fill=C_WHITE)
            draw.rectangle((1180, sy + 18, 1192, sy + 98), fill=col)
            draw.text((1218, sy + 20), lbl, font=F_SMALL, fill=C_MUTED)
            draw.text((1218, sy + 54), val, font=F_H3, fill=col)
            sy += 136

    elif sid == "04_tiga_traversal":
        cards = [
            (
                "PREORDER",
                "Root → Left → Right",
                "Root di AWAL",
                C_PRIMARY,
                "Kunjungi akar terlebih dahulu sebelum turun ke anak kiri dan kanan.",
                "Kegunaan Nyata:\n• Serialisasi & backup struktur BST\n• Menyalin (cloning) pohon agar topologinya identik",
                "Contoh urutan:\n★3.0 → ★2.0 → ★1.0 → ★4.0 → ★5.0",
            ),
            (
                "INORDER",
                "Left → Root → Right",
                "Root di TENGAH",
                C_SUCCESS,
                "Telusuri anak kiri sampai ujung, proses akar, lalu anak kanan.",
                "Kegunaan Nyata:\n• Menghasilkan daftar destinasi TERURUT berdasarkan rating!\n• Tidak butuh sorting tambahan",
                "Contoh urutan (TERURUT!):\n★1.0 → ★2.0 → ★3.0 → ★4.0 → ★5.0",
            ),
            (
                "POSTORDER",
                "Left → Right → Root",
                "Root di AKHIR",
                C_ACCENT,
                "Selesaikan seluruh anak kiri dan kanan dulu, baru proses induknya.",
                "Kegunaan Nyata:\n• Agregasi statistik subpohon dari bawah ke atas\n• Dealokasi memori pohon dengan aman",
                "Contoh urutan:\n★1.0 → ★2.0 → ★5.0 → ★4.0 → ★3.0",
            ),
        ]
        for i, (name, order, tip, col, desc, uses, ex) in enumerate(cards):
            x0 = 72 + i * 604
            draw_card(draw, (x0, 226, x0 + 568, 960), fill=C_WHITE)
            draw.rounded_rectangle((x0, 226, x0 + 568, 332), radius=20, fill=col)
            draw.rectangle((x0, 300, x0 + 568, 332), fill=col)
            draw.text((x0 + 30, 244), name, font=F_H2, fill=C_WHITE)
            draw.text((x0 + 30, 286), f"{order}   ({tip})", font=F_SMALL_B, fill=(240, 248, 248))

            y = draw_wrapped(draw, (x0 + 30, 362), desc, F_BODY, C_TEXT, 508, 8)
            draw_card(draw, (x0 + 28, y + 22, x0 + 540, y + 250), fill=C_SUBTLE, outline=C_BORDER)
            draw.text((x0 + 48, y + 42), uses, font=F_SMALL, fill=C_TEXT)

            draw.rounded_rectangle((x0 + 28, 804, x0 + 540, 924), radius=12, fill=C_CODE_BG)
            draw.text((x0 + 48, 824), ex, font=F_MONO, fill=C_CODE_ACC)

    elif sid == "05_iteratif_vs_rekursif":
        # Left: Iterative
        draw_card(draw, (72, 226, 936, 960), fill=C_WHITE, outline=C_PRIMARY, width=3)
        draw.text((108, 258), "Pendekatan ITERATIF (Explicit Stack)", font=F_H2, fill=C_PRIMARY)
        draw.text((108, 304), "Memakai array stack buatan sendiri di memori HEAP", font=F_SMALL, fill=C_MUTED)
        code_i = (
            "function InorderIterative(root):\n"
            "  stack ← [], result ← [], curr ← root\n"
            "  while curr ≠ null or stack not empty:\n"
            "    while curr ≠ null:\n"
            "      stack.push(curr)\n"
            "      curr ← curr.left\n"
            "    curr ← stack.pop()\n"
            "    result.push(curr.data)\n"
            "    curr ← curr.right\n"
            "  return result"
        )
        draw.rounded_rectangle((108, 352, 900, 696), radius=14, fill=C_CODE_BG)
        draw.text((132, 376), code_i, font=F_MONO, fill=C_CODE_TXT)

        draw_card(draw, (108, 722, 900, 926), fill=C_TINT, outline=C_PRIMARY, width=2)
        draw.text((132, 742), "Karakteristik Utama:", font=F_H3, fill=C_PRIMARY)
        draw.text((132, 784), "• Tanpa overhead pemanggilan fungsi berulang → lebih cepat.", font=F_SMALL, fill=C_TEXT)
        draw.text((132, 822), "• Stack berada di memori HEAP (kapasitas sangat besar).", font=F_SMALL, fill=C_TEXT)
        draw.text((132, 860), "• Bebas dari risiko Call Stack Overflow pada pohon miring!", font=F_SMALL_B, fill=C_SUCCESS)

        # Right: Recursive
        draw_card(draw, (984, 226, 1848, 960), fill=C_WHITE, outline=C_ACCENT, width=3)
        draw.text((1020, 258), "Pendekatan REKURSIF (Call Stack)", font=F_H2, fill=C_ACCENT)
        draw.text((1020, 304), "Memakai tumpukan fungsi otomatis di CALL STACK sistem", font=F_SMALL, fill=C_MUTED)
        code_r = (
            "function InorderRecursive(node, result):\n"
            "  if node = null then\n"
            "    return\n"
            "  InorderRecursive(node.left, result)\n"
            "  result.push(node.data)\n"
            "  InorderRecursive(node.right, result)"
        )
        draw.rounded_rectangle((1020, 352, 1812, 696), radius=14, fill=C_CODE_BG)
        draw.text((1044, 420), code_r, font=F_MONO, fill=C_CODE_TXT)

        draw_card(draw, (1020, 722, 1812, 926), fill=C_WARM, outline=C_ACCENT, width=2)
        draw.text((1044, 742), "Karakteristik Utama:", font=F_H3, fill=C_ACCENT)
        draw.text((1044, 784), "• Kode sangat ringkas (4–6 baris), mudah dibaca.", font=F_SMALL, fill=C_TEXT)
        draw.text((1044, 822), "• Tiap panggilan membuat activation frame (overhead waktu).", font=F_SMALL, fill=C_TEXT)
        draw.text((1044, 860), "• Batas Call Stack terbatas → rawan RecursionError / Overflow!", font=F_SMALL_B, fill=C_DANGER)

    elif sid == "06_pembuktian_kompleksitas":
        # Left: Time Complexity Proofs
        draw_card(draw, (72, 226, 1140, 960), fill=C_WHITE)
        draw.text((110, 258), "Pembuktian Kompleksitas Waktu: Keduanya Θ(n) ∈ O(n)", font=F_H2, fill=C_PRIMARY)

        draw_card(draw, (110, 322, 1100, 520), fill=C_TINT, outline=C_PRIMARY, width=2)
        draw.text((138, 342), "1. Algoritma Iteratif (Hitungan Operasi Dasar)", font=F_H3, fill=C_PRIMARY)
        draw_wrapped(draw, (138, 384), "Setiap simpul dari n simpul mengalami tepat 1× push, 1× pop, dan 1× kunjungan output.", F_SMALL, C_TEXT, 930)
        draw.text((138, 444), "T_iter(n) = c1·n + c2·n + c3·n = (c1 + c2 + c3)n = Θ(n) ∈ O(n)", font=F_MONO_B, fill=C_PRIMARY_DARK)

        draw_card(draw, (110, 548, 1100, 922), fill=C_WARM, outline=C_ACCENT, width=2)
        draw.text((138, 568), "2. Algoritma Rekursif (Relasi Rekurensi & Substitusi)", font=F_H3, fill=C_ACCENT)
        draw.text((138, 612), "Misal subpohon kiri = k node, subpohon kanan = (n - k - 1) node:", font=F_SMALL, fill=C_TEXT)
        draw.rounded_rectangle((138, 650, 1068, 845), radius=12, fill=C_CODE_BG)
        proof = (
            "Relasi :  T(0) = c0,   T(n) = T(k) + T(n - k - 1) + c\n"
            "Dugaan :  T(m) = (c + c0)·m + c0\n"
            "Subst. :  T(n) = [(c+c0)k + c0] + [(c+c0)(n-k-1) + c0] + c\n"
            "               = (c + c0)·n + c0  =  Θ(n) ∈ O(n)"
        )
        draw.text((160, 672), proof, font=F_MONO, fill=C_CODE_ACC)
        draw.text((138, 864), "→ Variabel k saling menghilangkan! Waktu selalu linier O(n).", font=F_SMALL_B, fill=C_ACCENT)

        # Right: Space Complexity O(h)
        draw_card(draw, (1180, 226, 1848, 960), fill=C_WHITE)
        draw.text((1218, 258), "Kompleksitas Ruang: O(h)", font=F_H2, fill=C_PRIMARY)
        draw_wrapped(draw, (1218, 312), "Kedua algoritma menyimpan tumpukan setinggi pohon (h), tetapi dampaknya sangat berbeda:", F_SMALL, C_MUTED, 590)

        boxes = [
            ("Best Case: Balanced BST", "h = ⌊log₂ n⌋ + 1  →  O(log n)", "n = 10.000 → hanya 14 tumpukan.\nKeduanya sangat aman.", C_SUCCESS, (231, 246, 238)),
            ("Average Case: CSV Asli", "h = 2.109 (pada n = 10.000)", "Rating 1–5 berulang → rantai panjang.\nRekursif sudah OVERFLOW di Python!", C_ACCENT, C_WARM),
            ("Worst Case: Skewed BST", "h = n  →  O(n)", "n = 10.000 → 10.000 tumpukan!\nRekursif CRASH, Iteratif tetap aman.", C_DANGER, C_DANGER_BG),
        ]
        by = 408
        for t, f, d, col, bg in boxes:
            draw_card(draw, (1214, by, 1814, by + 162), fill=bg, outline=col, width=2)
            draw.text((1240, by + 16), t, font=F_H3, fill=col)
            draw.text((1240, by + 54), f, font=F_MONO_B, fill=C_TEXT)
            draw.text((1240, by + 92), d, font=F_SMALL, fill=C_TEXT)
            by += 180

    elif sid == "07_hasil_empiris":
        # Embed real matplotlib running time chart
        draw_card(draw, (72, 214, 1848, 742), fill=C_WHITE)
        chart_img = Image.open(RESULTS_DIR / "docx_chart_running_time.png").convert("RGB")
        chart_img.thumbnail((1720, 495), Image.Resampling.LANCZOS)
        cx = (W - chart_img.width) // 2
        img.paste(chart_img, (cx, 230))

        # 3 summary verdict cards at bottom
        verdicts = [
            ("Best Case (Balanced, h=14)", "Iteratif 1,39 ms vs Rekursif 1,87 ms", "Keduanya tumbuh linier O(n) dan aman. Iteratif 1,34× lebih cepat.", C_SUCCESS),
            ("Average Case (CSV Asli, h=2.109)", "Iteratif 1,78 ms vs Rekursif 3,75 ms*", "Temuan nyata! Rekursif OVERFLOW mulai n=5.000 di Python default.", C_ACCENT),
            ("Worst Case (Skewed, h=10.000)", "Iteratif 1,74 ms vs Rekursif OVERFLOW!", "Rekursif gagal mulai n=1.000 (Python) & n=10.000 (Browser V8).", C_DANGER),
        ]
        for i, (t, m, d, col) in enumerate(verdicts):
            x0 = 72 + i * 604
            draw_card(draw, (x0, 766, x0 + 568, 972), fill=C_WHITE, outline=col, width=3)
            draw.text((x0 + 26, 784), t, font=F_H3, fill=col)
            draw.text((x0 + 26, 824), m, font=F_SMALL_B, fill=C_TEXT)
            draw_wrapped(draw, (x0 + 26, 862), d, F_SMALL, C_MUTED, 516, 6)

    elif sid == "08_stack_dan_postorder":
        # Left: Stack depth chart
        draw_card(draw, (72, 226, 1220, 960), fill=C_WHITE)
        chart2 = Image.open(RESULTS_DIR / "docx_chart_stack_depth.png").convert("RGB")
        chart2.thumbnail((1100, 680), Image.Resampling.LANCZOS)
        img.paste(chart2, (94, 290))

        # Right: Postorder nuance + Preorder highlight
        draw_card(draw, (1256, 226, 1848, 595), fill=C_TINT, outline=C_PRIMARY, width=3)
        draw.text((1290, 256), "Nuansa Cerdas: Postorder", font=F_H2, fill=C_PRIMARY)
        draw_wrapped(
            draw,
            (1290, 310),
            "Pada Balanced BST (h = 14), Postorder Rekursif (2,16 ms) sempat sedikit lebih cepat dari Iteratif 1-Stack (2,79 ms) karena Iteratif perlu operasi peek dan cek pointer lastVisited.",
            F_SMALL,
            C_TEXT,
            524,
            8,
        )
        draw_wrapped(
            draw,
            (1290, 472),
            "Namun saat pohon miring (Skewed, h = 10.000), Iteratif kembali unggul 1,81× (2,21 ms vs 4,00 ms) dan kebal crash!",
            F_SMALL_B,
            C_PRIMARY_DARK,
            524,
            6,
        )

        draw_card(draw, (1256, 624, 1848, 960), fill=C_WARM, outline=C_ACCENT, width=3)
        draw.text((1290, 654), "Keunggulan Ekstrem Preorder", font=F_H2, fill=C_ACCENT)
        draw_wrapped(
            draw,
            (1290, 710),
            "Pada Skewed BST miring ke kiri (n = 10.000), Preorder Iteratif hanya memakai 1 elemen stack (O(1)) dibanding 10.000 frame pada Rekursif — sekaligus 3,19× lebih cepat (1,36 ms vs 4,33 ms)!",
            F_BODY,
            C_TEXT,
            524,
            8,
        )

    elif sid == "09_tur_aplikasi":
        tabs = [
            ("Tab 1: Benchmark & Grafik", "5 Fitur Wajib PDF", "Pilih Iteratif / Rekursif / Keduanya, pilih Inorder / Preorder / Postorder, atur input size 1 s.d. 10.000, tabel perbandingan, grafik interaktif Linear/Log + Ekspor PNG & CSV.", C_PRIMARY),
            ("Tab 2: Eksplorasi & Cari Rating BST", "Studi Kasus Nyata", "Cari 437 Place_Id unik berdasarkan rentang rata-rata rating (BST Pruning hemat 90,2%), plus modal Detail dengan grafik distribusi bintang ★1–★5 dan sampel User_Id.", C_SUCCESS),
            ("Tab 3: Visualisasi Pohon & Animasi", "Demo Presentasi", "Diagram pohon BST destinasi dalam SVG dengan animasi Mulai / Jeda / Langkah yang memperlihatkan perubahan isi Explicit Stack & Call Stack secara real-time.", C_ACCENT),
            ("Tab 4: Pseudocode & Analisis", "Ringkasan Teori", "Menampilkan penurunan formal Θ(n), tabel perbandingan komprehensif, dan pseudocode lengkap Iteratif vs Rekursif untuk ketiga traversal.", C_PRIMARY_DARK),
        ]
        for i, (t, tag, desc, col) in enumerate(tabs):
            c_i = i % 2
            r_i = i // 2
            x0 = 72 + c_i * 906
            y0 = 226 + r_i * 336
            draw_card(draw, (x0, y0, x0 + 870, y0 + 306), fill=C_WHITE, outline=col, width=3)
            draw.rounded_rectangle((x0 + 28, y0 + 24, x0 + 280, y0 + 62), radius=18, fill=col)
            draw.text((x0 + 46, y0 + 30), tag, font=F_TINY, fill=C_WHITE)
            draw.text((x0 + 28, y0 + 78), t, font=F_H2, fill=C_TEXT)
            draw_wrapped(draw, (x0 + 28, y0 + 130), desc, F_BODY, C_MUTED, 814, 8)

        # Bottom run command bar
        draw.rounded_rectangle((72, 912, 1848, 984), radius=14, fill=C_CODE_BG)
        draw.text((104, 932), "Cara Menjalankan:   python server.py   →   Buka http://127.0.0.1:8080/   (atau buka langsung web/index.html)", font=F_MONO_B, fill=C_CODE_ACC)

    elif sid == "10_kesimpulan":
        draw_card(draw, (72, 226, 1848, 640), fill=C_WHITE)
        draw.text((112, 260), "Tiga Hikmah Pembelajaran Utama (Analisis Kompleksitas Algoritma)", font=F_H2, fill=C_PRIMARY)
        lessons = [
            ("1. Big-O Bukan Segalanya di Dunia Nyata:", "Iteratif dan Rekursif sama-sama O(n), namun faktor konstan (overhead fungsi) dan memori tumpukan (Heap vs Call Stack) menentukan kecepatan dan keamanan sistem."),
            ("2. Karakteristik Data Nyata Sangat Berpengaruh:", "Dataset tourism_rating.csv memiliki rating diskrit 1–5 yang berulang, sehingga BST standar tanpa penyeimbang memanjang hingga h = 2.109 dan membuat Rekursif overflow."),
            ("3. Pilih Algoritma Sesuai Konteks:", "Gunakan Iteratif (Explicit Stack) untuk sistem produksi berskala besar. Gunakan Rekursif hanya jika pohon dijamin seimbang otomatis (AVL / Red-Black Tree)."),
        ]
        ly = 326
        for b, t in lessons:
            draw.text((112, ly), b, font=F_H3, fill=C_ACCENT)
            ly = draw_wrapped(draw, (112, ly + 36), t, F_BODY, C_TEXT, 1690, 6) + 18

        draw_card(draw, (72, 672, 1848, 960), fill=C_PRIMARY_DARK)
        draw.text((112, 712), "Siap Presentasi & Pengumpulan Tugas Besar!", font=F_TITLE, fill=C_WHITE)
        draw.text((112, 788), "• Aplikasi Web Interaktif:  http://127.0.0.1:8080/  (python server.py)", font=F_BODY, fill=(224, 244, 245))
        draw.text((112, 834), "• Laporan Lengkap:  LAPORAN_TUGAS_BESAR.md  |  Panduan Belajar:  Panduan_Belajar_dan_Makna_Tugas_Besar_AKA_BST.docx", font=F_BODY, fill=(224, 244, 245))
        draw.text((112, 880), "• Benchmark Python & Grafik SVG:  benchmark/bst_benchmark.py  &  benchmark/results/", font=F_BODY, fill=(255, 224, 195))

    SLIDES_DIR.mkdir(parents=True, exist_ok=True)
    out_png = SLIDES_DIR / f"{sid}.png"
    img.save(out_png, "PNG")
    return out_png


def build_video() -> None:
    manifest = json.loads(AUDIO_MANIFEST.read_text(encoding="utf-8"))
    scenes = manifest["scenes"]
    ffmpeg_exe = imageio_ffmpeg.get_ffmpeg_exe()
    CLIPS_DIR.mkdir(parents=True, exist_ok=True)

    clip_paths: list[Path] = []
    total = len(scenes)

    for idx, sc in enumerate(scenes):
        slide_png = render_slide(idx, total, sc)
        audio_mp3 = Path(sc["audio"])
        dur = float(sc["duration"]) + 0.55  # jeda napas halus antar slide
        clip_mp4 = CLIPS_DIR / f"{sc['id']}.mp4"

        fade_out_start = max(0.2, dur - 0.35)
        vf = f"fade=t=in:st=0:d=0.35,fade=t=out:st={fade_out_start:.2f}:d=0.35,format=yuv420p"

        cmd = [
            ffmpeg_exe,
            "-y",
            "-loop", "1",
            "-i", str(slide_png),
            "-i", str(audio_mp3),
            "-vf", vf,
            "-c:v", "libx264",
            "-preset", "veryfast",
            "-tune", "stillimage",
            "-crf", "20",
            "-r", "24",
            "-c:a", "aac",
            "-b:a", "192k",
            "-ar", "44100",
            "-ac", "2",
            "-t", f"{dur:.3f}",
            "-movflags", "+faststart",
            str(clip_mp4),
        ]
        print(f"[{idx + 1}/{total}] Encoding clip {clip_mp4.name} ({dur:.2f}s)...")
        proc = subprocess.run(cmd, stdout=subprocess.PIPE, stderr=subprocess.PIPE, text=True)
        if proc.returncode != 0:
            raise RuntimeError(f"ffmpeg failed on {sc['id']}: {proc.stderr[-500:]}")
        clip_paths.append(clip_mp4)

    # Gabungkan seluruh klip menjadi 1 MP4 final
    concat_file = CLIPS_DIR / "concat_list.txt"
    concat_lines = [f"file '{p.resolve().as_posix()}'" for p in clip_paths]
    concat_file.write_text("\n".join(concat_lines), encoding="utf-8")

    print(f"\nConcatenating {len(clip_paths)} clips into {OUT_MP4.name} ...")
    cmd_concat = [
        ffmpeg_exe,
        "-y",
        "-f", "concat",
        "-safe", "0",
        "-i", str(concat_file),
        "-c", "copy",
        "-movflags", "+faststart",
        str(OUT_MP4),
    ]
    proc = subprocess.run(cmd_concat, stdout=subprocess.PIPE, stderr=subprocess.PIPE, text=True)
    if proc.returncode != 0:
        raise RuntimeError(f"ffmpeg concat failed: {proc.stderr[-500:]}")

    size_mb = OUT_MP4.stat().st_size / (1024 * 1024)
    print(f"SUCCESS! Created {OUT_MP4} ({size_mb:.2f} MB)")


if __name__ == "__main__":
    build_video()
