/**
 * bst.js — Implementasi Binary Search Tree (BST) Berbasis Rating Destinasi Wisata
 *
 * Struktur Kunci: Komposit (rating, recordId) agar setiap destinasi/entri
 * menjadi node unik dalam BST dan urutan Inorder selalu terurut deterministik.
 *
 * Algoritma yang diimplementasikan (Iteratif & Rekursif):
 * - Inorder Traversal   (Left -> Root -> Right)  : O(n)
 * - Preorder Traversal  (Root -> Left -> Right)  : O(n)
 * - Postorder Traversal (Left -> Right -> Root)  : O(n)
 * - Range Rating Search (BST Pruning vs Linear)  : O(h + k) vs O(n)
 */

(function (global) {
  "use strict";

  class BSTNode {
    constructor(record) {
      this.rating = record.rating;
      this.recordId = record.recordId;
      this.data = record;
      this.left = null;
      this.right = null;
    }
  }

  function compareRecords(a, b) {
    if (a.rating !== b.rating) return a.rating - b.rating;
    return a.recordId - b.recordId;
  }

  function compareKeyToNode(rating, recordId, node) {
    if (rating !== node.rating) return rating - node.rating;
    return recordId - node.recordId;
  }

  class RatingBST {
    constructor() {
      this.root = null;
      this.size = 0;
    }

    /** Penyisipan iteratif standar untuk menjaga stabilitas call stack saat membangun pohon miring. */
    insert(record) {
      const node = new BSTNode(record);
      this.size += 1;
      if (!this.root) {
        this.root = node;
        return;
      }
      let curr = this.root;
      while (true) {
        if (compareKeyToNode(record.rating, record.recordId, curr) < 0) {
          if (!curr.left) {
            curr.left = node;
            return;
          }
          curr = curr.left;
        } else {
          if (!curr.right) {
            curr.right = node;
            return;
          }
          curr = curr.right;
        }
      }
    }

    /** Best Case: Balanced BST (median-first insertion) -> tinggi minimum floor(log2 n) + 1. */
    buildBalanced(records) {
      const sorted = records.slice().sort(compareRecords);
      this.size = sorted.length;
      if (sorted.length === 0) {
        this.root = null;
        return;
      }
      const mid = (sorted.length - 1) >> 1;
      this.root = new BSTNode(sorted[mid]);
      const stack = [];
      if (mid + 1 <= sorted.length - 1) {
        stack.push([this.root, false, mid + 1, sorted.length - 1]);
      }
      if (0 <= mid - 1) {
        stack.push([this.root, true, 0, mid - 1]);
      }
      while (stack.length > 0) {
        const [parent, isLeft, lo, hi] = stack.pop();
        const m = (lo + hi) >> 1;
        const child = new BSTNode(sorted[m]);
        if (isLeft) parent.left = child;
        else parent.right = child;
        if (m + 1 <= hi) stack.push([child, false, m + 1, hi]);
        if (lo <= m - 1) stack.push([child, true, lo, m - 1]);
      }
    }

    /** Average Case: penyisipan mengikuti urutan asli dataset Indonesia Tourism. */
    buildDatasetOrder(records) {
      this.root = null;
      this.size = 0;
      for (let i = 0; i < records.length; i++) {
        this.insert(records[i]);
      }
    }

    /**
     * Worst Case: Skewed / Degenerate BST (tinggi h = n).
     * Data sudah terurut menurun (descending: rating tertinggi 5.0 -> 3.4),
     * skenario realistis ketika data destinasi dimuat dari peringkat tertinggi dahulu,
     * menghasilkan pohon miring ke kiri (left-skewed) dengan kedalaman stack O(n).
     */
    buildSkewed(records) {
      const sortedDesc = records.slice().sort((a, b) => compareRecords(b, a));
      this.size = sortedDesc.length;
      if (sortedDesc.length === 0) {
        this.root = null;
        return;
      }
      this.root = new BSTNode(sortedDesc[0]);
      let curr = this.root;
      for (let i = 1; i < sortedDesc.length; i++) {
        const node = new BSTNode(sortedDesc[i]);
        curr.left = node;
        curr = node;
      }
    }

    /** Menghitung tinggi pohon secara iteratif (jumlah level, 0 jika kosong). */
    getHeight() {
      if (!this.root) return 0;
      let maxH = 0;
      const stack = [[this.root, 1]];
      while (stack.length > 0) {
        const [node, depth] = stack.pop();
        if (depth > maxH) maxH = depth;
        if (node.left) stack.push([node.left, depth + 1]);
        if (node.right) stack.push([node.right, depth + 1]);
      }
      return maxH;
    }

    // =========================================================================
    // 1. TRAVERSAL ITERATIF — O(n) Waktu, O(h) Ruang Heap (Explicit Stack)
    // =========================================================================

    inorderIterative(trackStack = false) {
      const result = [];
      const stack = [];
      let curr = this.root;
      let maxStack = 0;
      while (curr !== null || stack.length > 0) {
        while (curr !== null) {
          stack.push(curr);
          if (trackStack && stack.length > maxStack) maxStack = stack.length;
          curr = curr.left;
        }
        curr = stack.pop();
        result.push(curr.data);
        curr = curr.right;
      }
      return { result, maxStack };
    }

    preorderIterative(trackStack = false) {
      const result = [];
      if (!this.root) return { result, maxStack: 0 };
      const stack = [this.root];
      let maxStack = 1;
      while (stack.length > 0) {
        if (trackStack && stack.length > maxStack) maxStack = stack.length;
        const curr = stack.pop();
        result.push(curr.data);
        if (curr.right !== null) stack.push(curr.right);
        if (curr.left !== null) stack.push(curr.left);
      }
      return { result, maxStack };
    }

    postorderIterative(trackStack = false) {
      const result = [];
      const stack = [];
      let curr = this.root;
      let lastVisited = null;
      let maxStack = 0;
      while (curr !== null || stack.length > 0) {
        if (curr !== null) {
          stack.push(curr);
          if (trackStack && stack.length > maxStack) maxStack = stack.length;
          curr = curr.left;
        } else {
          const peek = stack[stack.length - 1];
          if (peek.right !== null && lastVisited !== peek.right) {
            curr = peek.right;
          } else {
            result.push(peek.data);
            lastVisited = stack.pop();
          }
        }
      }
      return { result, maxStack };
    }

    // =========================================================================
    // 2. TRAVERSAL REKURSIF — O(n) Waktu, O(h) Ruang Call Stack
    // =========================================================================

    inorderRecursive(trackStack = false) {
      const result = [];
      let maxStack = 0;
      if (trackStack) {
        function dfsTracked(node, depth) {
          if (node === null) return;
          if (depth > maxStack) maxStack = depth;
          dfsTracked(node.left, depth + 1);
          result.push(node.data);
          dfsTracked(node.right, depth + 1);
        }
        dfsTracked(this.root, 1);
      } else {
        function dfs(node) {
          if (node === null) return;
          dfs(node.left);
          result.push(node.data);
          dfs(node.right);
        }
        dfs(this.root);
      }
      return { result, maxStack };
    }

    preorderRecursive(trackStack = false) {
      const result = [];
      let maxStack = 0;
      if (trackStack) {
        function dfsTracked(node, depth) {
          if (node === null) return;
          if (depth > maxStack) maxStack = depth;
          result.push(node.data);
          dfsTracked(node.left, depth + 1);
          dfsTracked(node.right, depth + 1);
        }
        dfsTracked(this.root, 1);
      } else {
        function dfs(node) {
          if (node === null) return;
          result.push(node.data);
          dfs(node.left);
          dfs(node.right);
        }
        dfs(this.root);
      }
      return { result, maxStack };
    }

    postorderRecursive(trackStack = false) {
      const result = [];
      let maxStack = 0;
      if (trackStack) {
        function dfsTracked(node, depth) {
          if (node === null) return;
          if (depth > maxStack) maxStack = depth;
          dfsTracked(node.left, depth + 1);
          dfsTracked(node.right, depth + 1);
          result.push(node.data);
        }
        dfsTracked(this.root, 1);
      } else {
        function dfs(node) {
          if (node === null) return;
          dfs(node.left);
          dfs(node.right);
          result.push(node.data);
        }
        dfs(this.root);
      }
      return { result, maxStack };
    }

    /** Dispatcher seragam untuk menjalankan traversal berdasarkan jenis & pendekatan. */
    traverse(type, method, trackStack = false) {
      if (method === "iterative") {
        if (type === "inorder") return this.inorderIterative(trackStack);
        if (type === "preorder") return this.preorderIterative(trackStack);
        if (type === "postorder") return this.postorderIterative(trackStack);
      } else if (method === "recursive") {
        if (type === "inorder") return this.inorderRecursive(trackStack);
        if (type === "preorder") return this.preorderRecursive(trackStack);
        if (type === "postorder") return this.postorderRecursive(trackStack);
      }
      throw new Error(`Invalid traversal (${type}) or method (${method})`);
    }

    // =========================================================================
    // 3. PENCARIAN DESTINASI BERDASARKAN RENTANG RATING (BST PRUNING)
    // =========================================================================

    searchRatingRangeIterative(minRating, maxRating) {
      const matches = [];
      let nodesVisited = 0;
      if (!this.root) return { matches, nodesVisited };

      const stack = [this.root];
      while (stack.length > 0) {
        const node = stack.pop();
        nodesVisited += 1;
        if (node.rating >= minRating && node.rating <= maxRating) {
          matches.push(node.data);
        }
        // Pruning: hanya telusuri subtree kanan jika rating node <= maxRating
        if (node.right && node.rating <= maxRating) {
          stack.push(node.right);
        }
        // Pruning: hanya telusuri subtree kiri jika rating node >= minRating
        if (node.left && node.rating >= minRating) {
          stack.push(node.left);
        }
      }
      matches.sort((a, b) => b.rating - a.rating || a.recordId - b.recordId);
      return { matches, nodesVisited };
    }

    searchRatingRangeRecursive(minRating, maxRating) {
      const matches = [];
      let nodesVisited = 0;

      function search(node) {
        if (!node) return;
        nodesVisited += 1;
        if (node.rating >= minRating) search(node.left);
        if (node.rating >= minRating && node.rating <= maxRating) {
          matches.push(node.data);
        }
        if (node.rating <= maxRating) search(node.right);
      }

      search(this.root);
      matches.reverse(); // Urutkan dari rating tertinggi ke terendah
      return { matches, nodesVisited };
    }

    // =========================================================================
    // 4. GENERATOR LANGKAH (TRACE) UNTUK ANIMASI VISUALISASI POHON
    // =========================================================================

    generateTrace(type, method) {
      const steps = [];
      const visitedIds = [];

      if (method === "iterative") {
        if (type === "inorder") {
          const stack = [];
          let curr = this.root;
          while (curr !== null || stack.length > 0) {
            while (curr !== null) {
              stack.push(curr);
              steps.push({
                action: "push",
                activeId: curr.recordId,
                visitedIds: visitedIds.slice(),
                stackIds: stack.map((n) => ({ id: n.recordId, name: n.data.name, rating: n.rating })),
                note: `Push ke stack: ${curr.data.name} (★ ${curr.rating.toFixed(1)}), lalu bergerak ke anak kiri.`,
              });
              curr = curr.left;
            }
            curr = stack.pop();
            visitedIds.push(curr.recordId);
            steps.push({
              action: "visit",
              activeId: curr.recordId,
              visitedIds: visitedIds.slice(),
              stackIds: stack.map((n) => ({ id: n.recordId, name: n.data.name, rating: n.rating })),
              note: `Pop & Kunjungi (Inorder): ${curr.data.name} (★ ${curr.rating.toFixed(1)}), lanjut ke anak kanan.`,
            });
            curr = curr.right;
          }
        } else if (type === "preorder") {
          if (this.root) {
            const stack = [this.root];
            steps.push({
              action: "push",
              activeId: this.root.recordId,
              visitedIds: [],
              stackIds: [{ id: this.root.recordId, name: this.root.data.name, rating: this.root.rating }],
              note: `Inisialisasi stack dengan root: ${this.root.data.name} (★ ${this.root.rating.toFixed(1)}).`,
            });
            while (stack.length > 0) {
              const curr = stack.pop();
              visitedIds.push(curr.recordId);
              if (curr.right) stack.push(curr.right);
              if (curr.left) stack.push(curr.left);
              steps.push({
                action: "visit",
                activeId: curr.recordId,
                visitedIds: visitedIds.slice(),
                stackIds: stack.map((n) => ({ id: n.recordId, name: n.data.name, rating: n.rating })),
                note: `Pop & Kunjungi (Preorder): ${curr.data.name} (★ ${curr.rating.toFixed(1)}), push anak kanan lalu kiri.`,
              });
            }
          }
        } else if (type === "postorder") {
          const stack = [];
          let curr = this.root;
          let lastVisited = null;
          while (curr !== null || stack.length > 0) {
            if (curr !== null) {
              stack.push(curr);
              steps.push({
                action: "push",
                activeId: curr.recordId,
                visitedIds: visitedIds.slice(),
                stackIds: stack.map((n) => ({ id: n.recordId, name: n.data.name, rating: n.rating })),
                note: `Push ke stack: ${curr.data.name} (★ ${curr.rating.toFixed(1)}), telusuri anak kiri.`,
              });
              curr = curr.left;
            } else {
              const peek = stack[stack.length - 1];
              if (peek.right !== null && lastVisited !== peek.right) {
                steps.push({
                  action: "peek",
                  activeId: peek.recordId,
                  visitedIds: visitedIds.slice(),
                  stackIds: stack.map((n) => ({ id: n.recordId, name: n.data.name, rating: n.rating })),
                  note: `Peek ${peek.data.name}: cabang kanan belum dikunjungi, beralih ke anak kanan.`,
                });
                curr = peek.right;
              } else {
                visitedIds.push(peek.recordId);
                lastVisited = stack.pop();
                steps.push({
                  action: "visit",
                  activeId: peek.recordId,
                  visitedIds: visitedIds.slice(),
                  stackIds: stack.map((n) => ({ id: n.recordId, name: n.data.name, rating: n.rating })),
                  note: `Pop & Kunjungi (Postorder): ${peek.data.name} (★ ${peek.rating.toFixed(1)}) setelah kedua anaknya selesai.`,
                });
              }
            }
          }
        }
      } else {
        // Rekursif — tampilkan Call Stack Frame aktual
        const callStack = [];
        function recTrace(node) {
          if (!node) return;
          callStack.push({ id: node.recordId, name: node.data.name, rating: node.rating });
          steps.push({
            action: "call",
            activeId: node.recordId,
            visitedIds: visitedIds.slice(),
            stackIds: callStack.slice(),
            note: `Call Frame masuk: dfs(${node.data.name} | ★ ${node.rating.toFixed(1)}).`,
          });

          if (type === "preorder") {
            visitedIds.push(node.recordId);
            steps.push({
              action: "visit",
              activeId: node.recordId,
              visitedIds: visitedIds.slice(),
              stackIds: callStack.slice(),
              note: `Kunjungi (Preorder): ${node.data.name} (★ ${node.rating.toFixed(1)}).`,
            });
          }

          recTrace(node.left);

          if (type === "inorder") {
            visitedIds.push(node.recordId);
            steps.push({
              action: "visit",
              activeId: node.recordId,
              visitedIds: visitedIds.slice(),
              stackIds: callStack.slice(),
              note: `Kunjungi (Inorder): ${node.data.name} (★ ${node.rating.toFixed(1)}).`,
            });
          }

          recTrace(node.right);

          if (type === "postorder") {
            visitedIds.push(node.recordId);
            steps.push({
              action: "visit",
              activeId: node.recordId,
              visitedIds: visitedIds.slice(),
              stackIds: callStack.slice(),
              note: `Kunjungi (Postorder): ${node.data.name} (★ ${node.rating.toFixed(1)}).`,
            });
          }

          callStack.pop();
        }
        recTrace(this.root);
      }

      return steps;
    }
  }

  /**
   * Menyediakan n rekaman data wisata berbasis 100% Indonesia Tourism Destination Dataset:
   * - Untuk n <= 437: 437 destinasi unik asli dari tourism_with_id.csv
   * - Untuk 437 < n <= 10.000: diperluas menggunakan entri asli tourism_rating.csv
   * - Untuk n > 10.000: pengulangan deterministik dari dataset rating
   */
  function getTourismRecords(n, dataset) {
    const baseDestinations = dataset.destinations;
    const placeMap = new Map();
    for (let i = 0; i < baseDestinations.length; i++) {
      placeMap.set(baseDestinations[i].id, baseDestinations[i]);
    }

    const records = [];
    const baseTake = Math.min(n, baseDestinations.length);
    for (let i = 0; i < baseTake; i++) {
      const d = baseDestinations[i];
      records.push({
        recordId: d.id,
        placeId: d.id,
        name: d.name,
        city: d.city,
        category: d.category,
        price: d.price,
        rating: d.rating,
        timeMinutes: d.timeMinutes,
        description: d.description,
        reviewCount: d.reviewCount,
        avgUserRating: d.avgUserRating,
        avgVisitorAge: d.avgVisitorAge,
        topVisitorOrigin: d.topVisitorOrigin,
        packageIds: d.packageIds,
      });
    }

    if (n > baseDestinations.length) {
      const ratings = dataset.ratingRecords;
      let nextId = baseDestinations.length + 1;
      let idx = 0;
      while (records.length < n) {
        const [userId, placeId, userRating] = ratings[idx % ratings.length];
        const place = placeMap.get(placeId) || baseDestinations[idx % baseDestinations.length];
        const blended = Math.round((place.rating * 0.7 + userRating * 0.3) * 100) / 100;
        records.push({
          recordId: nextId,
          placeId: place.id,
          name: place.name,
          city: place.city,
          category: place.category,
          price: place.price,
          rating: blended,
          userId,
          userRating,
        });
        nextId += 1;
        idx += 1;
      }
    }

    return records;
  }

  function buildBSTForScenario(records, scenario) {
    const bst = new RatingBST();
    if (scenario === "balanced") {
      bst.buildBalanced(records);
    } else if (scenario === "dataset") {
      bst.buildDatasetOrder(records);
    } else if (scenario === "skewed") {
      bst.buildSkewed(records);
    } else {
      bst.buildBalanced(records);
    }
    return bst;
  }

  global.TourismBST = {
    BSTNode,
    RatingBST,
    compareRecords,
    getTourismRecords,
    buildBSTForScenario,
  };
})(window);
