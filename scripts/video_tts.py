"""
video_tts.py — Menghasilkan 10 klip narasi suara Bahasa Indonesia natural
menggunakan Microsoft Edge Neural TTS (id-ID-ArdiNeural) untuk
Video Penjelasan Tugas Besar Analisis Kompleksitas Algoritma (BST Traversal).
"""

from __future__ import annotations

import asyncio
import json
import re
import subprocess
from pathlib import Path

import edge_tts
import imageio_ffmpeg

ROOT = Path(__file__).resolve().parent.parent
AUDIO_DIR = ROOT / "video" / "audio"
VOICE = "id-ID-ArdiNeural"
RATE = "+3%"

SCENES = [
    {
        "id": "01_pembukaan",
        "chapter": "01 / 10  •  Pendahuluan & Dataset",
        "title": "Tugas Besar Analisis Kompleksitas Algoritma",
        "narration": (
            "Halo! Selamat datang di video penjelasan lengkap Tugas Besar Analisis Kompleksitas Algoritma. "
            "Pada proyek ini, kita membahas topik Traversal Pohon Biner, yaitu Preorder, Inorder, dan Postorder "
            "yang memiliki kompleksitas waktu O n, pada studi kasus Pariwisata Indonesia. "
            "Tujuan utamanya adalah menyusun data rating destinasi wisata ke dalam struktur Binary Search Tree, atau BST, "
            "lalu membandingkan secara ilmiah performa algoritma Iteratif dan Rekursif. "
            "Seluruh aplikasi dan pengujian kita menggunakan satu berkas dataset asli, yaitu tourism rating titik csv, "
            "yang berisi tepat sepuluh ribu baris penilaian wisatawan, mencakup empat ratus tiga puluh tujuh destinasi unik, "
            "tiga ratus wisatawan, dengan skala rating satu sampai lima bintang."
        ),
    },
    {
        "id": "02_mengapa_bst",
        "chapter": "02 / 10  •  Konsep BST & Kunci Komposit",
        "title": "Mengapa Data Rating Disusun ke dalam BST?",
        "narration": (
            "Pertanyaan pertama yang paling penting: mengapa data rating pariwisata perlu disusun ke dalam Binary Search Tree? "
            "Bayangkan jika sepuluh ribu data rating hanya disimpan pada daftar atau array biasa yang tidak terurut. "
            "Setiap kali pengguna ingin mencari destinasi dengan rating tinggi atau menampilkan daftar terurut, "
            "komputer terpaksa memeriksa semua data satu per satu dengan biaya O n. "
            "Dengan BST berbasis rating, setiap simpul memiliki aturan tegas: cabang kiri selalu berisi rating lebih kecil, "
            "dan cabang kanan selalu berisi rating lebih besar. "
            "Namun ada satu detail desain penting! Karena kolom Place Ratings hanya memiliki lima angka bulat, yaitu satu sampai lima, "
            "banyak sekali baris yang ratingnya sama. "
            "Kalau kita hanya memakai rating sebagai kunci tunggal, sepuluh ribu baris akan menyusut menjadi lima simpul saja. "
            "Oleh karena itu, kita menggunakan kunci komposit, yaitu pasangan rating dan record I D. "
            "Jika ratingnya sama, urutan ditentukan oleh record I D, sehingga seluruh sepuluh ribu baris tetap tersimpan unik dan terurut deterministik."
        ),
    },
    {
        "id": "03_bst_pruning",
        "chapter": "03 / 10  •  Bukti Nyata Percepatan Pencarian",
        "title": "Manfaat Nyata BST: Pemangkasan Cabang 90,2%",
        "narration": (
            "Lalu, seberapa besar manfaat penyusunan BST ini pada data asli kita? "
            "Pada Tab dua aplikasi web, kita menghitung rata-rata rating untuk seluruh empat ratus tiga puluh tujuh destinasi unik "
            "murni dari tourism rating titik csv, lalu menyusunnya ke dalam Balanced BST setinggi sembilan tingkat. "
            "Ketika pengguna mencari destinasi ber-rating tinggi pada rentang tiga koma lima sampai lima koma nol, "
            "BST melakukan teknik pemangkasan cabang, atau BST Pruning. "
            "Setiap kali rating sebuah simpul lebih kecil dari tiga koma lima, seluruh subpohon kirinya langsung diabaikan tanpa perlu diperiksa! "
            "Hasilnya luar biasa: seluruh tiga puluh tujuh destinasi terbaik ditemukan hanya dengan memeriksa empat puluh tiga simpul dari empat ratus tiga puluh tujuh destinasi. "
            "Artinya, BST menghemat sembilan puluh koma dua persen pemeriksaan dibandingkan pencarian linear biasa."
        ),
    },
    {
        "id": "04_tiga_traversal",
        "chapter": "04 / 10  •  Preorder, Inorder, Postorder",
        "title": "Memaknai Tiga Jenis Traversal Pohon Biner",
        "narration": (
            "Setelah pohon BST terbentuk, bagaimana cara kita mengunjungi seluruh simpulnya secara sistematis? "
            "Di sinilah peran tiga jenis traversal pohon biner: Inorder, Preorder, dan Postorder. "
            "Cara paling mudah menghafalnya adalah melihat awalan namanya, karena itu menunjukkan kapan simpul akar atau root dikunjungi. "
            "Pertama, Preorder: root dikunjungi di awal, lalu kiri, lalu kanan. Ini sangat berguna untuk menyimpan atau menyalin bentuk struktur BST. "
            "Kedua, Inorder: kiri dulu, lalu root di tengah, lalu kanan. Khusus pada BST, Inorder selalu menghasilkan daftar destinasi yang otomatis terurut dari rating terendah hingga tertinggi, tanpa perlu algoritma sorting tambahan! "
            "Ketiga, Postorder: kiri dulu, lalu kanan, baru root di akhir. Ini cocok untuk menghitung statistik agregat dari bawah ke atas, atau menghapus pohon dari memori dengan aman."
        ),
    },
    {
        "id": "05_iteratif_vs_rekursif",
        "chapter": "05 / 10  •  Iteratif vs Rekursif",
        "title": "Cara Kerja Explicit Stack vs Call Stack",
        "narration": (
            "Sekarang kita masuk ke inti mata kuliah Analisis Kompleksitas Algoritma: membandingkan implementasi Iteratif dan Rekursif. "
            "Pada versi Rekursif, kodenya memang sangat ringkas, hanya sekitar empat baris, karena fungsi memanggil dirinya sendiri untuk menelusuri anak kiri dan kanan. "
            "Di balik layar, setiap pemanggilan fungsi menyimpan jejak pada Call Stack milik sistem operasi atau runtime. "
            "Sebaliknya, pada versi Iteratif, kita tidak memanggil fungsi secara berulang. "
            "Kita menggunakan satu perulangan while dan mengelola tumpukan atau Explicit Stack sendiri di dalam memori Heap. "
            "Perbedaan lokasi penyimpanan tumpukan inilah, yaitu Heap pada Iteratif versus Call Stack pada Rekursif, "
            "yang nanti memicu perbedaan drastis pada kecepatan dan keamanan program saat ukuran data membesar."
        ),
    },
    {
        "id": "06_pembuktian_kompleksitas",
        "chapter": "06 / 10  •  Analisis Matematis O(n) & O(h)",
        "title": "Pembuktian Kompleksitas Waktu dan Ruang",
        "narration": (
            "Mari kita lihat pembuktian matematisnya. Mengapa Iteratif dan Rekursif sama-sama memiliki kompleksitas waktu Theta n atau O n? "
            "Pada algoritma Iteratif, setiap simpul dari n simpul dimasukkan ke dalam stack tepat satu kali dan dikeluarkan tepat satu kali. "
            "Jadi total operasi dasarnya berbanding lurus dengan n, yaitu Theta n. "
            "Pada algoritma Rekursif, jika subpohon kiri berisi k simpul dan subpohon kanan berisi n dikurang k dikurang satu simpul, "
            "maka relasi rekurensinya adalah T n sama dengan T k ditambah T n minus k minus satu ditambah konstanta c. "
            "Dengan metode substitusi, variabel k akan saling menghilangkan dan menghasilkan T n sama dengan Theta n. "
            "Artinya, mau pohonnya seimbang atau miring sekalipun, kelas waktunya tetap linier O n. "
            "Namun kompleksitas ruangnya bergantung pada tinggi pohon h, yaitu O h: hanya O log n saat pohon seimbang, tetapi membengkak menjadi O n saat pohon miring!"
        ),
    },
    {
        "id": "07_hasil_empiris",
        "chapter": "07 / 10  •  Hasil Pengujian 3 Skenario BST",
        "title": "Best Case, Average Case, dan Worst Case (n = 1 s.d. 10.000)",
        "narration": (
            "Untuk membuktikan teori tadi, kita menjalankan benchmark pada sebelas ukuran input, mulai dari satu hingga sepuluh ribu baris tourism rating titik csv, "
            "pada tiga skenario bentuk pohon! "
            "Pertama, Best Case atau Balanced BST: pada sepuluh ribu data, tinggi pohon hanya empat belas tingkat. "
            "Kedua kurva tumbuh linier sesuai teori O n, dengan Iteratif sedikit lebih cepat, satu koma tiga sembilan milidetik dibanding Rekursif satu koma delapan tujuh milidetik. "
            "Kedua, Average Case, yaitu penyisipan sesuai urutan asli file csv. Di sini muncul temuan yang sangat mengejutkan! "
            "Karena nilai rating satu sampai lima banyak yang berulang, pohon tidak terbentuk seimbang, melainkan membentuk rantai panjang setinggi dua ribu seratus sembilan tingkat! "
            "Akibatnya, bahkan pada skenario rata-rata, Rekursif sudah menabrak batas bawaan Call Stack Python seribu tingkat dan langsung mengalami Recursion Error mulai n lima ribu! "
            "Ketiga, Worst Case atau Skewed BST, ketika data dimasukkan terurut dari rating lima ke satu: tinggi pohon mencapai sepuluh ribu tingkat. "
            "Rekursif langsung gagal karena Stack Overflow, baik di Python mulai n seribu maupun di browser pada n sepuluh ribu, "
            "sedangkan Iteratif tetap berjalan lancar tanpa error dan dua koma tiga hingga tiga koma dua kali lebih cepat!"
        ),
    },
    {
        "id": "08_stack_dan_postorder",
        "chapter": "08 / 10  •  Memori Stack & Nuansa Postorder",
        "title": "Kedalaman Stack O(h) dan Fakta Menarik Postorder",
        "narration": (
            "Grafik batang berskala logaritmik ini memperlihatkan alasan mengapa Rekursif gagal. "
            "Garis putus merah adalah batas bawaan Call Stack Python sebesar seribu frame. "
            "Pada pohon seimbang, kedua algoritma hanya butuh tiga belas sampai empat belas tumpukan, sangat aman. "
            "Tetapi pada data asli maupun pohon miring, Call Stack Rekursif menembus dua ribu hingga sepuluh ribu frame! "
            "Sementara itu, pada Preorder Iteratif di pohon miring ke kiri, ukuran stack-nya bahkan hanya satu elemen! "
            "Ada satu nuansa cerdas yang juga bagus Anda sampaikan saat presentasi: pada Balanced BST, Postorder Rekursif sempat sedikit lebih cepat, "
            "yaitu dua koma satu enam milidetik dibanding Postorder Iteratif satu stack sebesar dua koma tujuh sembilan milidetik. "
            "Kenapa? Karena saat pohon sangat dangkal, biaya rekursi kecil, sementara Postorder Iteratif satu stack harus melakukan pengecekan ekstra pada puncak stack dan pointer last visited. "
            "Namun begitu pohon miring, Iteratif kembali menang telak sekaligus kebal dari Stack Overflow."
        ),
    },
    {
        "id": "09_tur_aplikasi",
        "chapter": "09 / 10  •  Demo Aplikasi Web Interaktif",
        "title": "Empat Modul Utama Aplikasi Web BST Pariwisata",
        "narration": (
            "Untuk memenuhi seluruh lima fitur wajib aplikasi di PDF, kita membangun aplikasi web interaktif yang bisa dijalankan cukup dengan perintah python server titik py. "
            "Tab pertama adalah Benchmark dan Grafik: pengguna bebas memilih Iteratif, Rekursif, atau Keduanya, memilih Preorder, Inorder, atau Postorder, "
            "menentukan input size tunggal maupun seri lengkap satu sampai sepuluh ribu, melihat tabel perbandingan, grafik interaktif skala linear maupun logaritmik, "
            "dan langsung mengunduh grafik P N G atau tabel C S V untuk laporan. "
            "Tab kedua adalah Eksplorasi dan Cari Rating BST, tempat kita mendemonstrasikan pemangkasan cabang sembilan puluh koma dua persen "
            "serta melihat detail distribusi bintang satu sampai lima tiap destinasi. "
            "Tab ketiga adalah Visualisasi Pohon dan Animasi langkah demi langkah, sehingga dosen bisa melihat langsung bagaimana isi Explicit Stack atau Call Stack berubah di tiap langkah. "
            "Dan Tab keempat merangkum pseudocode lengkap beserta tabel analisis perbandingan."
        ),
    },
    {
        "id": "10_kesimpulan",
        "chapter": "10 / 10  •  Kesimpulan & Hikmah Pembelajaran",
        "title": "Kesimpulan dan Pelajaran Utama untuk Presentasi",
        "narration": (
            "Sebagai penutup, ada tiga hikmah besar yang bisa Anda bawa dari Tugas Besar ini. "
            "Pertama, notasi Big O seperti O n memang penting untuk membaca laju pertumbuhan waktu, "
            "tetapi di dunia nyata faktor konstan dan cara penggunaan memori stack sangat menentukan apakah program berjalan cepat atau justru crash. "
            "Kedua, data nyata seperti tourism rating titik csv yang memiliki banyak nilai rating duplikat bisa membuat BST biasa menjadi sangat miring tanpa disadari. "
            "Ketiga, untuk sistem produksi berskala besar, pendekatan Iteratif dengan Explicit Stack adalah pilihan terbaik karena lebih cepat dan bebas Stack Overflow; "
            "sedangkan Rekursif sebaiknya hanya dipakai jika struktur pohon dijamin selalu seimbang otomatis seperti AVL Tree atau Red-Black Tree. "
            "Semoga penjelasan ini membantu Anda memahami tugas ini secara mendalam dan sukses saat presentasi nanti. Terima kasih!"
        ),
    },
]


def get_audio_duration(mp3_path: Path, ffmpeg_exe: str) -> float:
    proc = subprocess.run(
        [ffmpeg_exe, "-i", str(mp3_path)],
        stdout=subprocess.PIPE,
        stderr=subprocess.PIPE,
        text=True,
    )
    m = re.search(r"Duration:\s*(\d+):(\d+):(\d+\.\d+)", proc.stderr)
    if not m:
        raise RuntimeError(f"Could not parse duration for {mp3_path}: {proc.stderr[-300:]}")
    h, mn, sec = int(m.group(1)), int(m.group(2)), float(m.group(3))
    return h * 3600 + mn * 60 + sec


async def synth_all() -> None:
    AUDIO_DIR.mkdir(parents=True, exist_ok=True)
    ffmpeg_exe = imageio_ffmpeg.get_ffmpeg_exe()
    manifest = []

    for idx, sc in enumerate(SCENES, start=1):
        out_mp3 = AUDIO_DIR / f"{sc['id']}.mp3"
        print(f"[{idx}/{len(SCENES)}] Synthesizing {out_mp3.name} ...")
        comm = edge_tts.Communicate(sc["narration"], voice=VOICE, rate=RATE)
        await comm.save(str(out_mp3))
        dur = get_audio_duration(out_mp3, ffmpeg_exe)
        print(f"    -> {dur:.2f}s ({out_mp3.stat().st_size / 1024:.1f} KB)")
        manifest.append(
            {
                "id": sc["id"],
                "chapter": sc["chapter"],
                "title": sc["title"],
                "audio": str(out_mp3),
                "duration": round(dur, 3),
                "narration": sc["narration"],
            }
        )

    total = sum(m["duration"] for m in manifest)
    manifest_path = AUDIO_DIR / "manifest.json"
    manifest_path.write_text(json.dumps({"voice": VOICE, "total_seconds": round(total, 2), "scenes": manifest}, indent=2, ensure_ascii=False), encoding="utf-8")
    print(f"\nAll {len(manifest)} voiceover clips ready! Total duration: {total:.2f}s ({total / 60:.2f} min)")


if __name__ == "__main__":
    asyncio.run(synth_all())
