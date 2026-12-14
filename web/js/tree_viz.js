/**
 * tree_viz.js — Visualisasi SVG Interaktif Binary Search Tree & Animasi Traversal
 *
 * Menampilkan tata letak pohon biner aktual dari destinasi wisata Indonesia
 * berdasarkan rating, lengkap dengan animasi langkah-demi-langkah (Preorder,
 * Inorder, Postorder) dan tampilan isi Stack / Call Stack real-time.
 */

(function (global) {
  "use strict";

  const SVG_NS = "http://www.w3.org/2000/svg";

  function createSvgEl(tag, attrs = {}) {
    const el = document.createElementNS(SVG_NS, tag);
    for (const [k, v] of Object.entries(attrs)) {
      el.setAttribute(k, String(v));
    }
    return el;
  }

  /**
   * Menghitung koordinat (x, y) setiap node BST menggunakan posisi inorder-index
   * untuk mencegah tumpang tindih baik pada Balanced maupun Skewed BST.
   */
  function layoutTree(root) {
    const nodes = [];
    const edges = [];
    if (!root) return { nodes, edges, width: 760, height: 320 };

    let xCounter = 0;
    let maxDepth = 0;

    function assign(node, depth, parentCoords) {
      if (!node) return null;
      if (depth > maxDepth) maxDepth = depth;
      const info = {
        id: node.recordId,
        rating: node.rating,
        name: node.data.name,
        city: node.data.city,
        category: node.data.category,
        depth,
        ix: 0,
      };
      const leftInfo = assign(node.left, depth + 1, info);
      info.ix = xCounter++;
      nodes.push(info);
      const rightInfo = assign(node.right, depth + 1, info);

      if (leftInfo) edges.push({ from: info, to: leftInfo, dir: "L" });
      if (rightInfo) edges.push({ from: info, to: rightInfo, dir: "R" });
      return info;
    }

    assign(root, 0, null);

    const hGap = Math.max(54, Math.min(82, 860 / Math.max(1, xCounter)));
    const vGap = 76;
    const padX = 56;
    const padY = 48;

    const width = Math.max(760, xCounter * hGap + padX * 2);
    const height = Math.max(300, (maxDepth + 1) * vGap + padY * 2);

    // Pusatkan horizontal jika pohon lebih sempit dari kanvas minimum
    const contentW = Math.max(1, (xCounter - 1) * hGap);
    const offsetX = (width - contentW) / 2;

    for (const n of nodes) {
      n.x = offsetX + n.ix * hGap;
      n.y = padY + n.depth * vGap;
    }

    return { nodes, edges, width, height };
  }

  function truncateName(name, maxLen = 13) {
    if (name.length <= maxLen) return name;
    return name.slice(0, maxLen - 1).trim() + "…";
  }

  class TreeVisualizer {
    constructor(svgEl) {
      this.svgEl = svgEl;
      this.layout = null;
      this.nodeElements = new Map();
    }

    renderTree(bst) {
      const svg = this.svgEl;
      while (svg.firstChild) svg.removeChild(svg.firstChild);
      this.nodeElements.clear();

      const layout = layoutTree(bst.root);
      this.layout = layout;
      svg.setAttribute("viewBox", `0 0 ${layout.width} ${layout.height}`);
      svg.style.minWidth = `${Math.min(layout.width, 1400)}px`;
      svg.style.height = `${Math.min(Math.max(320, layout.height), 560)}px`;

      // Layer sisi (edges)
      const edgeGroup = createSvgEl("g", { class: "tree-edges" });
      for (const e of layout.edges) {
        const line = createSvgEl("line", {
          x1: e.from.x.toFixed(1),
          y1: e.from.y.toFixed(1),
          x2: e.to.x.toFixed(1),
          y2: e.to.y.toFixed(1),
          class: "tree-edge",
        });
        edgeGroup.appendChild(line);

        // Label L / R kecil di tengah garis
        const mx = (e.from.x + e.to.x) / 2 + (e.dir === "L" ? -8 : 8);
        const my = (e.from.y + e.to.y) / 2 - 4;
        const lbl = createSvgEl("text", {
          x: mx.toFixed(1),
          y: my.toFixed(1),
          class: "tree-edge-label",
          "text-anchor": "middle",
        });
        lbl.textContent = e.dir;
        edgeGroup.appendChild(lbl);
      }
      svg.appendChild(edgeGroup);

      // Layer node
      const nodeGroup = createSvgEl("g", { class: "tree-nodes" });
      for (const n of layout.nodes) {
        const g = createSvgEl("g", {
          class: "tree-node",
          transform: `translate(${n.x.toFixed(1)}, ${n.y.toFixed(1)})`,
          "data-id": n.id,
        });

        const title = createSvgEl("title");
        title.textContent = `#${n.id} ${n.name} (${n.city}) — Rating ★ ${n.rating.toFixed(1)}`;
        g.appendChild(title);

        const circle = createSvgEl("circle", { r: 22, class: "tree-node-circle" });
        g.appendChild(circle);

        const ratingText = createSvgEl("text", {
          y: -1,
          "text-anchor": "middle",
          class: "tree-node-rating",
        });
        ratingText.textContent = `★${n.rating.toFixed(1)}`;
        g.appendChild(ratingText);

        const idText = createSvgEl("text", {
          y: 12,
          "text-anchor": "middle",
          class: "tree-node-id",
        });
        idText.textContent = `#${n.id}`;
        g.appendChild(idText);

        const nameText = createSvgEl("text", {
          y: 35,
          "text-anchor": "middle",
          class: "tree-node-name",
        });
        nameText.textContent = truncateName(n.name);
        g.appendChild(nameText);

        nodeGroup.appendChild(g);
        this.nodeElements.set(n.id, g);
      }
      svg.appendChild(nodeGroup);
    }

    highlightStep(step) {
      const visitedSet = new Set(step ? step.visitedIds : []);
      const stackSet = new Set(step ? step.stackIds.map((s) => s.id) : []);
      const activeId = step ? step.activeId : null;

      for (const [id, g] of this.nodeElements.entries()) {
        g.classList.remove("is-active", "is-visited", "is-stacked");
        if (id === activeId) {
          g.classList.add("is-active");
        } else if (visitedSet.has(id)) {
          g.classList.add("is-visited");
        } else if (stackSet.has(id)) {
          g.classList.add("is-stacked");
        }
      }
    }
  }

  global.TreeVisualizer = TreeVisualizer;
})(window);
