/**
 * benchmark.js — Engine Pengukuran Running Time Presisi Tinggi (Adaptive Timing)
 *
 * Mengatasi keterbatasan resolusi timer browser (Spectre mitigation ~5-100 µs)
 * dengan menjalankan warm-up JIT dan pengulangan adaptif sampai durasi kumulatif
 * cukup panjang, lalu menghitung rata-rata waktu eksekusi per traversal (ms).
 * Juga mendeteksi RangeError (Call Stack Overflow) pada skenario Skewed Rekursif.
 */

(function (global) {
  "use strict";

  const DEFAULT_SIZES = [1, 10, 20, 50, 100, 200, 437, 1000, 2500, 5000, 10000];

  let warmedUp = false;

  function warmupJIT(dataset) {
    if (warmedUp) return;
    const sample = global.TourismBST.getTourismRecords(250, dataset);
    const bst = global.TourismBST.buildBSTForScenario(sample, "balanced");
    for (const type of ["inorder", "preorder", "postorder"]) {
      for (let i = 0; i < 40; i++) {
        bst.traverse(type, "iterative", false);
        bst.traverse(type, "recursive", false);
      }
    }
    warmedUp = true;
  }

  /**
   * Mengukur 1 metode traversal dengan pengulangan adaptif untuk akurasi mikrodetik.
   */
  function measureSingle(bst, traversalType, method, n) {
    let maxStack = 0;
    let visitedCount = 0;
    let sampleOrder = null;

    // 1. Uji validitas & hitung kedalaman stack maksimum 1 kali
    try {
      const check = bst.traverse(traversalType, method, true);
      maxStack = check.maxStack;
      visitedCount = check.result.length;
      sampleOrder = check.result;
    } catch (err) {
      if (err instanceof RangeError || /stack/i.test(String(err.message))) {
        return {
          status: "overflow",
          avgMs: null,
          reps: 0,
          maxStack: bst.getHeight(),
          visitedCount: 0,
          error: "Maximum call stack size exceeded (Stack Overflow)",
          sampleOrder: null,
        };
      }
      throw err;
    }

    // 2. Pengukuran waktu murni tanpa overhead tracking stack
    const minReps = n <= 50 ? 600 : n <= 500 ? 180 : n <= 2000 ? 45 : 12;
    const maxReps = n <= 50 ? 8000 : n <= 500 ? 1500 : n <= 2000 ? 300 : 80;
    const targetDurationMs = 14;

    // Warm-up pendek untuk pohon saat ini
    bst.traverse(traversalType, method, false);

    let reps = 0;
    const tStart = performance.now();
    try {
      while (reps < minReps || (performance.now() - tStart < targetDurationMs && reps < maxReps)) {
        bst.traverse(traversalType, method, false);
        reps += 1;
      }
    } catch (err) {
      if (err instanceof RangeError || /stack/i.test(String(err.message))) {
        return {
          status: "overflow",
          avgMs: null,
          reps,
          maxStack: bst.getHeight(),
          visitedCount: 0,
          error: "Maximum call stack size exceeded (Stack Overflow)",
          sampleOrder: null,
        };
      }
      throw err;
    }

    const elapsedMs = performance.now() - tStart;
    const avgMs = elapsedMs / reps;

    return {
      status: "ok",
      avgMs,
      reps,
      maxStack,
      visitedCount,
      error: null,
      sampleOrder,
    };
  }

  /**
   * Menjalankan benchmark untuk 1 ukuran masukan n.
   * mode: "both" | "iterative" | "recursive"
   */
  function runSingleBenchmark({ n, traversal, scenario, mode, dataset }) {
    warmupJIT(dataset);

    const safeN = Math.max(1, Math.min(20000, Math.floor(Number(n) || 1)));
    const records = global.TourismBST.getTourismRecords(safeN, dataset);
    const bst = global.TourismBST.buildBSTForScenario(records, scenario);
    const treeHeight = bst.getHeight();
    const idealHeight = Math.floor(Math.log2(safeN)) + 1;

    let iterRes = null;
    let recRes = null;

    if (mode === "both" || mode === "iterative") {
      iterRes = measureSingle(bst, traversal, "iterative", safeN);
    }
    if (mode === "both" || mode === "recursive") {
      recRes = measureSingle(bst, traversal, "recursive", safeN);
    }

    // Verifikasi kesamaan output jika keduanya berhasil
    let outputMatches = null;
    if (iterRes && recRes && iterRes.status === "ok" && recRes.status === "ok") {
      const a = iterRes.sampleOrder;
      const b = recRes.sampleOrder;
      outputMatches =
        a.length === b.length &&
        (a.length === 0 ||
          (a[0].recordId === b[0].recordId &&
            a[a.length - 1].recordId === b[b.length - 1].recordId &&
            a[a.length >> 1].recordId === b[b.length >> 1].recordId));
    }

    // Bebaskan array besar setelah verifikasi agar hemat memori
    if (iterRes) iterRes.sampleOrder = null;
    if (recRes) recRes.sampleOrder = null;

    let ratio = null;
    let faster = "-";
    if (iterRes && recRes) {
      if (recRes.status === "overflow" && iterRes.status === "ok") {
        faster = "Iteratif (Rekursif Stack Overflow)";
      } else if (iterRes.status === "ok" && recRes.status === "ok" && iterRes.avgMs > 0) {
        ratio = recRes.avgMs / iterRes.avgMs;
        if (Math.abs(ratio - 1) < 0.05) {
          faster = "Seimbang (~1.00×)";
        } else if (ratio > 1) {
          faster = `Iteratif (${ratio.toFixed(2)}× lebih cepat)`;
        } else {
          faster = `Rekursif (${(1 / ratio).toFixed(2)}× lebih cepat)`;
        }
      }
    } else if (iterRes) {
      faster = "Hanya Iteratif";
    } else if (recRes) {
      faster = recRes.status === "overflow" ? "Stack Overflow!" : "Hanya Rekursif";
    }

    return {
      id: `${scenario}-${traversal}-${safeN}`,
      n: safeN,
      scenario,
      traversal,
      mode,
      treeHeight,
      idealHeight,
      iterMs: iterRes ? iterRes.avgMs : null,
      iterStatus: iterRes ? iterRes.status : "skipped",
      iterStack: iterRes ? iterRes.maxStack : null,
      iterReps: iterRes ? iterRes.reps : 0,
      recMs: recRes ? recRes.avgMs : null,
      recStatus: recRes ? recRes.status : "skipped",
      recStack: recRes ? recRes.maxStack : null,
      recReps: recRes ? recRes.reps : 0,
      ratio,
      faster,
      outputMatches,
      dataSource: safeN <= 437 ? "437 Destinasi Asli" : "Destinasi + Rating Asli",
    };
  }

  /**
   * Menjalankan seri multi-ukuran secara asinkron per frame agar UI tetap responsif
   * dan progress bar ter-update secara real-time.
   */
  async function runBatchBenchmark({ sizes, traversal, scenario, mode, dataset, onProgress }) {
    const cleanSizes = Array.from(
      new Set(
        sizes
          .map((s) => Math.floor(Number(s)))
          .filter((s) => Number.isFinite(s) && s >= 1 && s <= 20000)
      )
    ).sort((a, b) => a - b);

    const rows = [];
    for (let i = 0; i < cleanSizes.length; i++) {
      const n = cleanSizes[i];
      // Beri ruang bagi browser me-repaint indikator progres
      await new Promise((resolve) => setTimeout(resolve, 12));
      const row = runSingleBenchmark({ n, traversal, scenario, mode, dataset });
      rows.push(row);
      if (typeof onProgress === "function") {
        onProgress(i + 1, cleanSizes.length, row);
      }
    }
    return rows;
  }

  function parseSizeList(input) {
    return String(input)
      .split(/[,;\s]+/)
      .map((s) => parseInt(s.trim(), 10))
      .filter((n) => Number.isFinite(n) && n >= 1 && n <= 20000);
  }

  global.BenchmarkEngine = {
    DEFAULT_SIZES,
    runSingleBenchmark,
    runBatchBenchmark,
    parseSizeList,
  };
})(window);
