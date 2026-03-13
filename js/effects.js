/**
 * Crayons — JavaScript port of Marilyn (marilyn.py / marilyn_v2.py / marilyn_v3.py).
 * All operations run in the browser; no server required.
 */

const Effects = (function () {
  function createCanvas(w, h) {
    const c = document.createElement("canvas");
    c.width = w;
    c.height = h;
    return c;
  }

  function getImageData(canvas) {
    return canvas.getContext("2d").getImageData(0, 0, canvas.width, canvas.height);
  }

  function putImageData(canvas, imageData) {
    canvas.getContext("2d").putImageData(imageData, 0, 0);
  }

  /**
   * create_mirrored_image(num_flips): alternate horizontal (double width) and vertical (double height).
   */
  function createMirroredImage(canvas, numFlips) {
    let result = createCanvas(canvas.width, canvas.height);
    result.getContext("2d").drawImage(canvas, 0, 0);
    for (let i = 0; i < numFlips; i++) {
      const w = result.width;
      const h = result.height;
      const next = createCanvas(i % 2 === 0 ? w * 2 : w, i % 2 === 0 ? h : h * 2);
      const ctx = next.getContext("2d");
      if (i % 2 === 0) {
        ctx.drawImage(result, 0, 0);
        ctx.save();
        ctx.translate(w * 2, 0);
        ctx.scale(-1, 1);
        ctx.drawImage(result, 0, 0, w, h, 0, 0, w, h);
        ctx.restore();
      } else {
        ctx.drawImage(result, 0, 0);
        ctx.save();
        ctx.translate(0, h * 2);
        ctx.scale(1, -1);
        ctx.drawImage(result, 0, 0, w, h, 0, 0, w, h);
        ctx.restore();
      }
      result = next;
    }
    return result;
  }

  function flipVertical(canvas) {
    const out = createCanvas(canvas.width, canvas.height);
    const ctx = out.getContext("2d");
    ctx.translate(0, canvas.height);
    ctx.scale(1, -1);
    ctx.drawImage(canvas, 0, 0);
    return out;
  }

  function rotateLeft(canvas) {
    const out = createCanvas(canvas.height, canvas.width);
    const ctx = out.getContext("2d");
    ctx.translate(0, canvas.width);
    ctx.rotate(-Math.PI / 2);
    ctx.drawImage(canvas, 0, 0);
    return out;
  }

  function rotateRight(canvas) {
    const out = createCanvas(canvas.height, canvas.width);
    const ctx = out.getContext("2d");
    ctx.translate(canvas.height, 0);
    ctx.rotate(Math.PI / 2);
    ctx.drawImage(canvas, 0, 0);
    return out;
  }

  /**
   * slice_and_shuffle_columns: slice into columns, reorder [0, n-1, 1, n-2, ...].
   */
  function sliceAndShuffleColumns(canvas, numColumns) {
    const w = canvas.width;
    const h = canvas.height;
    if (numColumns < 1 || numColumns > w) return canvas;
    const colWidth = Math.floor(w / numColumns);
    const ctx = canvas.getContext("2d");
    const columns = [];
    for (let i = 0; i < numColumns; i++) {
      const sx = i * colWidth;
      const sw = i === numColumns - 1 ? w - sx : colWidth;
      const col = createCanvas(sw, h);
      col.getContext("2d").drawImage(canvas, sx, 0, sw, h, 0, 0, sw, h);
      columns.push(col);
    }
    const order = [];
    let left = 0;
    let right = numColumns - 1;
    while (left <= right) {
      order.push(columns[left]);
      if (left !== right) order.push(columns[right]);
      left++;
      right--;
    }
    const out = createCanvas(w, h);
    const outCtx = out.getContext("2d");
    let x = 0;
    for (const col of order) {
      outCtx.drawImage(col, x, 0);
      x += col.width;
    }
    return out;
  }

  /**
   * K-means color extraction (port of sklearn KMeans + sort by luminance).
   */
  function extractColorPalette(imageData, numColors) {
    const data = imageData.data;
    const w = imageData.width;
    const h = imageData.height;
    const step = Math.max(1, Math.floor((w * h) / 4000));
    const points = [];
    for (let y = 0; y < h; y += step) {
      for (let x = 0; x < w; x += step) {
        const i = (y * w + x) * 4;
        points.push([data[i], data[i + 1], data[i + 2]]);
      }
    }
    if (points.length === 0) return [[128, 128, 128]];
    if (numColors >= points.length) {
      const sorted = points.slice().sort((a, b) => (a[0] + a[1] + a[2]) - (b[0] + b[1] + b[2]));
      return sorted.slice(0, numColors);
    }
    const centroids = [];
    const stepIdx = Math.floor(points.length / numColors);
    for (let i = 0; i < numColors; i++) {
      centroids.push(points[Math.min(i * stepIdx, points.length - 1)].slice());
    }
    const maxIter = 20;
    for (let iter = 0; iter < maxIter; iter++) {
      const sums = centroids.map(() => [0, 0, 0]);
      const counts = centroids.map(() => 0);
      for (const p of points) {
        let best = 0;
        let bestD = 1e9;
        for (let k = 0; k < centroids.length; k++) {
          const c = centroids[k];
          const d = (p[0] - c[0]) ** 2 + (p[1] - c[1]) ** 2 + (p[2] - c[2]) ** 2;
          if (d < bestD) {
            bestD = d;
            best = k;
          }
        }
        sums[best][0] += p[0];
        sums[best][1] += p[1];
        sums[best][2] += p[2];
        counts[best]++;
      }
      let changed = false;
      for (let k = 0; k < centroids.length; k++) {
        if (counts[k] > 0) {
          const n = counts[k];
          const newC = [
            Math.round(sums[k][0] / n),
            Math.round(sums[k][1] / n),
            Math.round(sums[k][2] / n),
          ];
          if (newC[0] !== centroids[k][0] || newC[1] !== centroids[k][1] || newC[2] !== centroids[k][2]) {
            changed = true;
          }
          centroids[k] = newC;
        }
      }
      if (!changed) break;
    }
    centroids.sort((a, b) => (a[0] + a[1] + a[2]) - (b[0] + b[1] + b[2]));
    return centroids;
  }

  /**
   * create_palette_image: horizontal bar with remainder on left; vertical with remainder on top.
   */
  function createPaletteImage(palette, width, height, orientation) {
    const out = createCanvas(width, height);
    const ctx = out.getContext("2d");
    const n = palette.length;
    if (n === 0) return out;
    if (orientation === "horizontal") {
      const blockWidth = Math.floor(width / n);
      const remainder = width - blockWidth * n;
      if (remainder > 0) {
        ctx.fillStyle = `rgb(${palette[0][0]},${palette[0][1]},${palette[0][2]})`;
        ctx.fillRect(0, 0, remainder, height);
      }
      for (let i = 0; i < n; i++) {
        const [r, g, b] = palette[i];
        ctx.fillStyle = `rgb(${r},${g},${b})`;
        ctx.fillRect(remainder + i * blockWidth, 0, blockWidth, height);
      }
    } else {
      const blockHeight = Math.floor(height / n);
      const remainder = height - blockHeight * n;
      if (remainder > 0) {
        ctx.fillStyle = `rgb(${palette[0][0]},${palette[0][1]},${palette[0][2]})`;
        ctx.fillRect(0, 0, width, remainder);
      }
      for (let i = 0; i < n; i++) {
        const [r, g, b] = palette[i];
        ctx.fillStyle = `rgb(${r},${g},${b})`;
        ctx.fillRect(0, remainder + i * blockHeight, width, blockHeight);
      }
    }
    return out;
  }

  /**
   * Get ImageData, downscaling first if canvas is very large (avoids getImageData failure on big canvases).
   */
  function getImageDataForPalette(canvas) {
    const w = canvas.width;
    const h = canvas.height;
    const maxPixels = 1600000; // ~1.6M to stay safe across browsers
    if (w * h <= maxPixels) {
      return getImageData(canvas);
    }
    const scale = Math.sqrt(maxPixels / (w * h));
    const sw = Math.max(1, Math.round(w * scale));
    const sh = Math.max(1, Math.round(h * scale));
    const small = createCanvas(sw, sh);
    small.getContext("2d").drawImage(canvas, 0, 0, w, h, 0, 0, sw, sh);
    return getImageData(small);
  }

  /**
   * add_palette_to_image: palette bar at top, bottom, left, or right.
   */
  function addPaletteToImage(canvas, numColors, paletteSize, position) {
    const imageData = getImageDataForPalette(canvas);
    const palette = extractColorPalette(imageData, numColors);
    const w = canvas.width;
    const h = canvas.height;
    let out, paletteCanvas;
    if (position === "top" || position === "bottom") {
      paletteCanvas = createPaletteImage(palette, w, paletteSize, "horizontal");
      out = createCanvas(w, h + paletteSize);
      const ctx = out.getContext("2d");
      if (position === "top") {
        ctx.drawImage(paletteCanvas, 0, 0);
        ctx.drawImage(canvas, 0, paletteSize);
      } else {
        ctx.drawImage(canvas, 0, 0);
        ctx.drawImage(paletteCanvas, 0, h);
      }
    } else {
      paletteCanvas = createPaletteImage(palette, paletteSize, h, "vertical");
      out = createCanvas(w + paletteSize, h);
      const ctx = out.getContext("2d");
      if (position === "left") {
        ctx.drawImage(paletteCanvas, 0, 0);
        ctx.drawImage(canvas, paletteSize, 0);
      } else {
        ctx.drawImage(canvas, 0, 0);
        ctx.drawImage(paletteCanvas, w, 0);
      }
    }
    return out;
  }

  /**
   * add_border: expand with fill color, optional caption in bottom border (single font).
   */
  function addBorder(canvas, borderColor, borderWidth, text, textSize, textColor) {
    const w = canvas.width + borderWidth * 2;
    const h = canvas.height + borderWidth * 2;
    const out = createCanvas(w, h);
    const ctx = out.getContext("2d");
    const fill = borderColor === "black" ? "#000000" : borderColor === "white" ? "#ffffff" : borderColor;
    if (fill.startsWith("rgb") || fill.startsWith("#")) {
      ctx.fillStyle = fill;
    } else {
      ctx.fillStyle = "#ffffff";
    }
    ctx.fillRect(0, 0, w, h);
    ctx.drawImage(canvas, borderWidth, borderWidth);
    if (text && text.trim()) {
      const fontSize = Math.max(12, Math.min(48, Math.floor(borderWidth * 0.9)));
      ctx.font = `${fontSize}px "DM Sans", system-ui, sans-serif`;
      ctx.textAlign = "center";
      ctx.textBaseline = "middle";
      const tc = textColor === "black" ? "#000000" : textColor === "white" ? "#ffffff" : textColor;
      ctx.fillStyle = tc.startsWith("rgb") || tc.startsWith("#") ? tc : "#000000";
      ctx.fillText(text.trim(), w / 2, h - borderWidth / 2);
    }
    return out;
  }

  /**
   * pixelate_region: each block replaced by dominant color in that block (like Python Counter).
   */
  function pixelateRegion(canvas, blockSize) {
    const w = canvas.width;
    const h = canvas.height;
    const imageData = getImageData(canvas);
    const data = imageData.data;
    for (let y = 0; y < h; y += blockSize) {
      for (let x = 0; x < w; x += blockSize) {
        const count = {};
        const xEnd = Math.min(x + blockSize, w);
        const yEnd = Math.min(y + blockSize, h);
        for (let py = y; py < yEnd; py++) {
          for (let px = x; px < xEnd; px++) {
            const i = (py * w + px) * 4;
            const key = `${data[i]},${data[i + 1]},${data[i + 2]}`;
            count[key] = (count[key] || 0) + 1;
          }
        }
        let bestKey = null;
        let bestCount = 0;
        for (const k of Object.keys(count)) {
          if (count[k] > bestCount) {
            bestCount = count[k];
            bestKey = k;
          }
        }
        if (!bestKey) continue;
        const [r, g, b] = bestKey.split(",").map(Number);
        for (let py = y; py < yEnd; py++) {
          for (let px = x; px < xEnd; px++) {
            const i = (py * w + px) * 4;
            data[i] = r;
            data[i + 1] = g;
            data[i + 2] = b;
          }
        }
      }
    }
    const out = createCanvas(w, h);
    putImageData(out, imageData);
    return out;
  }

  /**
   * combine_images: resize all to max height, place horizontally (same as Python).
   */
  function combineImages(canvases) {
    if (!canvases.length) return null;
    if (canvases.length === 1) return canvases[0];
    const maxH = Math.max(...canvases.map((c) => c.height));
    const resized = canvases.map((c) => {
      if (c.height === maxH) return c;
      const scale = maxH / c.height;
      const w = Math.round(c.width * scale);
      const out = createCanvas(w, maxH);
      out.getContext("2d").drawImage(c, 0, 0, c.width, c.height, 0, 0, w, maxH);
      return out;
    });
    const totalW = resized.reduce((acc, c) => acc + c.width, 0);
    const out = createCanvas(totalW, maxH);
    const ctx = out.getContext("2d");
    let x = 0;
    for (const c of resized) {
      ctx.drawImage(c, x, 0);
      x += c.width;
    }
    return out;
  }

  /**
   * Run the full Marilyn pipeline. Options:
   * - outputStages: "all4" | "lastOnly" | "firstAndLast" — which stages to combine
   * - addPalette: boolean; palette bar (numColors, paletteSize) when true
   * - addBorder: boolean; border (borderWidth, caption) when true
   */
  function runFullPipeline(originalCanvas, options) {
    const opts = options || {};
    const shuffleCols1 = opts.shuffleCols1 != null ? opts.shuffleCols1 : 20;
    const shuffleCols2 = opts.shuffleCols2 != null ? opts.shuffleCols2 : 60;
    const outputStages = opts.outputStages || "all4";
    const usePalette = opts.addPalette !== false;
    const useBorder = opts.addBorder !== false;
    const numColors = opts.numColors != null ? opts.numColors : 10;
    const paletteSize = opts.paletteSize != null ? opts.paletteSize : 80;
    const borderWidth = opts.borderWidth != null ? opts.borderWidth : 20;
    const borderColor = opts.borderColor != null ? opts.borderColor : "white";
    const caption = opts.caption != null ? opts.caption : "";
    const textColor = opts.textColor != null ? opts.textColor : "black";

    const phase1 = createMirroredImage(originalCanvas, 2);
    const phase2 = sliceAndShuffleColumns(phase1, shuffleCols1);
    const phase3 = rotateLeft(phase2);
    const phase4 = sliceAndShuffleColumns(phase3, shuffleCols2);
    const phase5 = rotateRight(phase4);

    let result;
    if (outputStages === "lastOnly") {
      result = phase5;
    } else if (outputStages === "firstAndLast") {
      result = combineImages([originalCanvas, phase5]);
    } else {
      result = combineImages([originalCanvas, phase1, phase2, phase5]);
    }

    if (usePalette) {
      result = addPaletteToImage(result, numColors, paletteSize, "bottom");
    }
    if (useBorder) {
      result = addBorder(result, borderColor, borderWidth, caption, 30, textColor);
    }
    return result;
  }

  return {
    createMirroredImage,
    flipVertical,
    rotateLeft,
    rotateRight,
    sliceAndShuffleColumns,
    addPaletteToImage,
    addBorder,
    pixelateRegion,
    combineImages,
    runFullPipeline,
  };
})();
