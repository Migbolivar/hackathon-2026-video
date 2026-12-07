/**
 * Servidor estático local con soporte de Range (206).
 *
 * `python3 -m http.server` no soporta Range: Chrome no puede hacer seek en
 * videos grandes y reinicia la reproducción. Este servidor sí lo soporta,
 * igual que Netlify en producción.
 *
 * Uso (desde la raíz del repositorio):
 *   node tools/serve_local.mjs
 *   PORT=8080 node tools/serve_local.mjs
 */

import http from "node:http";
import { createReadStream, statSync } from "node:fs";
import { extname, join, normalize, sep } from "node:path";

const root = process.cwd();
const port = Number(process.env.PORT || 8000);

const MIME = {
  ".html": "text/html; charset=utf-8",
  ".css": "text/css; charset=utf-8",
  ".js": "text/javascript; charset=utf-8",
  ".mjs": "text/javascript; charset=utf-8",
  ".json": "application/json; charset=utf-8",
  ".mp4": "video/mp4",
  ".jpg": "image/jpeg",
  ".jpeg": "image/jpeg",
  ".png": "image/png",
  ".svg": "image/svg+xml",
  ".ico": "image/x-icon",
  ".woff2": "font/woff2",
  ".txt": "text/plain; charset=utf-8",
};

function sendError(res, status, message) {
  res.writeHead(status, { "Content-Type": "text/plain; charset=utf-8" });
  res.end(message);
}

function parseRange(header, size) {
  const match = /^bytes=(\d*)-(\d*)$/.exec(header.trim());
  if (!match) return null;

  let start;
  let end;
  if (match[1] === "" && match[2] === "") return null;
  if (match[1] === "") {
    const suffix = Number(match[2]);
    if (!Number.isFinite(suffix) || suffix <= 0) return null;
    start = Math.max(0, size - suffix);
    end = size - 1;
  } else {
    start = Number(match[1]);
    end = match[2] === "" ? size - 1 : Number(match[2]);
  }

  if (!Number.isFinite(start) || !Number.isFinite(end)) return null;
  if (start < 0 || end < start || start >= size) return { invalid: true };
  return { start, end: Math.min(end, size - 1) };
}

const server = http.createServer((req, res) => {
  if (req.method !== "GET" && req.method !== "HEAD") {
    res.writeHead(405, { Allow: "GET, HEAD" });
    res.end("Method Not Allowed");
    return;
  }

  let pathname;
  try {
    pathname = decodeURIComponent(new URL(req.url, "http://localhost").pathname);
  } catch {
    sendError(res, 400, "Bad Request");
    return;
  }

  if (pathname.endsWith("/")) pathname += "index.html";

  const filePath = normalize(join(root, pathname));
  if (filePath !== root && !filePath.startsWith(root + sep)) {
    sendError(res, 403, "Forbidden");
    return;
  }

  let stat;
  try {
    stat = statSync(filePath);
  } catch {
    sendError(res, 404, "Not Found");
    return;
  }
  if (!stat.isFile()) {
    sendError(res, 404, "Not Found");
    return;
  }

  const type = MIME[extname(filePath).toLowerCase()] || "application/octet-stream";
  const baseHeaders = {
    "Content-Type": type,
    "Accept-Ranges": "bytes",
    "Cache-Control": "no-cache",
  };

  const rangeHeader = req.headers.range;
  if (rangeHeader) {
    const range = parseRange(rangeHeader, stat.size);
    if (!range || range.invalid) {
      res.writeHead(416, { ...baseHeaders, "Content-Range": `bytes */${stat.size}` });
      res.end();
      return;
    }

    const { start, end } = range;
    const headers = {
      ...baseHeaders,
      "Content-Range": `bytes ${start}-${end}/${stat.size}`,
      "Content-Length": end - start + 1,
    };
    res.writeHead(206, headers);
    if (req.method === "HEAD") {
      res.end();
    } else {
      const stream = createReadStream(filePath, { start, end });
      stream.on("error", (err) => {
        console.error(`Error streaming ${filePath}:`, err);
        res.destroy(err);
      });
      stream.pipe(res);
    }
    return;
  }

  res.writeHead(200, { ...baseHeaders, "Content-Length": stat.size });
  if (req.method === "HEAD") {
    res.end();
  } else {
    const stream = createReadStream(filePath);
    stream.on("error", (err) => {
      console.error(`Error streaming ${filePath}:`, err);
      res.destroy(err);
    });
    stream.pipe(res);
  }
});

const host = process.env.HOST || "127.0.0.1";
server.listen(port, host, () => {
  console.log(`Servidor local: http://${host}:${port}/frontend/index.html (root: ${root})`);
});
