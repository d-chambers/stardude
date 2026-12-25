// Serves dist/ with the headers that WebAssembly threads need: node serve.mjs [port] [folder]
// PLAIN=1 leaves them out, as GitHub Pages does.
import { createReadStream } from 'node:fs';
import { stat } from 'node:fs/promises';
import http from 'node:http';
import path from 'node:path';

const ROOT = path.resolve(process.argv[3] ?? path.join(import.meta.dirname, 'dist'));
const TYPES = { '.html': 'text/html; charset=utf-8', '.js': 'text/javascript; charset=utf-8', '.wasm': 'application/wasm' };

http.createServer(async (request, response) => {
  try {
    const file = path.join(ROOT, path.normalize(decodeURIComponent(new URL(request.url, 'http://x').pathname)).replace(/\/$/, '/index.html'));
    if (!file.startsWith(ROOT + path.sep)) throw new Error('outside');
    const { size, mtimeMs } = await stat(file);
    response.writeHead(200, {
      'Content-Type': TYPES[path.extname(file)] ?? 'application/octet-stream',
      'Content-Length': size,
      'Cache-Control': 'no-cache',
      ETag: `"${size}-${mtimeMs}"`,
      ...(process.env.PLAIN ? {} : { 'Cross-Origin-Opener-Policy': 'same-origin', 'Cross-Origin-Embedder-Policy': 'require-corp' }),
    });
    if (request.method === 'HEAD') return response.end();
    createReadStream(file).pipe(response);
  } catch {
    response.writeHead(404).end('Not found');
  }
}).listen(Number(process.argv[2] ?? 8090), '127.0.0.1', function () { console.log(`http://localhost:${this.address().port}/`); });
