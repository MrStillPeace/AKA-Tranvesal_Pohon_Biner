/**
 * charts.js — Renderer Grafik Interaktif Presisi Tinggi (HTML5 Canvas HiDPI)
 *
 * Fitur:
 * - Kurva Iteratif (garis solid teal + lingkaran) vs Rekursif (garis putus terracotta + wajik)
 * - Penanda titik Stack Overflow jika Rekursif gagal pada Skewed BST
 * - Toggle Skala Linear vs Skala Logaritmik
 * - Toggle Metrik Running Time (ms) vs Kedalaman Stack (Space O(h))
 * - Kurva referensi linear O(n) opsional
 * - Tooltip interaktif saat hover
 * - Export grafik ke berkas PNG berkualitas tinggi untuk Laporan Tugas Besar
 */

(function (global) {
  "use strict";

  const COLORS = {
    bg: "#ffffff",
    grid: "#e6e2d8",
    axis: "#33414a",
    text: "#18262e",
    muted: "#586872",
    iter: "#0d5c63",
    iterFill: "rgba(13, 92, 99, 0.10)",
    rec: "#d96b27",
    recFill: "rgba(217, 107, 39, 0.10)",
    ref: "#7c8b96",
    danger: "#c0392b",
  };

  class BenchmarkChart {
    constructor(canvas, tooltipEl) {
      this.canvas = canvas;
      this.ctx = canvas.getContext("2d");
      this.tooltipEl = tooltipEl;
      this.rows = [];
      this.options = {
        metric: "time", // "time" | "stack"
        scale: "linear", // "linear" | "log"
        showRefLine: true,
        title: "Perbandingan Running Time: Iteratif vs Rekursif",
        subtitle: "",
      };
      this.hitPoints = [];
      this.hoveredIdx = -1;

      this._bindEvents();
    }

    _bindEvents() {
      this.canvas.addEventListener("mousemove", (e) => this._handlePointer(e));
      this.canvas.addEventListener("mouseleave", () => {
        if (this.hoveredIdx !== -1) {
          this.hoveredIdx = -1;
          this._hideTooltip();
          this.render();
        }
      });
      window.addEventListener("resize", () => this.render());
    }

    setData(rows, options = {}) {
      this.rows = rows.slice().sort((a, b) => a.n - b.n);
      this.options = { ...this.options, ...options };
      this.render();
    }

    _formatValue(val, metric) {
      if (val === null || val === undefined) return "—";
      if (metric === "stack") return `${Math.round(val).toLocaleString("id-ID")} frame`;
      if (val < 0.001) return `${(val * 1000).toFixed(2)} µs`;
      if (val < 1) return `${val.toFixed(4)} ms`;
      return `${val.toFixed(3)} ms`;
    }

    _transformY(val, minPos, maxVal, isLog) {
      if (!isLog) return val / maxVal;
      const clamped = Math.max(val, minPos);
      const logMin = Math.log10(minPos);
      const logMax = Math.log10(maxVal);
      if (logMax === logMin) return 0.5;
      return (Math.log10(clamped) - logMin) / (logMax - logMin);
    }

    render() {
      const canvas = this.canvas;
      const rect = canvas.getBoundingClientRect();
      const cssW = Math.max(320, Math.floor(rect.width || 760));
      const cssH = Math.max(280, Math.floor(rect.height || 380));
      const dpr = Math.min(window.devicePixelRatio || 1, 2);

      canvas.width = cssW * dpr;
      canvas.height = cssH * dpr;

      const ctx = this.ctx;
      ctx.setTransform(dpr, 0, 0, dpr, 0, 0);

      // Latar belakang
      ctx.fillStyle = COLORS.bg;
      ctx.fillRect(0, 0, cssW, cssH);

      const { metric, scale, showRefLine, title, subtitle } = this.options;
      const isLog = scale === "log";

      const padL = 78;
      const padR = 28;
      const padT = 62;
      const padB = 58;
      const plotW = cssW - padL - padR;
      const plotH = cssH - padT - padB;

      // Judul
      ctx.fillStyle = COLORS.text;
      ctx.font = "700 15px 'Plus Jakarta Sans', 'Segoe UI', system-ui, sans-serif";
      ctx.textAlign = "left";
      ctx.fillText(title, padL, 24);

      ctx.fillStyle = COLORS.muted;
      ctx.font = "400 12px 'Plus Jakarta Sans', 'Segoe UI', system-ui, sans-serif";
      ctx.fillText(subtitle || "Klik 'Jalankan Seri Lengkap' atau masukkan ukuran input n untuk memulai.", padL, 42);

      if (this.rows.length === 0) {
        ctx.strokeStyle = COLORS.grid;
        ctx.strokeRect(padL, padT, plotW, plotH);
        ctx.fillStyle = COLORS.muted;
        ctx.font = "500 13px 'Plus Jakarta Sans', 'Segoe UI', system-ui, sans-serif";
        ctx.textAlign = "center";
        ctx.fillText("Belum ada data benchmark. Jalankan pengujian di panel kontrol.", padL + plotW / 2, padT + plotH / 2);
        this.hitPoints = [];
        return;
      }

      const getIter = (r) => (metric === "stack" ? r.iterStack : r.iterMs);
      const getRec = (r) => (metric === "stack" ? r.recStack : r.recMs);

      const maxX = Math.max(...this.rows.map((r) => r.n), 10);
      const allVals = [];
      for (const r of this.rows) {
        const iv = getIter(r);
        const rv = getRec(r);
        if (iv !== null && iv !== undefined && iv >= 0) allVals.push(iv);
        if (rv !== null && rv !== undefined && rv >= 0) allVals.push(rv);
      }

      const positiveVals = allVals.filter((v) => v > 0);
      const minPos = positiveVals.length > 0 ? Math.min(...positiveVals) * 0.6 : 0.0001;
      const rawMaxY = allVals.length > 0 ? Math.max(...allVals) : 1;
      const maxY = isLog ? Math.pow(10, Math.ceil(Math.log10(Math.max(rawMaxY, minPos * 10)))) : Math.max(rawMaxY * 1.18, 0.001);

      const sx = (n) => {
        if (this.rows.length === 1) return padL + plotW * 0.5;
        if (isLog) {
          const lx = Math.log10(Math.max(1, n));
          const lMax = Math.log10(Math.max(10, maxX));
          return padL + (lx / lMax) * plotW;
        }
        return padL + (n / maxX) * plotW;
      };

      const sy = (val) => {
        const norm = this._transformY(val, minPos, maxY, isLog);
        return padT + plotH - Math.max(0, Math.min(1, norm)) * plotH;
      };

      // Grid horizontal & label Y
      const yTicks = 5;
      ctx.strokeStyle = COLORS.grid;
      ctx.lineWidth = 1;
      ctx.fillStyle = COLORS.muted;
      ctx.font = "400 11px 'JetBrains Mono', ui-monospace, monospace";
      ctx.textAlign = "right";

      for (let i = 0; i <= yTicks; i++) {
        const frac = i / yTicks;
        const yp = padT + plotH - frac * plotH;
        ctx.beginPath();
        ctx.moveTo(padL, yp);
        ctx.lineTo(padL + plotW, yp);
        ctx.stroke();

        let labelVal;
        if (isLog) {
          const logMin = Math.log10(minPos);
          const logMax = Math.log10(maxY);
          labelVal = Math.pow(10, logMin + frac * (logMax - logMin));
        } else {
          labelVal = maxY * frac;
        }
        const labelStr =
          metric === "stack"
            ? Math.round(labelVal).toLocaleString("id-ID")
            : labelVal >= 1
            ? labelVal.toFixed(2)
            : labelVal >= 0.01
            ? labelVal.toFixed(3)
            : labelVal.toFixed(4);
        ctx.fillText(labelStr, padL - 9, yp + 4);
      }

      // Grid vertikal & label X
      ctx.textAlign = "center";
      const xTickVals = isLog
        ? [1, 10, 100, 1000, 10000].filter((v) => v <= maxX * 1.2)
        : Array.from({ length: 6 }, (_, i) => Math.round((maxX / 5) * i));

      for (const xv of xTickVals) {
        const xp = sx(xv);
        ctx.strokeStyle = COLORS.grid;
        ctx.beginPath();
        ctx.moveTo(xp, padT);
        ctx.lineTo(xp, padT + plotH);
        ctx.stroke();
        ctx.fillStyle = COLORS.muted;
        ctx.fillText(xv.toLocaleString("id-ID"), xp, padT + plotH + 18);
      }

      // Garis sumbu
      ctx.strokeStyle = COLORS.axis;
      ctx.lineWidth = 1.5;
      ctx.beginPath();
      ctx.moveTo(padL, padT);
      ctx.lineTo(padL, padT + plotH);
      ctx.lineTo(padL + plotW, padT + plotH);
      ctx.stroke();

      // Label sumbu
      ctx.fillStyle = COLORS.text;
      ctx.font = "600 12px 'Plus Jakarta Sans', 'Segoe UI', system-ui, sans-serif";
      ctx.textAlign = "center";
      ctx.fillText(
        isLog ? "Ukuran Masukan n (Skala Logaritmik)" : "Ukuran Masukan n (Jumlah Node Destinasi BST)",
        padL + plotW / 2,
        cssH - 12
      );

      ctx.save();
      ctx.translate(18, padT + plotH / 2);
      ctx.rotate(-Math.PI / 2);
      ctx.fillText(
        metric === "stack" ? "Kedalaman Stack Maksimum (frame)" : "Running Time Rata-rata (ms)",
        0,
        0
      );
      ctx.restore();

      // Garis referensi linear O(n) untuk metrik waktu (mode linear)
      if (showRefLine && metric === "time" && !isLog && this.rows.length >= 2) {
        const validIter = this.rows.filter((r) => r.iterMs !== null && r.n > 0);
        if (validIter.length >= 2) {
          const last = validIter[validIter.length - 1];
          const slope = last.iterMs / last.n;
          ctx.save();
          ctx.strokeStyle = COLORS.ref;
          ctx.lineWidth = 1.3;
          ctx.setLineDash([4, 5]);
          ctx.beginPath();
          ctx.moveTo(sx(0), sy(0));
          ctx.lineTo(sx(maxX), sy(slope * maxX));
          ctx.stroke();
          ctx.restore();
        }
      }

      // Helper menggambar seri
      const drawSeries = (getter, color, dashed, shape) => {
        const pts = [];
        for (let i = 0; i < this.rows.length; i++) {
          const val = getter(this.rows[i]);
          if (val !== null && val !== undefined) {
            pts.push({ idx: i, x: sx(this.rows[i].n), y: sy(val), val });
          }
        }
        if (pts.length >= 2) {
          ctx.save();
          ctx.strokeStyle = color;
          ctx.lineWidth = 2.6;
          if (dashed) ctx.setLineDash([7, 4]);
          ctx.beginPath();
          pts.forEach((p, idx) => {
            if (idx === 0) ctx.moveTo(p.x, p.y);
            else ctx.lineTo(p.x, p.y);
          });
          ctx.stroke();
          ctx.restore();
        }
        for (const p of pts) {
          const isHov = p.idx === this.hoveredIdx;
          const r = isHov ? 6.2 : 4.3;
          ctx.save();
          ctx.fillStyle = color;
          ctx.strokeStyle = "#ffffff";
          ctx.lineWidth = 1.6;
          if (shape === "circle") {
            ctx.beginPath();
            ctx.arc(p.x, p.y, r, 0, Math.PI * 2);
            ctx.fill();
            ctx.stroke();
          } else {
            ctx.beginPath();
            ctx.moveTo(p.x, p.y - r - 1);
            ctx.lineTo(p.x + r + 1, p.y);
            ctx.lineTo(p.x, p.y + r + 1);
            ctx.lineTo(p.x - r - 1, p.y);
            ctx.closePath();
            ctx.fill();
            ctx.stroke();
          }
          ctx.restore();
        }
      };

      drawSeries(getIter, COLORS.iter, false, "circle");
      drawSeries(getRec, COLORS.rec, true, "diamond");

      // Tandai titik Stack Overflow pada Rekursif
      for (const r of this.rows) {
        if (r.recStatus === "overflow" && metric === "time") {
          const xp = sx(r.n);
          const yp = padT + 18;
          ctx.save();
          ctx.strokeStyle = COLORS.danger;
          ctx.setLineDash([3, 3]);
          ctx.beginPath();
          ctx.moveTo(xp, yp + 10);
          ctx.lineTo(xp, padT + plotH);
          ctx.stroke();
          ctx.setLineDash([]);
          ctx.fillStyle = COLORS.danger;
          ctx.font = "700 10.5px 'Plus Jakarta Sans', sans-serif";
          ctx.textAlign = "center";
          ctx.fillText("✕ Stack Overflow", xp - 16, yp + 4);
          ctx.restore();
        }
      }

      // Garis panduan hover
      if (this.hoveredIdx >= 0 && this.hoveredIdx < this.rows.length) {
        const hx = sx(this.rows[this.hoveredIdx].n);
        ctx.save();
        ctx.strokeStyle = "rgba(24, 38, 46, 0.25)";
        ctx.lineWidth = 1;
        ctx.setLineDash([3, 3]);
        ctx.beginPath();
        ctx.moveTo(hx, padT);
        ctx.lineTo(hx, padT + plotH);
        ctx.stroke();
        ctx.restore();
      }

      // Legenda di pojok kanan atas plot
      const legendItems = [
        { label: "Iteratif — O(n)", color: COLORS.iter, dashed: false, shape: "circle" },
        { label: "Rekursif — O(n)", color: COLORS.rec, dashed: true, shape: "diamond" },
      ];
      if (showRefLine && metric === "time" && !isLog) {
        legendItems.push({ label: "Garis Referensi Linear c·n", color: COLORS.ref, dashed: true, shape: "none" });
      }
      const legW = 205;
      const legH = 14 + legendItems.length * 21;
      const legX = padL + 12;
      const legY = padT + 10;

      ctx.save();
      ctx.fillStyle = "rgba(255, 255, 255, 0.93)";
      ctx.strokeStyle = "#dfd9cd";
      ctx.lineWidth = 1;
      ctx.beginPath();
      ctx.roundRect(legX, legY, legW, legH, 8);
      ctx.fill();
      ctx.stroke();

      legendItems.forEach((item, idx) => {
        const y = legY + 18 + idx * 21;
        ctx.strokeStyle = item.color;
        ctx.lineWidth = item.shape === "none" ? 1.5 : 2.5;
        ctx.setLineDash(item.dashed ? [6, 3] : []);
        ctx.beginPath();
        ctx.moveTo(legX + 12, y);
        ctx.lineTo(legX + 38, y);
        ctx.stroke();
        ctx.setLineDash([]);

        if (item.shape === "circle") {
          ctx.fillStyle = item.color;
          ctx.beginPath();
          ctx.arc(legX + 25, y, 3.6, 0, Math.PI * 2);
          ctx.fill();
        } else if (item.shape === "diamond") {
          ctx.fillStyle = item.color;
          ctx.beginPath();
          ctx.moveTo(legX + 25, y - 4.5);
          ctx.lineTo(legX + 29.5, y);
          ctx.lineTo(legX + 25, y + 4.5);
          ctx.lineTo(legX + 20.5, y);
          ctx.closePath();
          ctx.fill();
        }

        ctx.fillStyle = COLORS.text;
        ctx.font = "600 11.5px 'Plus Jakarta Sans', 'Segoe UI', sans-serif";
        ctx.textAlign = "left";
        ctx.fillText(item.label, legX + 46, y + 4);
      });
      ctx.restore();

      // Simpan titik untuk deteksi hover
      this.hitPoints = this.rows.map((row, idx) => ({
        idx,
        x: sx(row.n),
        row,
      }));
    }

    _handlePointer(event) {
      if (this.hitPoints.length === 0) return;
      const rect = this.canvas.getBoundingClientRect();
      const mx = event.clientX - rect.left;
      const my = event.clientY - rect.top;

      let closest = null;
      let minDist = Infinity;
      for (const pt of this.hitPoints) {
        const d = Math.abs(pt.x - mx);
        if (d < minDist) {
          minDist = d;
          closest = pt;
        }
      }

      if (closest && minDist <= 38) {
        if (this.hoveredIdx !== closest.idx) {
          this.hoveredIdx = closest.idx;
          this.render();
        }
        this._showTooltip(closest.row, mx, my, rect.width);
      } else if (this.hoveredIdx !== -1) {
        this.hoveredIdx = -1;
        this._hideTooltip();
        this.render();
      }
    }

    _showTooltip(row, mx, my, containerW) {
      if (!this.tooltipEl) return;
      const metric = this.options.metric;
      const iterStr =
        row.iterStatus === "ok"
          ? this._formatValue(metric === "stack" ? row.iterStack : row.iterMs, metric)
          : "Tidak dijalankan";
      const recStr =
        row.recStatus === "overflow"
          ? "Stack Overflow!"
          : row.recStatus === "ok"
          ? this._formatValue(metric === "stack" ? row.recStack : row.recMs, metric)
          : "Tidak dijalankan";

      this.tooltipEl.innerHTML = `
        <div class="tt-head">n = ${row.n.toLocaleString("id-ID")} node (h = ${row.treeHeight.toLocaleString("id-ID")})</div>
        <div class="tt-row"><span class="tt-dot tt-iter"></span>Iteratif: <strong>${iterStr}</strong></div>
        <div class="tt-row"><span class="tt-dot tt-rec"></span>Rekursif: <strong>${recStr}</strong></div>
        <div class="tt-foot">${row.faster}</div>
      `;
      this.tooltipEl.hidden = false;

      const left = mx + 16 + 220 > containerW ? Math.max(8, mx - 230) : mx + 16;
      const top = Math.max(8, my - 24);
      this.tooltipEl.style.left = `${left}px`;
      this.tooltipEl.style.top = `${top}px`;
    }

    _hideTooltip() {
      if (this.tooltipEl) this.tooltipEl.hidden = true;
    }

    exportPNG(filename = "grafik_running_time_bst.png") {
      const link = document.createElement("a");
      link.download = filename;
      link.href = this.canvas.toDataURL("image/png");
      link.click();
    }
  }

  global.BenchmarkChart = BenchmarkChart;
})(window);
