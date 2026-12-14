#!/usr/bin/env node
/*
 * Prueba en navegador real (Chromium con Playwright) de las páginas publicadas en docs/.
 *
 * Uso (desde la raíz del repositorio):
 *     node scripts/pruebas/comprobar_navegador.js
 *
 * Necesita Node.js y Playwright con Chromium (npm i -g playwright && npx playwright install chromium,
 * o cualquier instalación en la que require('playwright') funcione).
 *
 * Sirve docs/ en 127.0.0.1 con un servidor propio y, para cada página indexable a 360, 768 y
 * 1280 px de ancho, comprueba:
 *   - que no hay desplazamiento horizontal de la página;
 *   - que ningún recurso local (de docs/) da error 404 ni falla al cargar;
 *   - que no hay errores de JavaScript en la página.
 * Los recursos de otros dominios (Google Fonts, s.w.org, theswisstree.ch…) no se tienen en
 * cuenta, porque dependen de la red. Devuelve código 1 si hay errores.
 */
const http = require('http');
const fs = require('fs');
const path = require('path');

let chromium;
try {
  ({ chromium } = require('playwright'));
} catch (e) {
  console.error('No se encuentra Playwright: instálalo con «npm i -g playwright» o «npm i playwright».');
  process.exit(2);
}

const RAIZ = path.resolve(__dirname, '..', '..', 'docs');
const PAGINAS = ['', 'aviso-legal-y-privacidad/', 'politica-de-cookies/'];
const ANCHOS = [360, 768, 1280];
const TIPOS = {
  '.html': 'text/html; charset=utf-8', '.css': 'text/css', '.js': 'text/javascript', '.json': 'application/json',
  '.png': 'image/png', '.jpg': 'image/jpeg', '.jpeg': 'image/jpeg', '.svg': 'image/svg+xml', '.gif': 'image/gif',
  '.webp': 'image/webp', '.mp4': 'video/mp4', '.woff': 'font/woff', '.woff2': 'font/woff2', '.ttf': 'font/ttf',
  '.eot': 'application/vnd.ms-fontobject', '.xml': 'application/xml', '.txt': 'text/plain',
};

function servidor() {
  return http.createServer((req, res) => {
    let ruta = decodeURIComponent(new URL(req.url, 'http://x').pathname);
    let archivo = path.join(RAIZ, ruta);
    if (!archivo.startsWith(RAIZ)) { res.writeHead(403); return res.end(); }
    if (fs.existsSync(archivo) && fs.statSync(archivo).isDirectory()) archivo = path.join(archivo, 'index.html');
    fs.readFile(archivo, (err, datos) => {
      if (err) { res.writeHead(404); return res.end('no existe'); }
      res.writeHead(200, { 'Content-Type': TIPOS[path.extname(archivo).toLowerCase()] || 'application/octet-stream' });
      res.end(datos);
    });
  });
}

(async () => {
  const srv = servidor();
  await new Promise((ok) => srv.listen(0, '127.0.0.1', ok));
  const base = `http://127.0.0.1:${srv.address().port}/`;
  const navegador = await chromium.launch();
  const errores = [];
  for (const ancho of ANCHOS) {
    for (const pagina of PAGINAS) {
      const p = await navegador.newPage({ viewport: { width: ancho, height: 800 } });
      const nombre = `${pagina || 'portada'} a ${ancho} px`;
      p.on('pageerror', (e) => errores.push(`${nombre}: error de JavaScript: ${e.message}`));
      p.on('response', (r) => {
        if (r.url().startsWith(base) && r.status() >= 400) errores.push(`${nombre}: ${r.status()} ${r.url().slice(base.length)}`);
      });
      p.on('requestfailed', (r) => {
        const motivo = (r.failure() || {}).errorText || '';
        // los vídeos se cancelan a propósito (peticiones por rangos): no es un fallo
        if (r.url().startsWith(base) && !/ERR_ABORTED/.test(motivo)) errores.push(`${nombre}: falla ${r.url().slice(base.length)} (${motivo})`);
      });
      await p.goto(base + pagina, { waitUntil: 'load', timeout: 60000 });
      await p.evaluate(async () => {
        for (let y = 0; y < document.body.scrollHeight; y += 500) { window.scrollTo(0, y); await new Promise((r) => setTimeout(r, 60)); }
      });
      await p.waitForTimeout(500);
      const { ancho: total, visible } = await p.evaluate(() => ({
        ancho: document.documentElement.scrollWidth, visible: document.documentElement.clientWidth,
      }));
      if (total > visible + 1) errores.push(`${nombre}: desplazamiento horizontal (${total} px de contenido en ${visible} px)`);
      await p.close();
    }
  }
  await navegador.close();
  srv.close();
  for (const e of errores) console.log('ERROR:', e);
  console.log(`\n${PAGINAS.length * ANCHOS.length} combinaciones de página y ancho revisadas: ${errores.length} errores.`);
  process.exit(errores.length ? 1 : 0);
})();
