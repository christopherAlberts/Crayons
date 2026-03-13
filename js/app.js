/**
 * Crayons — App: upload, apply Marilyn-style effects in the browser (no server).
 */

(function () {
  const uploadSection = document.getElementById("uploadSection");
  const editorSection = document.getElementById("editorSection");
  const uploadZone = document.getElementById("uploadZone");
  const fileInput = document.getElementById("fileInput");
  const canvas = document.getElementById("canvas");
  const canvasPlaceholder = document.getElementById("canvasPlaceholder");
  const resetBtn = document.getElementById("resetBtn");
  const downloadBtn = document.getElementById("downloadBtn");
  const newImageBtn = document.getElementById("newImageBtn");

  const columnsSlider = document.getElementById("columnsSlider");
  const columnsValue = document.getElementById("columnsValue");
  const paletteColorsSlider = document.getElementById("paletteColorsSlider");
  const paletteColorsValue = document.getElementById("paletteColorsValue");
  const borderSlider = document.getElementById("borderSlider");
  const borderValue = document.getElementById("borderValue");
  const borderText = document.getElementById("borderText");
  const pixelateSlider = document.getElementById("pixelateSlider");
  const pixelateValue = document.getElementById("pixelateValue");

  let originalImage = null;
  let currentCanvas = null;

  function showEditor() {
    uploadSection.classList.add("hidden");
    editorSection.classList.remove("hidden");
  }

  function showUpload() {
    editorSection.classList.add("hidden");
    uploadSection.classList.remove("hidden");
    originalImage = null;
    currentCanvas = null;
    canvas.width = 0;
    canvas.height = 0;
    canvas.parentElement.classList.remove("has-image");
  }

  function loadImage(file) {
    if (!file || !file.type.startsWith("image/")) return;
    const img = new Image();
    img.onload = function () {
      originalImage = img;
      const c = document.createElement("canvas");
      c.width = img.naturalWidth;
      c.height = img.naturalHeight;
      const ctx = c.getContext("2d");
      ctx.drawImage(img, 0, 0);
      currentCanvas = c;
      copyCanvasToDisplay(c);
      canvas.parentElement.classList.add("has-image");
      showEditor();
    };
    img.onerror = () => alert("Could not load image.");
    img.src = URL.createObjectURL(file);
  }

  function copyCanvasToDisplay(source) {
    canvas.width = source.width;
    canvas.height = source.height;
    const ctx = canvas.getContext("2d");
    ctx.drawImage(source, 0, 0);
  }

  function getWorkingCanvas() {
    const c = document.createElement("canvas");
    c.width = canvas.width;
    c.height = canvas.height;
    c.getContext("2d").drawImage(canvas, 0, 0);
    return c;
  }

  function applyEffect(fn) {
    if (!currentCanvas) return;
    const src = getWorkingCanvas();
    const result = fn(src);
    if (result) {
      currentCanvas = result;
      copyCanvasToDisplay(result);
    }
  }

  function resetToOriginal() {
    if (!originalImage) return;
    const c = document.createElement("canvas");
    c.width = originalImage.naturalWidth;
    c.height = originalImage.naturalHeight;
    c.getContext("2d").drawImage(originalImage, 0, 0);
    currentCanvas = c;
    copyCanvasToDisplay(c);
  }

  uploadZone.addEventListener("click", () => fileInput.click());
  uploadZone.addEventListener("dragover", (e) => {
    e.preventDefault();
    uploadZone.classList.add("dragover");
  });
  uploadZone.addEventListener("dragleave", () => uploadZone.classList.remove("dragover"));
  uploadZone.addEventListener("drop", (e) => {
    e.preventDefault();
    uploadZone.classList.remove("dragover");
    const file = e.dataTransfer?.files?.[0];
    if (file) loadImage(file);
  });
  fileInput.addEventListener("change", () => {
    const file = fileInput.files?.[0];
    if (file) loadImage(file);
    fileInput.value = "";
  });

  resetBtn.addEventListener("click", resetToOriginal);

  const btnRunPipeline = document.getElementById("btnRunPipeline");
  if (btnRunPipeline) {
    btnRunPipeline.addEventListener("click", () => {
      if (!currentCanvas) return;
      const el = (id) => document.getElementById(id);
      const original = getWorkingCanvas();
      try {
        const result = Effects.runFullPipeline(original, {
          shuffleCols1: Math.max(2, parseInt((el("pipelineShuffle1") && el("pipelineShuffle1").value) || "20", 10)),
          shuffleCols2: Math.max(2, parseInt((el("pipelineShuffle2") && el("pipelineShuffle2").value) || "60", 10)),
          outputStages: (el("pipelineOutputStages") && el("pipelineOutputStages").value) || "all4",
          addPalette: el("pipelineAddPalette") ? el("pipelineAddPalette").checked : true,
          numColors: Math.max(3, parseInt((el("pipelinePaletteColors") && el("pipelinePaletteColors").value) || "10", 10)),
          paletteSize: Math.max(20, parseInt((el("pipelinePaletteSize") && el("pipelinePaletteSize").value) || "80", 10)),
          addBorder: el("pipelineAddBorder") ? el("pipelineAddBorder").checked : true,
          borderWidth: Math.max(0, parseInt((el("pipelineBorderSize") && el("pipelineBorderSize").value) || "20", 10)),
          borderColor: "white",
          caption: borderText ? borderText.value.trim() : "",
          textColor: "black",
        });
        if (result) {
          currentCanvas = result;
          copyCanvasToDisplay(result);
        }
      } catch (err) {
        console.error("Pipeline error:", err);
        alert("Pipeline failed: " + (err.message || String(err)));
      }
    });
  }

  document.getElementById("btnMirror").addEventListener("click", () =>
    applyEffect((c) => Effects.createMirroredImage(c, 1))
  );
  document.getElementById("btnFlipV").addEventListener("click", () =>
    applyEffect(Effects.flipVertical)
  );
  document.getElementById("btnRotateL").addEventListener("click", () =>
    applyEffect(Effects.rotateLeft)
  );
  document.getElementById("btnRotateR").addEventListener("click", () =>
    applyEffect(Effects.rotateRight)
  );

  columnsSlider.addEventListener("input", () => {
    columnsValue.textContent = columnsSlider.value;
  });
  document.getElementById("btnShuffle").addEventListener("click", () => {
    const n = parseInt(columnsSlider.value, 10);
    applyEffect((c) => Effects.sliceAndShuffleColumns(c, n));
  });

  paletteColorsSlider.addEventListener("input", () => {
    paletteColorsValue.textContent = paletteColorsSlider.value;
  });
  document.getElementById("btnPaletteTop").addEventListener("click", () => {
    const n = parseInt(paletteColorsSlider.value, 10);
    applyEffect((c) => Effects.addPaletteToImage(c, n, 80, "top"));
  });
  document.getElementById("btnPaletteBottom").addEventListener("click", () => {
    const n = parseInt(paletteColorsSlider.value, 10);
    applyEffect((c) => Effects.addPaletteToImage(c, n, 80, "bottom"));
  });
  document.getElementById("btnPaletteLeft").addEventListener("click", () => {
    const n = parseInt(paletteColorsSlider.value, 10);
    applyEffect((c) => Effects.addPaletteToImage(c, n, 80, "left"));
  });
  document.getElementById("btnPaletteRight").addEventListener("click", () => {
    const n = parseInt(paletteColorsSlider.value, 10);
    applyEffect((c) => Effects.addPaletteToImage(c, n, 80, "right"));
  });

  borderSlider.addEventListener("input", () => {
    borderValue.textContent = borderSlider.value;
  });
  document.getElementById("btnBorder").addEventListener("click", () => {
    const width = parseInt(borderSlider.value, 10);
    if (width <= 0) return;
    applyEffect((c) =>
      Effects.addBorder(c, "white", width, borderText.value.trim(), 30, "black")
    );
  });

  pixelateSlider.addEventListener("input", () => {
    pixelateValue.textContent = pixelateSlider.value;
  });
  document.getElementById("btnPixelate").addEventListener("click", () => {
    const size = parseInt(pixelateSlider.value, 10);
    applyEffect((c) => Effects.pixelateRegion(c, size));
  });

  downloadBtn.addEventListener("click", () => {
    if (!currentCanvas) return;
    const link = document.createElement("a");
    link.download = "crayons-edited.png";
    link.href = canvas.toDataURL("image/png");
    link.click();
  });

  newImageBtn.addEventListener("click", showUpload);
})();
