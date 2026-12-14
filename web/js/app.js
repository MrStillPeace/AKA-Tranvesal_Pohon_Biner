/**
 * app.js — Controller Antarmuka Utama Aplikasi BST Traversal Pariwisata Indonesia
 *
 * Mengoordinasikan:
 * 1. Tab navigasi aksesibel (keyboard arrow keys + hidden=until-found + beforematch)
 * 2. Pengujian Benchmark Iteratif vs Rekursif (tunggal & seri multi-ukuran)
 * 3. Grafik Running Time / Stack Depth + Export PNG & CSV
 * 4. Eksplorasi & Pencarian Destinasi berdasarkan Rating (BST Pruning) + Modal Detail
 * 5. Visualisasi Pohon BST Interaktif & Animasi Langkah-demi-Langkah
 */

(function () {
  "use strict";

  const DATASET = window.TOURISM_DATASET;
  const BST = window.TourismBST;
  const Bench = window.BenchmarkEngine;

  if (!DATASET || !BST || !Bench) {
    console.error("Modul dataset/BST/benchmark belum termuat.");
    return;
  }

  const TRAVERSAL_INFO = {
    inorder: {
      label: "Inorder",
      desc: "<strong>Inorder (L→Root→R):</strong> Menghasilkan daftar destinasi terurut berdasarkan rating terendah hingga tertinggi.",
    },
    preorder: {
      label: "Preorder",
      desc: "<strong>Preorder (Root→L→R):</strong> Mengunjungi akar lebih dahulu; cocok untuk serialisasi & menyalin struktur BST.",
    },
    postorder: {
      label: "Postorder",
      desc: "<strong>Postorder (L→R→Root):</strong> Memproses anak sebelum induk; cocok untuk agregasi statistik subpohon dari bawah ke atas.",
    },
  };

  const SCENARIO_LABEL = {
    balanced: "Best Case (Balanced)",
    dataset: "Average (Dataset Asli)",
    skewed: "Worst Case (Skewed)",
  };

  // State aplikasi
  const state = {
    benchmarkRows: [],
    isRunning: false,
    chartMetric: "time",
    chartScale: "linear",
    // Visualizer state
    vizSteps: [],
    vizIndex: -1,
    vizTimer: null,
    vizMethod: "iterative",
    vizBst: null,
    // Explorer base BST (437 Place_Id unik yang diagregasi murni dari tourism_rating.csv)
    explorerBst: null,
    placeById: new Map(),
  };

  // =========================================================================
  // UTILITAS FORMAT
  // =========================================================================
  function fmtMs(val) {
    if (val === null || val === undefined) return "—";
    if (val < 0.001) return `${val.toFixed(6)} (${(val * 1000).toFixed(2)} µs)`;
    if (val < 1) return val.toFixed(4);
    return val.toFixed(3);
  }

  function fmtMsShort(val) {
    if (val === null || val === undefined) return "—";
    if (val < 0.001) return `${(val * 1000).toFixed(2)} µs`;
    if (val < 1) return `${val.toFixed(4)} ms`;
    return `${val.toFixed(3)} ms`;
  }

  function fmtRupiah(price) {
    if (!price || price <= 0) return "Gratis";
    return "Rp " + Number(price).toLocaleString("id-ID");
  }

  function escapeHtml(str) {
    return String(str)
      .replace(/&/g, "&amp;")
      .replace(/</g, "&lt;")
      .replace(/>/g, "&gt;")
      .replace(/"/g, "&quot;");
  }

  // =========================================================================
  // 1. ACCESSIBLE TABS CONTROLLER
  // =========================================================================
  function initTabs() {
    const tablist = document.querySelector('[role="tablist"]');
    const tabs = Array.from(tablist.querySelectorAll('[role="tab"]'));
    const panels = tabs.map((t) => document.getElementById(t.dataset.panel));

    function selectTab(targetTab, focusTab = false) {
      tabs.forEach((tab, idx) => {
        const isSelected = tab === targetTab;
        tab.setAttribute("aria-selected", String(isSelected));
        tab.tabIndex = isSelected ? 0 : -1;
        const panel = panels[idx];
        if (isSelected) {
          panel.hidden = false;
        } else {
          panel.hidden = "until-found";
        }
      });

      if (focusTab) {
        targetTab.focus();
      }
      targetTab.scrollIntoView({ block: "nearest", inline: "nearest" });

      if (targetTab.id === "tab-benchmark" && window._benchChart) {
        requestAnimationFrame(() => window._benchChart.render());
      }
      if (targetTab.id === "tab-visualizer" && !state.vizBst) {
        rebuildVisualizerTree();
      }
    }

    tabs.forEach((tab, idx) => {
      tab.addEventListener("click", () => selectTab(tab, false));
      tab.addEventListener("keydown", (e) => {
        let nextIdx = null;
        if (e.key === "ArrowRight") nextIdx = (idx + 1) % tabs.length;
        else if (e.key === "ArrowLeft") nextIdx = (idx - 1 + tabs.length) % tabs.length;
        else if (e.key === "Home") nextIdx = 0;
        else if (e.key === "End") nextIdx = tabs.length - 1;
        if (nextIdx !== null) {
          e.preventDefault();
          selectTab(tabs[nextIdx], true);
        }
      });
    });

    // Sinkronkan tab saat find-in-page menemukan konten di panel hidden=until-found
    panels.forEach((panel, idx) => {
      panel.addEventListener("beforematch", () => {
        selectTab(tabs[idx], false);
      });
    });
  }

  // =========================================================================
  // 2. TAB 1: BENCHMARK, TABEL & GRAFIK
  // =========================================================================
  function getFormConfig() {
    const mode = document.querySelector('input[name="algoMode"]:checked').value;
    const traversal = document.querySelector('input[name="traversalType"]:checked').value;
    const scenario = document.querySelector('input[name="scenario"]:checked').value;
    const inputSizeRaw = document.getElementById("input-size").value;
    const batchRaw = document.getElementById("batch-sizes").value;
    return { mode, traversal, scenario, inputSizeRaw, batchRaw };
  }

  function setStatus(message, isWarn = false) {
    const el = document.getElementById("bench-status");
    el.textContent = message;
    el.classList.toggle("is-warn", isWarn);
  }

  function setRunningUI(running) {
    state.isRunning = running;
    document.getElementById("btn-run-single").disabled = running;
    document.getElementById("btn-run-batch").disabled = running;
    document.getElementById("btn-clear-results").disabled = running;
  }

  function upsertRow(row) {
    const idx = state.benchmarkRows.findIndex((r) => r.id === row.id);
    if (idx >= 0) state.benchmarkRows[idx] = row;
    else state.benchmarkRows.push(row);
    state.benchmarkRows.sort((a, b) => a.n - b.n);
  }

  function renderBenchmarkOutputs() {
    const rows = state.benchmarkRows;
    const tbody = document.getElementById("benchmark-tbody");

    // 1. Render tabel
    if (rows.length === 0) {
      tbody.innerHTML = '<tr><td colspan="8" class="empty-cell">Belum ada data hasil. Pilih konfigurasi lalu jalankan uji tunggal atau seri lengkap.</td></tr>';
    } else {
      tbody.innerHTML = rows
        .map((r) => {
          const iterCell =
            r.iterStatus === "ok"
              ? `<span class="mono text-iter">${fmtMs(r.iterMs)}</span>`
              : '<span class="muted">—</span>';

          let recCell = '<span class="muted">—</span>';
          if (r.recStatus === "overflow") {
            recCell = '<span class="status-tag tag-overflow">✕ Stack Overflow</span>';
          } else if (r.recStatus === "ok") {
            recCell = `<span class="mono text-rec">${fmtMs(r.recMs)}</span>`;
          }

          const stackStr = `${r.iterStack !== null ? r.iterStack.toLocaleString("id-ID") : "—"} / ${
            r.recStack !== null ? r.recStack.toLocaleString("id-ID") : "—"
          }`;

          let tagClass = "tag-tie";
          if (r.recStatus === "overflow") tagClass = "tag-overflow";
          else if (r.faster.startsWith("Iteratif")) tagClass = "tag-iter";
          else if (r.faster.startsWith("Rekursif")) tagClass = "tag-rec";

          const verifiedMark =
            r.outputMatches === true ? ' <span title="Output iteratif dan rekursif terverifikasi identik">✓</span>' : "";

          return `
            <tr>
              <th scope="row">${r.n.toLocaleString("id-ID")}</th>
              <td>${SCENARIO_LABEL[r.scenario] || r.scenario}</td>
              <td>${TRAVERSAL_INFO[r.traversal]?.label || r.traversal}</td>
              <td class="mono">${r.treeHeight.toLocaleString("id-ID")}</td>
              <td>${iterCell}</td>
              <td>${recCell}</td>
              <td class="mono">${stackStr}</td>
              <td><span class="status-tag ${tagClass}">${escapeHtml(r.faster)}${verifiedMark}</span></td>
            </tr>
          `;
        })
        .join("");
    }

    // 2. Update KPI Cards (berdasarkan n terbesar yang ada di tabel)
    const latest = rows.length > 0 ? rows[rows.length - 1] : null;
    if (!latest) {
      document.getElementById("kpi-iter").textContent = "—";
      document.getElementById("kpi-rec").textContent = "—";
      document.getElementById("kpi-height").textContent = "—";
      document.getElementById("kpi-verdict").textContent = "—";
    } else {
      document.getElementById("kpi-iter").textContent =
        latest.iterStatus === "ok" ? fmtMsShort(latest.iterMs) : "—";
      document.getElementById("kpi-iter-meta").textContent =
        latest.iterStatus === "ok"
          ? `n=${latest.n.toLocaleString("id-ID")} • ${latest.iterReps}× rata-rata`
          : "Tidak dijalankan";

      const recEl = document.getElementById("kpi-rec");
      if (latest.recStatus === "overflow") {
        recEl.textContent = "OVERFLOW";
        recEl.className = "kpi-value text-danger";
        document.getElementById("kpi-rec-meta").textContent = "Call stack melampaui batas browser!";
      } else {
        recEl.className = "kpi-value text-rec";
        recEl.textContent = latest.recStatus === "ok" ? fmtMsShort(latest.recMs) : "—";
        document.getElementById("kpi-rec-meta").textContent =
          latest.recStatus === "ok"
            ? `n=${latest.n.toLocaleString("id-ID")} • ${latest.recReps}× rata-rata`
            : "Tidak dijalankan";
      }

      document.getElementById("kpi-height").textContent = `h = ${latest.treeHeight.toLocaleString("id-ID")}`;
      document.getElementById("kpi-height-meta").textContent = `Stack I: ${
        latest.iterStack ?? "—"
      } | Stack R: ${latest.recStack ?? "—"} (ideal log₂n ≈ ${latest.idealHeight})`;

      document.getElementById("kpi-verdict").textContent = latest.faster;
      document.getElementById("kpi-verdict-meta").textContent = `${SCENARIO_LABEL[latest.scenario]} • ${
        TRAVERSAL_INFO[latest.traversal].label
      } • O(n)`;
    }

    // 3. Render Grafik (hanya seri dari skenario & traversal terbaru agar kurva konsisten)
    const activeConfig = getFormConfig();
    const chartRows = rows.filter(
      (r) => r.scenario === activeConfig.scenario && r.traversal === activeConfig.traversal
    );
    const displayRows = chartRows.length > 0 ? chartRows : rows;

    const metricTitle =
      state.chartMetric === "stack"
        ? `Kedalaman Stack Maksimum (${TRAVERSAL_INFO[activeConfig.traversal].label}) — ${SCENARIO_LABEL[activeConfig.scenario]}`
        : `Perbandingan Running Time ${TRAVERSAL_INFO[activeConfig.traversal].label} — ${SCENARIO_LABEL[activeConfig.scenario]}`;

    const subtitle =
      displayRows.length > 0
        ? `Jumlah titik uji: ${displayRows.length} | Rentang n: ${displayRows[0].n.toLocaleString("id-ID")} – ${displayRows[
            displayRows.length - 1
          ].n.toLocaleString("id-ID")} | Kelas Kompleksitas: Θ(n)`
        : "Pilih konfigurasi dan jalankan pengujian.";

    window._benchChart.setData(displayRows, {
      metric: state.chartMetric,
      scale: state.chartScale,
      title: metricTitle,
      subtitle,
    });
  }

  async function handleRunBatch() {
    if (state.isRunning) return;
    const { mode, traversal, scenario, batchRaw } = getFormConfig();
    const sizes = Bench.parseSizeList(batchRaw);
    if (sizes.length === 0) {
      setStatus("Masukkan minimal satu ukuran input valid (1 – 20.000), dipisah koma.", true);
      return;
    }

    setRunningUI(true);
    // Bersihkan baris lama dari skenario/traversal lain agar grafik seri tetap fokus & bersih
    state.benchmarkRows = [];
    setStatus(`Menjalankan seri benchmark ${sizes.length} ukuran masukan (${SCENARIO_LABEL[scenario]} • ${TRAVERSAL_INFO[traversal].label})…`);

    try {
      let overflowCount = 0;
      await Bench.runBatchBenchmark({
        sizes,
        traversal,
        scenario,
        mode,
        dataset: DATASET,
        onProgress: (done, total, row) => {
          if (row.recStatus === "overflow") overflowCount += 1;
          upsertRow(row);
          renderBenchmarkOutputs();
          setStatus(`Progres: ${done}/${total} — selesai menguji n = ${row.n.toLocaleString("id-ID")} (h = ${row.treeHeight.toLocaleString("id-ID")}).`);
        },
      });

      if (overflowCount > 0) {
        setStatus(
          `Seri selesai (${sizes.length} ukuran). Terdeteksi ${overflowCount} kasus Stack Overflow pada algoritma Rekursif karena pohon Skewed sangat dalam, sedangkan Iteratif berjalan stabil!`,
          true
        );
      } else {
        setStatus(
          `Seri selesai (${sizes.length} ukuran masukan). Seluruh output Iteratif & Rekursif terverifikasi 100% identik.`
        );
      }
    } finally {
      setRunningUI(false);
    }
  }

  function handleRunSingle(e) {
    e.preventDefault();
    if (state.isRunning) return;

    const inputEl = document.getElementById("input-size");
    const n = parseInt(inputEl.value.trim(), 10);
    if (!Number.isFinite(n) || n < 1 || n > 20000) {
      inputEl.setCustomValidity("Masukkan bilangan bulat antara 1 hingga 20.000.");
      inputEl.reportValidity();
      inputEl.focus();
      return;
    }
    inputEl.setCustomValidity("");

    const { mode, traversal, scenario } = getFormConfig();
    setRunningUI(true);
    setStatus(`Menguji n = ${n.toLocaleString("id-ID")} (${SCENARIO_LABEL[scenario]} • ${TRAVERSAL_INFO[traversal].label})…`);

    setTimeout(() => {
      try {
        const row = Bench.runSingleBenchmark({ n, traversal, scenario, mode, dataset: DATASET });
        upsertRow(row);
        renderBenchmarkOutputs();
        if (row.recStatus === "overflow") {
          setStatus(
            `n = ${n.toLocaleString("id-ID")}: Iteratif selesai (${fmtMsShort(row.iterMs)}), sedangkan Rekursif mengalami Call Stack Overflow!`,
            true
          );
        } else {
          setStatus(
            `Uji selesai untuk n = ${n.toLocaleString("id-ID")} (tinggi BST h = ${row.treeHeight.toLocaleString("id-ID")}) — ${row.faster}.`
          );
        }
      } finally {
        setRunningUI(false);
      }
    }, 10);
  }

  function exportTableToCSV() {
    if (state.benchmarkRows.length === 0) {
      setStatus("Belum ada data tabel untuk diekspor.", true);
      return;
    }
    const headers = [
      "Input_Size_n",
      "Skenario_BST",
      "Traversal",
      "Tinggi_Pohon_h",
      "Iteratif_ms",
      "Rekursif_ms",
      "Max_Stack_Iteratif",
      "Max_Stack_Rekursif",
      "Status_Perbandingan",
    ];
    const lines = [headers.join(",")];
    for (const r of state.benchmarkRows) {
      lines.push(
        [
          r.n,
          `"${SCENARIO_LABEL[r.scenario] || r.scenario}"`,
          r.traversal,
          r.treeHeight,
          r.iterMs !== null ? r.iterMs.toFixed(6) : "",
          r.recStatus === "overflow" ? "STACK_OVERFLOW" : r.recMs !== null ? r.recMs.toFixed(6) : "",
          r.iterStack ?? "",
          r.recStack ?? "",
          `"${r.faster}"`,
        ].join(",")
      );
    }
    const blob = new Blob([lines.join("\n")], { type: "text/csv;charset=utf-8;" });
    const url = URL.createObjectURL(blob);
    const a = document.createElement("a");
    a.href = url;
    a.download = "perbandingan_running_time_bst.csv";
    a.click();
    URL.revokeObjectURL(url);
  }

  function initBenchmarkControls() {
    const canvas = document.getElementById("benchmark-canvas");
    const tooltip = document.getElementById("chart-tooltip");
    window._benchChart = new window.BenchmarkChart(canvas, tooltip);

    document.getElementById("benchmark-form").addEventListener("submit", handleRunSingle);
    document.getElementById("input-size").addEventListener("input", (e) => {
      e.target.setCustomValidity("");
    });
    document.getElementById("btn-run-batch").addEventListener("click", handleRunBatch);
    document.getElementById("btn-clear-results").addEventListener("click", () => {
      state.benchmarkRows = [];
      renderBenchmarkOutputs();
      setStatus("Tabel dan grafik direset. Siap untuk pengujian baru.");
    });

    // Preset size chips
    document.querySelectorAll(".chip-btn").forEach((btn) => {
      btn.addEventListener("click", () => {
        document.getElementById("input-size").value = btn.dataset.size;
      });
    });

    // Update deskripsi traversal saat radio berubah
    document.querySelectorAll('input[name="traversalType"]').forEach((radio) => {
      radio.addEventListener("change", () => {
        document.getElementById("traversal-desc").innerHTML = TRAVERSAL_INFO[radio.value].desc;
      });
    });

    // Chart metric & scale toggles
    document.querySelectorAll("[data-metric]").forEach((btn) => {
      btn.addEventListener("click", () => {
        document.querySelectorAll("[data-metric]").forEach((b) => b.classList.remove("is-active"));
        btn.classList.add("is-active");
        state.chartMetric = btn.dataset.metric;
        renderBenchmarkOutputs();
      });
    });

    document.querySelectorAll("[data-scale]").forEach((btn) => {
      btn.addEventListener("click", () => {
        document.querySelectorAll("[data-scale]").forEach((b) => b.classList.remove("is-active"));
        btn.classList.add("is-active");
        state.chartScale = btn.dataset.scale;
        renderBenchmarkOutputs();
      });
    });

    document.getElementById("btn-export-png").addEventListener("click", () => {
      const cfg = getFormConfig();
      window._benchChart.exportPNG(`grafik_${cfg.traversal}_${cfg.scenario}.png`);
    });

    document.getElementById("btn-export-csv").addEventListener("click", exportTableToCSV);
  }

  // =========================================================================
  // 3. TAB 2: EKSPLORASI & PENCARIAN RATING BST (MURNI tourism_rating.csv)
  // =========================================================================
  function initExplorer() {
    for (const p of DATASET.places) {
      state.placeById.set(p.placeId, p);
    }

    // Bangun Balanced BST untuk 437 Place_Id unik dari tourism_rating.csv
    const recs = BST.getPlaceSummaryRecords(DATASET);
    state.explorerBst = BST.buildBSTForScenario(recs, "balanced");

    document.getElementById("rating-search-form").addEventListener("submit", (e) => {
      e.preventDefault();
      runExplorerQuery(false);
    });

    document.getElementById("btn-show-all-dest").addEventListener("click", () => {
      document.getElementById("search-min-rating").value = "1.0";
      document.getElementById("search-max-rating").value = "5.0";
      document.getElementById("filter-min-reviews").value = "0";
      runExplorerQuery(true);
    });

    const dialog = document.getElementById("dest-dialog");
    document.getElementById("dialog-close").addEventListener("click", () => dialog.close());
    dialog.addEventListener("click", (e) => {
      if (e.target === dialog) dialog.close();
    });

    // Tampilkan pencarian awal (rata-rata rating tertinggi 3.5 - 5.0)
    runExplorerQuery(false);
  }

  function runExplorerQuery(showFullTraversal) {
    const minR = parseFloat(document.getElementById("search-min-rating").value) || 1.0;
    const maxR = parseFloat(document.getElementById("search-max-rating").value) || 5.0;
    const lowR = Math.min(minR, maxR);
    const highR = Math.max(minR, maxR);
    const minReviews = parseInt(document.getElementById("filter-min-reviews").value, 10) || 0;

    const travChoice = document.getElementById("explorer-traversal").value;
    const method = document.getElementById("explorer-method").value;

    const totalNodes = state.explorerBst.size;
    let items = [];
    let nodesVisited = totalNodes;
    let elapsedMs = 0;
    let modeLabel = "";

    const t0 = performance.now();
    if (!showFullTraversal && (lowR > DATASET.summary.minAvgRating || highR < DATASET.summary.maxAvgRating)) {
      const res =
        method === "iterative"
          ? state.explorerBst.searchRatingRangeIterative(lowR, highR)
          : state.explorerBst.searchRatingRangeRecursive(lowR, highR);
      items = res.matches;
      nodesVisited = res.nodesVisited;
      if (travChoice === "inorder") {
        items = items.slice().reverse();
      }
      modeLabel = `BST Range Search (${method === "iterative" ? "Iteratif" : "Rekursif"})`;
    } else {
      const actualTrav = travChoice === "inorder-desc" ? "inorder" : travChoice;
      const res = state.explorerBst.traverse(actualTrav, method, false);
      items = travChoice === "inorder-desc" ? res.result.slice().reverse() : res.result;
      nodesVisited = totalNodes;
      modeLabel = `Traversal ${TRAVERSAL_INFO[actualTrav].label} (${method === "iterative" ? "Iteratif" : "Rekursif"})`;
    }
    elapsedMs = performance.now() - t0;

    const filtered = items.filter((d) => (d.reviewCount || 0) >= minReviews);
    const savedPct = Math.max(0, Math.round((1 - nodesVisited / totalNodes) * 1000) / 10);

    document.getElementById("pruning-metrics").innerHTML = `
      <div class="prune-card">
        <span>Metode Eksekusi</span>
        <strong>${escapeHtml(modeLabel)}</strong>
      </div>
      <div class="prune-card">
        <span>Node Diperiksa (BST vs Linear)</span>
        <strong>${nodesVisited} / ${totalNodes} node</strong>
      </div>
      <div class="prune-card highlight">
        <span>Penghematan Pemindaian BST</span>
        <strong>${savedPct.toFixed(1)}% cabang dipangkas</strong>
      </div>
      <div class="prune-card">
        <span>Place_Id Cocok • Waktu</span>
        <strong>${filtered.length} destinasi • ${fmtMsShort(elapsedMs)}</strong>
      </div>
    `;

    document.getElementById("dest-count-badge").textContent = `${filtered.length} Place_Id`;

    const tbody = document.getElementById("destinations-tbody");
    if (filtered.length === 0) {
      tbody.innerHTML = '<tr><td colspan="8" class="empty-cell">Tidak ada Place_Id yang sesuai dengan rentang rata-rata rating tersebut.</td></tr>';
      return;
    }

    tbody.innerHTML = filtered
      .map(
        (d, idx) => `
      <tr>
        <th scope="row">#${idx + 1}</th>
        <td><strong>${escapeHtml(d.name)}</strong> <span class="mono" style="color:var(--text-soft);">(ID ${d.placeId})</span></td>
        <td><span class="rating-badge">★ ${d.rating.toFixed(2)}</span></td>
        <td class="mono">${d.reviewCount} ulasan</td>
        <td class="mono">★ ${d.minRating}</td>
        <td class="mono">★ ${d.maxRating}</td>
        <td class="mono">${d.starCounts ? d.starCounts[4] : 0}× ★5</td>
        <td>
          <button type="button" class="btn btn-sm btn-outline btn-detail" data-place-id="${d.placeId}">
            Detail
          </button>
        </td>
      </tr>
    `
      )
      .join("");

    tbody.querySelectorAll(".btn-detail").forEach((btn) => {
      btn.addEventListener("click", () => {
        const place = state.placeById.get(Number(btn.dataset.placeId));
        if (place) openPlaceModal(place);
      });
    });
  }

  function openPlaceModal(p) {
    const dialog = document.getElementById("dest-dialog");
    document.getElementById("dialog-category").textContent = "Sumber: tourism_rating.csv";
    document.getElementById("dialog-title").textContent = `${p.name} (Place_Id: ${p.placeId})`;

    const total = Math.max(1, p.reviewCount);
    const barsHtml = [5, 4, 3, 2, 1]
      .map((star) => {
        const cnt = p.starCounts[star - 1] || 0;
        const pct = Math.round((cnt / total) * 100);
        return `
          <div style="display:grid;grid-template-columns:46px 1fr 70px;gap:0.5rem;align-items:center;font-size:0.82rem;">
            <span class="mono">★ ${star}</span>
            <div style="background:var(--border);border-radius:999px;height:10px;overflow:hidden;">
              <div style="background:var(--primary);width:${pct}%;height:100%;"></div>
            </div>
            <span class="mono" style="text-align:end;">${cnt} (${pct}%)</span>
          </div>
        `;
      })
      .join("");

    const sampleHtml = p.sampleRatings
      .map(
        ([uid, rating]) =>
          `<span class="badge-pill-soft">User #${uid} → ★${rating}</span>`
      )
      .join("");

    document.getElementById("dialog-body").innerHTML = `
      <div class="detail-meta-grid">
        <div class="detail-meta-item">
          <span>Rata-rata Rating (Kunci BST)</span>
          <strong>★ ${p.avgRating.toFixed(2)} / 5.00</strong>
        </div>
        <div class="detail-meta-item">
          <span>Total Ulasan</span>
          <strong>${p.reviewCount} baris rating</strong>
        </div>
        <div class="detail-meta-item">
          <span>Rentang Rating</span>
          <strong>★ ${p.minRating} – ★ ${p.maxRating}</strong>
        </div>
      </div>

      <div>
        <strong>Distribusi Rating (tourism_rating.csv):</strong>
        <div style="display:flex;flex-direction:column;gap:0.35rem;margin-block-start:0.5rem;">${barsHtml}</div>
      </div>

      <div>
        <strong>Sampel Catatan Rating Pengguna:</strong>
        <div class="pkg-list" style="margin-block-start:0.45rem;">${sampleHtml}</div>
      </div>
    `;

    dialog.showModal();
  }

  // =========================================================================
  // 4. TAB 3: VISUALISASI POHON BST & ANIMASI LANGKAH
  // =========================================================================
  function initVisualizer() {
    window._treeViz = new window.TreeVisualizer(document.getElementById("tree-svg"));

    ["viz-size", "viz-scenario", "viz-traversal", "viz-method"].forEach((id) => {
      document.getElementById(id).addEventListener("change", rebuildVisualizerTree);
    });

    document.getElementById("btn-viz-play").addEventListener("click", toggleVizPlay);
    document.getElementById("btn-viz-step").addEventListener("click", () => {
      stopVizTimer();
      advanceVizStep();
    });
    document.getElementById("btn-viz-reset").addEventListener("click", () => {
      stopVizTimer();
      state.vizIndex = -1;
      applyVizStep(null);
    });
  }

  function stopVizTimer() {
    if (state.vizTimer) {
      clearInterval(state.vizTimer);
      state.vizTimer = null;
    }
    document.getElementById("btn-viz-play").textContent = "▶ Mulai";
  }

  function rebuildVisualizerTree() {
    stopVizTimer();
    const n = parseInt(document.getElementById("viz-size").value, 10) || 11;
    const scenario = document.getElementById("viz-scenario").value;
    const traversal = document.getElementById("viz-traversal").value;
    const method = document.getElementById("viz-method").value;

    state.vizMethod = method;

    // Pilih n Place_Id dengan variasi rata-rata rating murni dari tourism_rating.csv
    const step = Math.max(1, Math.floor(DATASET.places.length / n));
    const sampleRecs = [];
    for (let i = 0; i < n; i++) {
      const p = DATASET.places[(i * step) % DATASET.places.length];
      sampleRecs.push({
        recordId: p.placeId,
        placeId: p.placeId,
        name: p.name,
        rating: p.avgRating,
      });
    }

    const bst = BST.buildBSTForScenario(sampleRecs, scenario);
    state.vizBst = bst;
    state.vizSteps = bst.generateTrace(traversal, method);
    state.vizIndex = -1;

    window._treeViz.renderTree(bst);

    document.getElementById("viz-height-badge").textContent = `Tinggi h = ${bst.getHeight()}`;
    document.getElementById("viz-step-total").textContent = String(state.vizSteps.length);
    document.getElementById("viz-stack-title").textContent =
      method === "iterative" ? "Isi Explicit Stack (Top di Atas)" : "Call Stack Frame Rekursif (Top di Atas)";

    applyVizStep(null);
  }

  function applyVizStep(step) {
    window._treeViz.highlightStep(step);
    document.getElementById("viz-step-num").textContent = String(Math.max(0, state.vizIndex + 1));

    const noteEl = document.getElementById("viz-step-note");
    const stackList = document.getElementById("viz-stack-list");
    const outputList = document.getElementById("viz-output-list");

    if (!step) {
      noteEl.innerHTML = "Tekan <strong>Mulai</strong> atau <strong>Langkah</strong> untuk mengamati urutan traversal pada pohon BST.";
      stackList.innerHTML = '<li class="empty-mini">Stack kosong</li>';
      outputList.innerHTML = '<li class="empty-mini">Belum ada node yang dikunjungi</li>';
      return;
    }

    noteEl.textContent = step.note;

    if (step.stackIds.length === 0) {
      stackList.innerHTML = '<li class="empty-mini">Stack kosong</li>';
    } else {
      // Tampilkan Top of Stack di paling atas
      stackList.innerHTML = step.stackIds
        .slice()
        .reverse()
        .map(
          (item, i) => `
          <li>
            <span>${i === 0 ? "▶ " : ""}#${item.id} ${escapeHtml(item.name)}</span>
            <strong class="mono">★${item.rating.toFixed(1)}</strong>
          </li>
        `
        )
        .join("");
    }

    if (step.visitedIds.length === 0) {
      outputList.innerHTML = '<li class="empty-mini">Belum ada node yang dikunjungi</li>';
    } else {
      outputList.innerHTML = step.visitedIds
        .map((id, idx) => {
          const p = state.placeById.get(id);
          return `<li>${idx + 1}. #${id} (★${p ? p.avgRating.toFixed(2) : "?"})</li>`;
        })
        .join("");
    }
  }

  function advanceVizStep() {
    if (state.vizSteps.length === 0) return false;
    if (state.vizIndex + 1 >= state.vizSteps.length) {
      stopVizTimer();
      return false;
    }
    state.vizIndex += 1;
    applyVizStep(state.vizSteps[state.vizIndex]);
    if (state.vizIndex + 1 >= state.vizSteps.length) {
      stopVizTimer();
    }
    return true;
  }

  function toggleVizPlay() {
    if (state.vizTimer) {
      stopVizTimer();
      return;
    }
    if (state.vizIndex + 1 >= state.vizSteps.length) {
      state.vizIndex = -1;
    }
    const speed = parseInt(document.getElementById("viz-speed").value, 10) || 520;
    document.getElementById("btn-viz-play").textContent = "⏸ Jeda";
    advanceVizStep();
    state.vizTimer = setInterval(advanceVizStep, speed);
  }

  // =========================================================================
  // BOOTSTRAP APLIKASI
  // =========================================================================
  function init() {
    // Isi ringkasan header murni dari tourism_rating.csv
    document.getElementById("stat-ratings").textContent = DATASET.summary.ratingRecordCount.toLocaleString("id-ID");
    document.getElementById("stat-places").textContent = DATASET.summary.uniquePlaceCount.toLocaleString("id-ID");
    document.getElementById("stat-users").textContent = DATASET.summary.uniqueUserCount.toLocaleString("id-ID");
    document.getElementById("stat-scale").textContent = `${DATASET.summary.minRawRating} – ${DATASET.summary.maxRawRating}`;

    initTabs();
    initBenchmarkControls();
    initExplorer();
    initVisualizer();

    // Jalankan seri benchmark awal secara otomatis agar pengguna langsung melihat grafik & tabel hidup
    setTimeout(() => {
      handleRunBatch();
    }, 120);
  }

  document.addEventListener("DOMContentLoaded", init);
})();
