/**
 * Verificación con navegador real (Chrome) del frontend y del video anotado.
 *
 * Uso:
 *   node verify.mjs http://localhost:8000/frontend/index.html
 *   node verify.mjs https://magenta-gecko-c2427d.netlify.app/
 *
 * Requiere Chrome instalado y Playwright (`npm install` en esta carpeta).
 * Sale con código 1 si alguna comprobación falla.
 */

import { chromium } from "playwright";
import { mkdir, writeFile } from "node:fs/promises";
import { resolve } from "node:path";

const target = process.argv[2] || process.env.VERIFY_URL || "http://localhost:8000/frontend/index.html";
const artifactDir = resolve("artifacts");
await mkdir(artifactDir, { recursive: true });

const targetUrl = new URL(target);
const slug = (targetUrl.hostname + targetUrl.pathname)
  .replace(/[^a-z0-9.-]+/gi, "_")
  .replace(/_+$/, "") || "local";

const checks = [];
const consoleErrors = [];
const pageErrors = [];
const failedRequests = [];
const badResponses = [];
const mediaResponses = [];

function check(name, ok, detail) {
  checks.push({ name, ok: Boolean(ok), detail });
  return Boolean(ok);
}

function summarizeVideo(video) {
  if (!video) return null;
  return {
    error: video.error
      ? { code: video.error.code, message: video.error.message }
      : null,
    readyState: video.readyState,
    networkState: video.networkState,
    duration: Number.isFinite(video.duration) ? video.duration : null,
    videoWidth: video.videoWidth,
    videoHeight: video.videoHeight,
    paused: video.paused,
    ended: video.ended,
    currentTime: video.currentTime,
    currentSrc: video.currentSrc,
  };
}

let browser;
let evidence;
try {
  browser = await chromium.launch({
    channel: "chrome",
    headless: true,
    args: ["--autoplay-policy=no-user-gesture-required", "--mute-audio"],
  });

  const context = await browser.newContext({
    viewport: { width: 1440, height: 1000 },
    deviceScaleFactor: 1,
  });
  const page = await context.newPage();

  page.on("console", (msg) => {
    if (msg.type() === "error") consoleErrors.push(msg.text());
  });
  page.on("pageerror", (err) => pageErrors.push(err.message));
  page.on("requestfailed", (req) => {
    const errorText = req.failure()?.errorText || "unknown";
    // net::ERR_ABORTED es esperado al superseder una petición Range en curso (p.ej. nuevo seek).
    const isMediaAbort = /video_anotado\.mp4|poster\.jpg|salida\.json/.test(req.url()) && errorText === "net::ERR_ABORTED";
    if (isMediaAbort) return;
    failedRequests.push({ url: req.url(), error: errorText });
  });
  page.on("response", (res) => {
    const url = res.url();
    if (/video_anotado\.mp4|salida\.json|poster\.jpg/.test(url)) {
      mediaResponses.push({ url, status: res.status(), contentType: res.headers()["content-type"] || null });
    }
    if (res.status() >= 400) badResponses.push({ url, status: res.status() });
  });

  const response = await page.goto(target, { waitUntil: "domcontentloaded", timeout: 60000 });
  check("HTTP del documento = 200", response?.status() === 200, response?.status());

  // El frontend carga salida.json y rellena la UI.
  await page.waitForFunction(
    () => {
      const total = document.getElementById("total-count")?.textContent?.trim();
      const json = document.getElementById("json-code")?.textContent || "";
      return total && total !== "—" && total !== "Error" && json.length > 1000;
    },
    null,
    { timeout: 90000 }
  );
  check("salida.json cargado y UI renderizada", true, "hero + métricas + visor JSON");

  const support = await page.evaluate(() => {
    const v = document.createElement("video");
    return {
      h264Baseline: v.canPlayType('video/mp4; codecs="avc1.42E01E"'),
      h264High: v.canPlayType('video/mp4; codecs="avc1.64001f"'),
      mp4: v.canPlayType("video/mp4"),
    };
  });
  check("Chrome soporta H.264/MP4", support.h264High !== "" && support.mp4 !== "", support);

  // Espera a que el MP4 tenga metadatos y datos suficientes.
  await page.waitForFunction(
    () => {
      const v = document.getElementById("video-player");
      return v && v.readyState >= 2 && Number.isFinite(v.duration) && v.duration > 0;
    },
    null,
    { timeout: 120000 }
  );

  const metadata = await page.evaluate(() => {
    const v = document.getElementById("video-player");
    return {
      error: v.error ? { code: v.error.code, message: v.error.message } : null,
      readyState: v.readyState,
      networkState: v.networkState,
      duration: v.duration,
      videoWidth: v.videoWidth,
      videoHeight: v.videoHeight,
      currentSrc: v.currentSrc,
      poster: v.poster,
    };
  });

  check("video.error es null", metadata.error === null, metadata.error);
  check("readyState >= 2 (HAVE_CURRENT_DATA)", metadata.readyState >= 2, metadata.readyState);
  check("duración ≈ 300 s", Math.abs(metadata.duration - 300.07) < 1.5, metadata.duration);
  check("resolución 1280×720", metadata.videoWidth === 1280 && metadata.videoHeight === 720,
    `${metadata.videoWidth}×${metadata.videoHeight}`);
  check("fuente = video_anotado.mp4", /video_anotado\.mp4/.test(metadata.currentSrc), metadata.currentSrc);
  check("póster = poster.jpg", /poster\.jpg/.test(metadata.poster), metadata.poster);

  // Reproducción real: play() y avance del reloj.
  const playResult = await page.evaluate(async () => {
    const v = document.getElementById("video-player");
    try {
      await v.play();
      return { ok: true, paused: v.paused };
    } catch (err) {
      return { ok: false, name: err.name, message: err.message };
    }
  });
  check("play() resuelve sin error", playResult.ok, playResult);

  await page.waitForTimeout(4000);
  const playback = await page.evaluate(() => {
    const v = document.getElementById("video-player");
    return {
      error: v.error ? { code: v.error.code, message: v.error.message } : null,
      currentTime: v.currentTime,
      paused: v.paused,
      ended: v.ended,
      readyState: v.readyState,
      videoWidth: v.videoWidth,
      videoHeight: v.videoHeight,
    };
  });
  check("el video avanza (currentTime > 1 s)", playback.currentTime > 1, playback.currentTime);
  check("el video no está pausado", playback.paused === false, playback.paused);
  check("sin error durante la reproducción", playback.error === null, playback.error);

  const ui = await page.evaluate(() => ({
    total: document.getElementById("total-count")?.textContent?.trim(),
    meta: document.getElementById("video-meta")?.textContent?.replace(/\s+/g, " ").trim(),
    metrics: document.querySelectorAll(".metric-card").length,
    timelineEvents: document.querySelectorAll(".timeline-event").length,
    jsonChars: document.getElementById("json-code")?.textContent?.length || 0,
    frameLabel: document.getElementById("current-frame")?.textContent?.trim(),
    timeLabel: document.getElementById("current-time")?.textContent?.trim(),
    objectLabel: document.getElementById("frame-count")?.textContent?.trim(),
  }));
  check("5 tarjetas de métricas", ui.metrics === 5, ui.metrics);
  check("timeline con eventos", ui.timelineEvents > 0, ui.timelineEvents);
  check("visor JSON completo", ui.jsonChars > 100000, ui.jsonChars);
  check("contador total visible", Boolean(ui.total) && ui.total !== "—", ui.total);
  check("overlay informa frame/tiempo/objetos", Boolean(ui.frameLabel) && Boolean(ui.timeLabel), ui);

  // Maquetación: tokens CSS resueltos, sin overflow horizontal y tarjetas contenidas.
  const layout = await page.evaluate(() => {
    const doc = document.documentElement;
    const layoutEl = document.querySelector(".layout");
    const sidebar = document.querySelector(".sidebar");
    const cards = [...document.querySelectorAll(".metric-card")];
    const sidebarRect = sidebar.getBoundingClientRect();
    const overflowCards = cards.filter((c) => {
      const r = c.getBoundingClientRect();
      return r.right > sidebarRect.right + 1 || r.left < sidebarRect.left - 1;
    }).length;
    const rootStyles = getComputedStyle(doc);
    return {
      scrollWidth: doc.scrollWidth,
      innerWidth: window.innerWidth,
      layoutPaddingLeft: getComputedStyle(layoutEl).paddingLeft,
      space6: rootStyles.getPropertyValue("--space-6").trim(),
      textXs: rootStyles.getPropertyValue("--text-xs").trim(),
      heroFontSize: getComputedStyle(document.querySelector(".hero-title")).fontSize,
      cards: cards.length,
      overflowCards,
      sidebarWidth: Math.round(sidebarRect.width),
    };
  });
  check("sin desbordamiento horizontal", layout.scrollWidth <= layout.innerWidth + 1,
    `${layout.scrollWidth}px <= ${layout.innerWidth}px`);
  check("tokens CSS resueltos", layout.space6 !== "" && layout.textXs !== "", layout);
  check("layout con padding", parseFloat(layout.layoutPaddingLeft) >= 16, layout.layoutPaddingLeft);
  check("hero con tipografía display", parseFloat(layout.heroFontSize) >= 40, layout.heroFontSize);
  check("5 métricas dentro del sidebar", layout.cards === 5 && layout.overflowCards === 0,
    { cards: layout.cards, overflowCards: layout.overflowCards, sidebarWidth: layout.sidebarWidth });

  // Regresión: los clics deben llegar a la barra de controles nativa.
  // Se pausa, se vuelve al inicio y se hace un clic real (no play() programático)
  // sobre el botón de play de Chrome.
  await page.evaluate(async () => {
    const v = document.getElementById("video-player");
    v.pause();
    v.currentTime = 0;
    await new Promise((r) => requestAnimationFrame(() => requestAnimationFrame(r)));
  });
  await page.locator("#video-player").scrollIntoViewIfNeeded();
  const videoBox = await page.locator("#video-player").boundingBox();
  // dy=32 cae en el botón de play nativo; dy=24 ya es la barra de progreso.
  const playPoint = { x: videoBox.x + 16, y: videoBox.y + videoBox.height - 32 };
  // Mover el ratón sobre el video hace visibles los controles nativos.
  await page.mouse.move(videoBox.x + videoBox.width / 2, videoBox.y + videoBox.height / 2);
  await page.waitForTimeout(300);

  const hitTarget = await page.evaluate(([x, y]) => {
    const el = document.elementFromPoint(x, y);
    const overlay = document.getElementById("video-overlay");
    const video = document.getElementById("video-player");
    return {
      tag: el?.tagName || null,
      id: el?.id || null,
      overlayPointerEvents: getComputedStyle(overlay).pointerEvents,
      overlayBottom: overlay.getBoundingClientRect().bottom,
      videoBottom: video.getBoundingClientRect().bottom,
    };
  }, [playPoint.x, playPoint.y]);
  check("el panel de info no tapa los controles", hitTarget.tag === "VIDEO", hitTarget);
  check("panel de info con pointer-events: none",
    hitTarget.overlayPointerEvents === "none", hitTarget.overlayPointerEvents);

  await page.mouse.click(playPoint.x, playPoint.y);
  await page.waitForTimeout(1500);
  const nativePlay = await page.evaluate(() => {
    const v = document.getElementById("video-player");
    return { paused: v.paused, currentTime: Number(v.currentTime.toFixed(2)) };
  });
  check("clic real en play nativo reproduce",
    nativePlay.paused === false && nativePlay.currentTime > 0.2, nativePlay);

  // Pausa para no seguir descargando y salta al frame de la infracción (24,5 s).
  await page.evaluate(async () => {
    const v = document.getElementById("video-player");
    v.pause();
    await new Promise((resolve) => {
      if (Math.abs(v.currentTime - 24.5) < 0.05) return resolve();
      v.addEventListener("seeked", resolve, { once: true });
      v.currentTime = 24.5;
    });
  });
  await page.waitForTimeout(800);

  const infraction = await page.evaluate(() => ({
    currentTime: document.getElementById("video-player").currentTime,
    frameLabel: document.getElementById("current-frame")?.textContent?.trim(),
    objectLabel: document.getElementById("frame-count")?.textContent?.trim(),
  }));
  check("salto al frame de infracción", Math.abs(infraction.currentTime - 24.5) < 0.5, infraction);

  // Regresión: clic en un evento de la timeline abre el modal y hace seek al frame.
  const lastEvent = page.locator(".timeline-event").last();
  const lastEventTime = Number(await lastEvent.getAttribute("data-time"));
  await lastEvent.click();
  await page.waitForFunction(
    (t) => {
      const modal = document.getElementById("detection-modal");
      const v = document.getElementById("video-player");
      return Boolean(modal?.open) && Math.abs(v.currentTime - t) < 0.5;
    },
    lastEventTime,
    { timeout: 15000 }
  );
  const timelineClick = await page.evaluate(() => {
    const modal = document.getElementById("detection-modal");
    const v = document.getElementById("video-player");
    return { modalOpen: modal ? modal.open : null, currentTime: v.currentTime };
  });
  check("clic en timeline abre modal y busca frame",
    Boolean(timelineClick.modalOpen) && Math.abs(timelineClick.currentTime - lastEventTime) < 0.5,
    { ...timelineClick, lastEventTime });

  // Cerrar el modal para no bloquear interacciones posteriores del suite.
  await page.evaluate(() => {
    const modal = document.getElementById("detection-modal");
    if (modal?.open) modal.close();
  });

  const pageScreenshot = resolve(artifactDir, `${slug}-page.png`);
  const videoScreenshot = resolve(artifactDir, `${slug}-infraccion.png`);
  await page.screenshot({ path: pageScreenshot, fullPage: true });
  await page.locator("#video-player").screenshot({ path: videoScreenshot });

  // Overlay interactivo: activarlo y comprobar que dibuja píxeles.
  await page.locator("#btn-overlay").click();
  await page.waitForTimeout(300);
  const overlay = await page.evaluate(() => {
    const canvas = document.getElementById("overlay-canvas");
    const ctx = canvas.getContext("2d");
    const { data } = ctx.getImageData(0, 0, canvas.width, canvas.height);
    let nonTransparent = 0;
    for (let i = 3; i < data.length; i += 4) if (data[i] > 0) nonTransparent++;
    return {
      pressed: document.getElementById("btn-overlay")?.getAttribute("aria-pressed"),
      width: canvas.width,
      height: canvas.height,
      nonTransparent,
    };
  });
  check("toggle de overlay activa aria-pressed", overlay.pressed === "true", overlay.pressed);
  check("overlay dibuja cajas sobre el frame", overlay.nonTransparent > 500, overlay.nonTransparent);

  // Descarga por rangos (lo que hace el navegador para reproducir MP4).
  const videoUrl = new URL("video_anotado.mp4", target).href;
  const rangeResponse = await context.request.get(videoUrl, {
    headers: { Range: "bytes=0-1023" },
    timeout: 60000,
  });
  const rangeHeaders = rangeResponse.headers();
  const rangeCheck = {
    status: rangeResponse.status(),
    contentRange: rangeHeaders["content-range"] || null,
    contentType: rangeHeaders["content-type"] || null,
    acceptRanges: rangeHeaders["accept-ranges"] || null,
  };
  check("MP4 responde 206 a Range", rangeResponse.status() === 206, rangeCheck);
  check("MP4 Content-Type video/mp4", /video\/mp4/.test(rangeCheck.contentType || ""), rangeCheck.contentType);

  check("sin errores de consola", consoleErrors.length === 0, consoleErrors);
  check("sin excepciones de página", pageErrors.length === 0, pageErrors);
  check("sin requests fallidos", failedRequests.length === 0, failedRequests);
  check("sin respuestas HTTP >= 400", badResponses.length === 0, badResponses);

  const videoMedia = mediaResponses.find((r) => /video_anotado\.mp4/.test(r.url));
  check("el navegador descargó el MP4", Boolean(videoMedia) && [200, 206].includes(videoMedia.status),
    videoMedia || null);

  evidence = {
    target,
    verifiedAt: new Date().toISOString(),
    browser: {
      channel: "chrome",
      version: browser.version(),
      userAgent: await page.evaluate(() => navigator.userAgent),
    },
    support,
    metadata,
    playback,
    ui,
    layout,
    infraction,
    overlay,
    nativePlay,
    hitTarget,
    range: rangeCheck,
    mediaResponses,
    consoleErrors,
    pageErrors,
    failedRequests,
    badResponses,
    checks,
    passed: checks.filter((c) => c.ok).length,
    failed: checks.filter((c) => !c.ok).length,
    screenshots: { page: pageScreenshot, video: videoScreenshot },
  };
} catch (err) {
  evidence = {
    target,
    verifiedAt: new Date().toISOString(),
    fatalError: err?.stack || String(err),
    checks,
    consoleErrors,
    pageErrors,
    failedRequests,
    badResponses,
    mediaResponses,
    passed: checks.filter((c) => c.ok).length,
    failed: checks.filter((c) => !c.ok).length + 1,
  };
} finally {
  if (browser) await browser.close();
}

const evidencePath = resolve(artifactDir, `${slug}.json`);
await writeFile(evidencePath, JSON.stringify(evidence, null, 2), "utf8");

console.log(JSON.stringify({
  target: evidence.target,
  browser: evidence.browser,
  passed: evidence.passed,
  failed: evidence.failed,
  fatalError: evidence.fatalError,
  failedChecks: (evidence.checks || []).filter((c) => !c.ok),
  screenshots: evidence.screenshots,
  evidence: evidencePath,
}, null, 2));

process.exit(evidence.failed > 0 ? 1 : 0);
