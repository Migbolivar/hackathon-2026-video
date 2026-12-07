/**
 * Frontend v2 — Reto 1 Video (YOLOv8 Analysis)
 * Professional video analysis dashboard with interactive overlays
 */

(function () {
  "use strict";

  // ========================================
  // STATE & CONFIG
  // ========================================
  const MAX_TIMELINE_EVENTS = 100;

  const STATE = {
    data: null,
    detections: [],
    currentFrame: 0,
    totalFrames: 0,
    videoDuration: 0,
    isPlaying: false,
    selectedEvent: null,
    chartInstance: null,
    overlayCtx: null,
    overlayScale: { x: 1, y: 1 },
    showOverlay: false,
    timelineEvents: [],
  };

  // Focus trap handler del modal (reutilizado para evitar listeners duplicados)
  let modalTrapHandler = null;

  const CLASS_COLORS = {
    carros: "#f97316",
    motos: "#d946ef",
    autobuses: "#eab308",
    personas: "#22c55e",
    infracciones: "#ef4444",
    bicicletas: "#06b6d4",
  };

  const CLASS_LABELS = {
    carros: "Carros",
    motos: "Motos",
    autobuses: "Autobuses",
    personas: "Personas",
    infracciones: "Infracciones",
    bicicletas: "Bicicletas",
  };

  // ========================================
  // DOM ELEMENTS
  // ========================================
  const els = {
    // Hero
    totalCount: document.getElementById("total-count"),
    videoMeta: document.getElementById("video-meta"),
    heroStats: document.getElementById("hero-stats"),

    // Video
    video: document.getElementById("video-player"),
    overlayCanvas: document.getElementById("overlay-canvas"),
    currentFrame: document.getElementById("current-frame"),
    currentTime: document.getElementById("current-time"),
    frameCount: document.getElementById("frame-count"),
    fpsDisplay: document.getElementById("fps-display"),
    btnFullscreen: document.getElementById("btn-fullscreen"),
    btnOverlay: document.getElementById("btn-overlay"),

    // Metrics
    metricsGrid: document.getElementById("metrics-grid"),

    // Chart
    chartCanvas: document.getElementById("chart-bars"),
    chartDataBody: document.getElementById("chart-data-body"),
    chartSkeleton: document.querySelector(".chart-skeleton"),

    // Timeline
    timelineSlider: document.getElementById("timeline-slider"),
    timelineTime: document.getElementById("timeline-time"),
    timelineContainer: document.getElementById("timeline-container"),

    // JSON
    jsonCode: document.getElementById("json-code"),
    btnCopyJson: document.getElementById("btn-copy-json"),
    btnDownload: document.getElementById("btn-download"),

    // Modal
    modal: document.getElementById("detection-modal"),
    modalBody: document.getElementById("modal-body"),
    modalClose: document.querySelector(".modal-close"),
  };

  // ========================================
  // UTILITIES
  // ========================================
  const fmt = (n) => n.toString().replace(/\B(?=(\d{3})+(?!\d))/g, ".");
  const fmtTime = (s) => {
    const h = Math.floor(s / 3600);
    const m = Math.floor((s % 3600) / 60);
    const sec = Math.floor(s % 60);
    return h > 0 ? `${h}:${m.toString().padStart(2, "0")}:${sec.toString().padStart(2, "0")}`
      : `${m}:${sec.toString().padStart(2, "0")}`;
  };

  const esc = (v) => String(v ?? "")
    .replace(/&/g, "&amp;")
    .replace(/</g, "&lt;")
    .replace(/>/g, "&gt;")
    .replace(/"/g, "&quot;")
    .replace(/'/g, "&#39;");

  const toast = (msg, type = "info") => {
    const container = document.querySelector(".toast-container") || (() => {
      const c = document.createElement("div");
      c.className = "toast-container";
      document.body.appendChild(c);
      return c;
    })();
    const t = document.createElement("div");
    t.className = `toast ${type}`;
    t.textContent = msg;
    container.appendChild(t);
    setTimeout(() => { t.style.opacity = "0"; setTimeout(() => t.remove(), 300); }, 3000);
  };

  // ========================================
  // DATA LOADING
  // ========================================
  async function loadData() {
    try {
      const res = await fetch("/salida.json", { cache: "no-cache" });
      if (!res.ok) throw new Error(`HTTP ${res.status}`);
      const data = await res.json();

      if (!data.cuentas || !data.detecciones_por_frame) {
        throw new Error("Formato de salida.json inválido");
      }

      STATE.data = data;
      STATE.detections = data.detecciones_por_frame;
      STATE.totalFrames = data.metadatos_procesamiento?.frames_totales || 0;
      STATE.videoDuration = STATE.totalFrames / (data.metadatos_procesamiento?.fps_video || 30);

      renderAll();
      initVideo();
      initTimeline();
      initChart();

    } catch (err) {
      console.error("Error cargando datos:", err);
      showError(err.message);
    }
  }

  function showError(msg) {
    els.jsonCode.textContent = `// Error: ${msg}`;
    els.totalCount.textContent = "Error";
    els.videoMeta.textContent = "Error cargando datos";
    toast(msg, "error");
  }

  // ========================================
  // RENDER FUNCTIONS
  // ========================================

  function renderAll() {
    renderHero();
    renderMetrics();
    renderJson();
    setupButtons();
  }

  function renderHero() {
    const { cuentas, metadatos_procesamiento } = STATE.data;
    const total = Object.values(cuentas).reduce((a, b) => a + b, 0);

    els.totalCount.textContent = fmt(total);

    const meta = metadatos_procesamiento;
    if (meta) {
      els.videoMeta.innerHTML = `
        ${meta.resolucion} · ${meta.fps_video} FPS · ${meta.frames_procesados}/${meta.frames_totales} frames ·
        ${meta.tiempo_procesamiento_segundos}s (${meta.fps_procesamiento} FPS proc.)
      `;
    }

    // Hero stats chips
    const chips = [
      { key: "carros", label: "Carros", color: "#f97316" },
      { key: "motos", label: "Motos", color: "#d946ef" },
      { key: "autobuses", label: "Autobuses", color: "#eab308" },
      { key: "personas", label: "Personas", color: "#22c55e" },
      { key: "infracciones", label: "Infracciones", color: "#ef4444" },
    ];

    els.heroStats.innerHTML = chips.map(c => `
      <div class="stat-chip" style="--accent-color: ${c.color}" data-type="${c.key}">
        <span class="stat-value">${fmt(STATE.data.cuentas[c.key] || 0)}</span>
        <span class="stat-label">${c.label}</span>
      </div>
    `).join("");
  }

  function renderMetrics() {
    const { cuentas } = STATE.data;
    const items = [
      { key: "carros", label: "Carros" },
      { key: "motos", label: "Motos" },
      { key: "autobuses", label: "Autobuses" },
      { key: "personas", label: "Personas" },
      { key: "infracciones", label: "Infracciones" },
    ];

    els.metricsGrid.innerHTML = items.map(item => {
      const count = cuentas[item.key] || 0;
      return `
        <div class="metric-card" data-type="${item.key}">
          <span class="metric-value">${fmt(count)}</span>
          <span class="metric-label">${item.label}</span>
        </div>
      `;
    }).join("");
  }

  function renderJson() {
    els.jsonCode.textContent = JSON.stringify(STATE.data, null, 2);
  }

  function setupButtons() {
    // Copy JSON
    els.btnCopyJson.addEventListener("click", async () => {
      try {
        await navigator.clipboard.writeText(els.jsonCode.textContent);
        const orig = els.btnCopyJson.innerHTML;
        els.btnCopyJson.innerHTML = `<svg width="16" height="16" viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="2"><polyline points="20 6 9 17 4 12"/></svg> ¡Copiado!`;
        els.btnCopyJson.style.color = "var(--accent-success)";
        setTimeout(() => {
          els.btnCopyJson.innerHTML = orig;
          els.btnCopyJson.style.color = "";
        }, 1500);
        toast("JSON copiado al portapapeles", "success");
      } catch (e) {
        toast("Error copiando", "error");
      }
    });

    // Download JSON
    els.btnDownload.addEventListener("click", () => {
      const blob = new Blob([els.jsonCode.textContent], { type: "application/json" });
      const url = URL.createObjectURL(blob);
      const a = document.createElement("a");
      a.href = url;
      a.download = "salida.json";
      document.body.appendChild(a);
      a.click();
      document.body.removeChild(a);
      URL.revokeObjectURL(url);
      toast("JSON descargado", "success");
    });

    // Fullscreen
    els.btnFullscreen.addEventListener("click", () => {
      const wrapper = document.querySelector(".video-wrapper");
      if (wrapper.requestFullscreen) wrapper.requestFullscreen();
    });

    // Toggle de cajas interactivas (el video ya trae las cajas dibujadas)
    els.btnOverlay?.addEventListener("click", () => {
      STATE.showOverlay = !STATE.showOverlay;
      els.btnOverlay.setAttribute("aria-pressed", String(STATE.showOverlay));
      els.btnOverlay.classList.toggle("active", STATE.showOverlay);
      updateOverlay();
      toast(STATE.showOverlay ? "Cajas interactivas activadas" : "Cajas interactivas desactivadas");
    });

    // Modal close
    els.modalClose?.addEventListener("click", () => closeModal());
    els.modal?.addEventListener("click", (e) => {
      if (e.target === els.modal) closeModal();
    });
  }

  function closeModal() {
    els.modal?.close();
    STATE.selectedEvent = null;
    renderTimeline(); // clear selection
  }

  // ========================================
  // VIDEO & OVERLAY
  // ========================================

  function initVideo() {
    const video = els.video;
    const canvas = els.overlayCanvas;

    // Canvas setup
    function resizeCanvas() {
      const rect = video.getBoundingClientRect();
      canvas.width = rect.width * window.devicePixelRatio;
      canvas.height = rect.height * window.devicePixelRatio;
      canvas.style.width = rect.width + "px";
      canvas.style.height = rect.height + "px";
      STATE.overlayCtx = canvas.getContext("2d");
      STATE.overlayCtx.scale(window.devicePixelRatio, window.devicePixelRatio);
    }

    video.addEventListener("loadedmetadata", () => {
      resizeCanvas();
      els.fpsDisplay.textContent = `${video.duration ? Math.round(video.duration) : "—"}s`;
    });

    // salida.json puede tardar más que los metadatos del video: si ya están
    // listos, inicializa el canvas y los contadores sin esperar otro evento.
    if (video.readyState >= 1) {
      resizeCanvas();
      els.fpsDisplay.textContent = `${video.duration ? Math.round(video.duration) : "—"}s`;
      updateOverlay();
    }

    video.addEventListener("timeupdate", () => {
      updateOverlay();
      updateTimelineProgress();
    });

    video.addEventListener("play", () => { STATE.isPlaying = true; });
    video.addEventListener("pause", () => { STATE.isPlaying = false; });

    window.addEventListener("resize", () => {
      resizeCanvas();
      if (STATE.chartInstance) STATE.chartInstance.resize();
    });

    // El clic sobre el video lo gestiona el reproductor nativo:
    // reproduce/pausa sin saltar a la posición del cursor. Para buscar un
    // instante concreto están la barra de progreso y la timeline.
  }

  function updateOverlay() {
    const ctx = STATE.overlayCtx;
    if (!ctx || !STATE.data) return;

    const video = els.video;
    const currentTime = video.currentTime;
    const fps = STATE.data.metadatos_procesamiento?.fps_video || 30;
    // salida.json numera los frames desde 1: el frame 1 es el primer frame del video.
    const frameIdx = Math.min(STATE.totalFrames || Infinity, Math.round(currentTime * fps) + 1);

    // Find detections for current frame
    const frameData = STATE.detections.find(d => d.frame === frameIdx) ||
                      STATE.detections.find(d => Math.abs(d.timestamp - currentTime) < 1/fps);

    // Update info overlay
    els.currentFrame.textContent = frameIdx;
    els.currentTime.textContent = fmtTime(currentTime);
    const frameCount = frameData?.conteos ?
      Object.values(frameData.conteos).reduce((a,b)=>a+b,0) : 0;
    els.frameCount.textContent = frameCount;

    const rect = video.getBoundingClientRect();
    ctx.clearRect(0, 0, rect.width, rect.height);

    // El video ya trae las cajas dibujadas; el canvas es opcional.
    if (!STATE.showOverlay || !frameData?.detecciones?.length) return;

    // Las bbox están en la resolución original (1920x1088), no en la del MP4 720p.
    const [srcW, srcH] = (STATE.data.metadatos_procesamiento?.resolucion ||
      `${video.videoWidth}x${video.videoHeight}`).split("x").map(Number);

    // Área real del video dentro del contenedor (object-fit: contain).
    const videoAspect = video.videoWidth / video.videoHeight;
    const rectAspect = rect.width / rect.height;
    let displayW = rect.width;
    let displayH = rect.height;
    let offsetX = 0;
    let offsetY = 0;
    if (rectAspect > videoAspect) {
      displayW = rect.height * videoAspect;
      offsetX = (rect.width - displayW) / 2;
    } else {
      displayH = rect.width / videoAspect;
      offsetY = (rect.height - displayH) / 2;
    }

    const scaleX = displayW / srcW;
    const scaleY = displayH / srcH;

    ctx.lineWidth = 2;
    ctx.font = "12px Inter, sans-serif";

    frameData.detecciones.forEach(det => {
      const [x1, y1, x2, y2] = det.bbox;
      const color = CLASS_COLORS[det.clase] || "#fff";

      // Scale to display coordinates
      const dx1 = offsetX + x1 * scaleX;
      const dy1 = offsetY + y1 * scaleY;
      const dx2 = offsetX + x2 * scaleX;
      const dy2 = offsetY + y2 * scaleY;
      const dw = dx2 - dx1;
      const dh = dy2 - dy1;

      // Box
      ctx.strokeStyle = det.infraccion ? "#ef4444" : color;
      ctx.lineWidth = det.infraccion ? 3 : 2;
      ctx.strokeRect(dx1, dy1, dw, dh);

      // Label background
      const label = `${CLASS_LABELS[det.clase] || det.clase} ${det.confianza.toFixed(2)}${det.infraccion ? " 🚨" : ""}`;
      const metrics = ctx.measureText(label);
      const tw = metrics.width + 8;
      const th = 20;
      const labelX = Math.min(Math.max(0, dx1), Math.max(0, rect.width - tw - 2));
      const labelY = Math.max(th + 4, dy1);

      ctx.fillStyle = det.infraccion ? "#ef4444" : color;
      ctx.fillRect(labelX, labelY - th - 4, tw, th + 4);

      // Label text
      ctx.fillStyle = "#fff";
      ctx.fillText(label, labelX + 4, labelY - 6);
    });
  }

  function updateTimelineProgress() {
    if (!els.timelineSlider) return;
    const pct = (els.video.currentTime / els.video.duration) * 100 || 0;
    els.timelineSlider.value = pct;
    els.timelineTime.textContent = `${fmtTime(els.video.currentTime)} / ${fmtTime(els.video.duration)}`;
  }

  function seekTo(pct) {
    if (els.video.duration) {
      els.video.currentTime = (pct / 100) * els.video.duration;
    }
  }

  function initTimeline() {
    // Build timeline events from detections
    const events = [];
    STATE.detections.forEach(frame => {
      if (frame.detecciones?.length) {
        const hasInfraccion = frame.detecciones.some(d => d.infraccion);
        events.push({
          frame: frame.frame,
          time: frame.timestamp,
          detections: frame.detecciones,
          hasInfraccion,
        });
      }
    });

    // Render timeline
    STATE.timelineEvents = events;
    renderTimeline(events);

    // Slider
    els.timelineSlider.addEventListener("input", (e) => {
      seekTo(e.target.value);
    });

    // Keyboard shortcuts (consolidados en un solo listener)
    document.addEventListener("keydown", (e) => {
      if (e.target.tagName === "INPUT" || e.target.tagName === "TEXTAREA") return;
      if (e.key === " ") { e.preventDefault(); els.video.paused ? els.video.play() : els.video.pause(); }
      if (e.key === "ArrowRight") { els.video.currentTime += 5; }
      if (e.key === "ArrowLeft") { els.video.currentTime -= 5; }
      if (e.key === "f") { els.btnFullscreen.click(); }
      if (e.key === "Escape") { closeModal(); }
      if (e.key === ".") { e.preventDefault(); els.video.currentTime = Math.min(els.video.duration, els.video.currentTime + 1); }
      if (e.key === ",") { e.preventDefault(); els.video.currentTime = Math.max(0, els.video.currentTime - 1); }
    });
  }

  function renderTimeline(events) {
    if (!els.timelineContainer) return;

    if (!events?.length) {
      els.timelineContainer.innerHTML = `<div class="empty-state" style="padding: var(--space-6); text-align: center; color: var(--text-muted);">Sin detecciones en el video</div>`;
      return;
    }

    els.timelineContainer.innerHTML = events.slice(0, MAX_TIMELINE_EVENTS).map((evt, idx) => `
      <div class="timeline-event" data-index="${idx}" data-time="${esc(evt.time)}" role="listitem" tabindex="0">
        <div class="timeline-marker" style="--event-color: ${evt.hasInfraccion ? '#ef4444' : 'var(--accent-primary)'}"></div>
        <div class="timeline-content">
          <div class="timeline-time">${fmtTime(Number(evt.time))} (Frame ${esc(evt.frame)})</div>
          <div class="timeline-detections">
            ${evt.detections.map(d => `
              <span class="detection-tag ${d.infraccion ? 'infraccion' : ''}" style="border-color: ${esc(CLASS_COLORS[d.clase] || '#666')}">
                ${esc(CLASS_LABELS[d.clase] || d.clase)} ${Number(d.confianza).toFixed(2)}
              </span>
            `).join("")}
          </div>
        </div>
      </div>
    `).join("");

    // Click handlers
    els.timelineContainer.querySelectorAll(".timeline-event").forEach((el, idx) => {
      el.addEventListener("click", () => openModal(events[idx]));
      el.addEventListener("keydown", (e) => {
        if (e.key === "Enter" || e.key === " ") { e.preventDefault(); openModal(events[idx]); }
      });
    });
  }

  function openModal(event) {
    if (!els.modal || !event) return;

    const detectionsHtml = event.detections.map(d => `
      <div class="detail-row">
        <span class="detail-label">${esc(CLASS_LABELS[d.clase] || d.clase)}</span>
        <span class="detail-value">${Number(d.confianza).toFixed(3)} ${d.infraccion ? "🚨 INFRACCIÓN" : ""}</span>
      </div>
    `).join("");

    els.modalBody.innerHTML = `
      <div class="modal-detail">
        <div class="detail-row">
          <span class="detail-label">Tiempo</span>
          <span class="detail-value">${fmtTime(Number(event.time))}</span>
        </div>
        <div class="detail-row">
          <span class="detail-label">Frame</span>
          <span class="detail-value">${esc(event.frame)}</span>
        </div>
        <div class="detail-row">
          <span class="detail-label">Total objetos</span>
          <span class="detail-value">${Number(event.detections.length)}</span>
        </div>
        ${detectionsHtml}
      </div>
    `;

    els.modal.showModal();
    STATE.selectedEvent = event;

    // Focus trap básico para el modal (accesibilidad teclado)
    const trapModal = els.modal;
    const getFocusables = () => trapModal.querySelectorAll('button, [href], input, select, textarea, [tabindex]:not([tabindex="-1"])');
    const firstF = getFocusables()[0];
    const lastF = getFocusables()[getFocusables().length - 1];
    if (firstF) firstF.focus();
    trapModal.removeEventListener('keydown', modalTrapHandler);
    modalTrapHandler = (e) => {
      if (e.key !== 'Tab') return;
      const f = getFocusables();
      const ff = f[0];
      const lf = f[f.length - 1];
      if (e.shiftKey) {
        if (document.activeElement === ff) { e.preventDefault(); lf.focus(); }
      } else {
        if (document.activeElement === lf) { e.preventDefault(); ff.focus(); }
      }
    };
    trapModal.addEventListener('keydown', modalTrapHandler);

    // Highlight in timeline
    document.querySelectorAll(".timeline-event").forEach(el => {
      el.classList.toggle("selected", el.dataset.index == STATE.timelineEvents.indexOf(event));
    });

    // Seek video to event time
    els.video.currentTime = event.time;
  }

  // ========================================
  // CHART
  // ========================================

  function initChart() {
    if (!els.chartCanvas || !STATE.data) return;
    const { cuentas } = STATE.data;

    const labels = ["Carros", "Motos", "Autobuses", "Personas", "Infracciones"];
    const values = [
      cuentas.carros || 0,
      cuentas.motos || 0,
      cuentas.autobuses || 0,
      cuentas.personas || 0,
      cuentas.infracciones || 0,
    ];
    const bgColors = [
      "rgba(249, 115, 22, 0.8)",
      "rgba(217, 70, 239, 0.8)",
      "rgba(234, 179, 8, 0.8)",
      "rgba(34, 197, 94, 0.8)",
      "rgba(239, 68, 68, 0.8)",
    ];
    const borderColors = bgColors.map(c => c.replace("0.8", "1"));

    if (STATE.chartInstance) STATE.chartInstance.destroy();

    // Tabla accesible del chart (alternativa textual a los ejes del canvas)
    if (els.chartDataBody) {
      els.chartDataBody.innerHTML = values.map((v, i) => `
        <tr>
          <th scope="row">${esc(labels[i])}</th>
          <td>${esc(v)}</td>
        </tr>
      `).join("");
    }

    STATE.chartInstance = new Chart(els.chartCanvas, {
      type: "bar",
      data: { labels, datasets: [{
        label: "Conteo máximo simultáneo",
        data: values,
        backgroundColor: bgColors,
        borderColor: borderColors,
        borderWidth: 1,
        borderRadius: 4,
      }] },
      options: {
        indexAxis: "y",
        responsive: true,
        maintainAspectRatio: false,
        plugins: { legend: { display: false }, tooltip: { enabled: true } },
        scales: {
          x: { beginAtZero: true, ticks: { stepSize: 1, font: { family: "'Inter', sans-serif", size: 11 } }, grid: { drawBorder: false } },
          y: { ticks: { font: { family: "'Source Serif 4', serif", size: 13, weight: 600 } }, grid: { drawBorder: false } },
        },
        animation: { duration: 800 },
      },
    });

    // Ocultar skeleton al renderizar el chart
    if (els.chartSkeleton) els.chartSkeleton.classList.add("hidden");
  }

  // ========================================
  // INIT
  // ========================================

  if (document.readyState === "loading") {
    document.addEventListener("DOMContentLoaded", loadData);
  } else {
    loadData();
  }

})();