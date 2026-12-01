// Renders the assembly GLB files to PNG with three.js in headless Chromium.
//
//   cd hardware/assembly/render && npm install three@0.169.0 playwright && node render.mjs
//
// (In the cloud session Chromium is pre-installed; elsewhere run `npx playwright install chromium` once.)
// Views and their settings are in VIEWS below. Output: ../renders/*.png
import http from 'node:http';
import fs from 'node:fs';
import path from 'node:path';
import { fileURLToPath } from 'node:url';
import { createRequire } from 'node:module';
import { execSync } from 'node:child_process';

// playwright: local install, else the global one (cloud session)
let chromium;
try { ({ chromium } = await import('playwright')); } catch {
  const g = execSync('npm root -g').toString().trim();
  ({ chromium } = createRequire(path.join(g, 'x.js'))('playwright'));
}

const here = path.dirname(fileURLToPath(import.meta.url));
const root = path.resolve(here, '..');
const outDir = path.join(root, 'renders');
fs.mkdirSync(outDir, { recursive: true });

// cam: direction the camera looks FROM (world: x right, y back, z up), ortho or perspective
const VIEWS = [
  { name: 'assembled_iso', glb: 'aquasentinel_assembly.glb', cam: [-0.9, -1.25, 0.95], hide: ['cabinet'], labels: false, zoom: 0.8 },
  { name: 'assembled_iso_cabinet', glb: 'aquasentinel_assembly.glb', cam: [-0.9, -1.25, 0.95], hide: [], labels: false, zoom: 0.8 },
  { name: 'assembled_back_iso', glb: 'aquasentinel_assembly.glb', cam: [1.0, 1.2, 0.9], hide: ['cabinet'], labels: false, zoom: 0.8 },
  { name: 'exploded_iso', glb: 'aquasentinel_exploded.glb', cam: [-0.9, -1.3, 0.85], hide: ['tubing', 'cables', 'water'], labels: true, zoom: 0.85 },
  { name: 'view_top', glb: 'aquasentinel_assembly.glb', cam: [0, -0.0001, 1], ortho: true, hide: ['cabinet'], labels: true },
  { name: 'view_front', glb: 'aquasentinel_assembly.glb', cam: [0, -1, 0], ortho: true, hide: ['cabinet'], labels: false },
  { name: 'view_side', glb: 'aquasentinel_assembly.glb', cam: [1, 0, 0], ortho: true, hide: ['cabinet'], labels: false },
  { name: 'enclosure_detail', glb: 'aquasentinel_assembly.glb', cam: [-0.55, -1.0, 0.8], hide: ['cabinet'], labels: false,
    focus: ['enclosure_base', 'enclosure_lid', 'brand_plate', 'enclosure_feet'], zoom: 0.8 },
  { name: 'enclosure_exploded', glb: 'aquasentinel_exploded.glb', cam: [-0.55, -1.0, 0.8], hide: [], labels: true,
    focus: ['enclosure_base', 'enclosure_lid', 'brand_plate', 'enclosure_feet', 'electronics'], only: true, zoom: 0.85 },
  { name: 'wet_zone_detail', glb: 'aquasentinel_assembly.glb', cam: [-0.4, -1.0, 0.75], hide: ['cabinet'], labels: false,
    focus: ['holder_base', 'flow_cell', 'holder_carriage', 'camera', 'esp_adapter', 'diffuser'], zoom: 0.8 },
];

const mime = { '.html': 'text/html', '.js': 'text/javascript', '.mjs': 'text/javascript', '.glb': 'model/gltf-binary' };
const server = http.createServer((req, res) => {
  const url = decodeURIComponent(req.url.split('?')[0]);
  let file;
  if (url === '/') file = path.join(here, 'page.html');
  else if (url.startsWith('/three/')) file = path.join(here, 'node_modules', 'three', url.slice(7));
  else file = path.join(root, url.slice(1));
  if (!file.startsWith(here) && !file.startsWith(root)) { res.writeHead(403); return res.end(); }
  fs.readFile(file, (err, data) => {
    if (err) { res.writeHead(404); return res.end(); }
    res.writeHead(200, { 'Content-Type': mime[path.extname(file)] || 'application/octet-stream' });
    res.end(data);
  });
});
await new Promise(r => server.listen(0, r));
const port = server.address().port;

const browser = await chromium.launch({ args: ['--use-gl=angle', '--use-angle=swiftshader', '--enable-unsafe-swiftshader'] });
const page = await browser.newPage({ viewport: { width: 1600, height: 1000 }, deviceScaleFactor: 1 });
page.on('console', m => { if (m.type() === 'error') console.error('page:', m.text()); });
for (const v of VIEWS) {
  await page.goto(`http://localhost:${port}/?v=${encodeURIComponent(JSON.stringify(v))}`);
  await page.waitForFunction(() => window.__done === true, null, { timeout: 120000 });
  await page.screenshot({ path: path.join(outDir, `${v.name}.png`) });
  console.log('rendered', v.name);
}
await browser.close();
server.close();
