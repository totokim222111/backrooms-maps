// node tools/shoot.mjs still t1,t2,... dir [samples] [query]      seconds; a free still is  name@t@x:y:z>x:y:z@fov
// node tools/shoot.mjs film START END out.mp4 [samples]
import {createServer} from 'node:http'; import {spawn} from 'node:child_process'; import {createReadStream, existsSync, mkdirSync, writeFileSync} from 'node:fs';
import {mkdtemp, rm} from 'node:fs/promises'; import {createRequire} from 'node:module'; import path from 'node:path'; import {tmpdir} from 'node:os';
const ROOT = path.resolve(import.meta.dirname, '..'), require = createRequire(import.meta.url);

const {chromium} = require('playwright-core'), [mode, ...A] = process.argv.slice(2), MIME = {'.html': 'text/html', '.js': 'text/javascript', '.json': 'application/json', '.png': 'image/png'}; let ff = null, code = 0;
const srv = createServer((q, r) => {
  const u = new URL(q.url, 'http://x');
  if (q.method === 'POST' && u.pathname === '/frame') { const ch = []; q.on('data', d => ch.push(d)); q.on('end', () => { const go = () => r.writeHead(200).end('ok'); if (ff.stdin.write(Buffer.concat(ch))) go(); else ff.stdin.once('drain', go); }); return; }
  const f = path.join(ROOT, decodeURIComponent(u.pathname)); if (!f.startsWith(ROOT) || !existsSync(f)) return r.writeHead(404).end();
  r.writeHead(200, {'content-type': MIME[path.extname(f)] || 'application/octet-stream', 'cache-control': 'no-store'}); createReadStream(f).pipe(r);
});
await new Promise(k => srv.listen(0, '127.0.0.1', k)); const base = `http://127.0.0.1:${srv.address().port}`, prof = await mkdtemp(path.join(tmpdir(), 'hum-'));
const ctx = await chromium.launchPersistentContext(prof, {executablePath: process.env.CHROME, headless: true, args: ['--enable-gpu', '--ignore-gpu-blocklist', '--use-angle=d3d11'], viewport: {width: 1920, height: 1080}});
try {
  const pg = ctx.pages()[0] ?? await ctx.newPage(); pg.setDefaultTimeout(0); const said = new Set(); pg.on('pageerror', e => { console.log('[pageerror]', e.message); process.exitCode = 1; ctx.close().catch(() => {}); }); pg.on('console', m => { const s = m.text().slice(0, 1800); if (['error', 'warning'].includes(m.type()) && !said.has(s)) { said.add(s); console.log('[page]', s); } }); pg.on('pageerror', e => console.log('[page error]', e.message));
  await pg.goto(`${base}/web/shoot.html${mode === 'still' && A[3] ? '?' + A[3] : ''}`); await pg.waitForFunction('window.film?.ready || window.filmError', null, {timeout: 400000}); const err = await pg.evaluate('window.filmError'); if (err) throw Error(err);
  console.log('gpu', await pg.evaluate(`(() => { const g = document.createElement('canvas').getContext('webgl2'), e = g.getExtension('WEBGL_debug_renderer_info'); return g.getParameter(e ? e.UNMASKED_RENDERER_WEBGL : g.RENDERER); })()`));
  if (mode === 'check') console.log(await pg.evaluate('film.compile()') || 'all programs fine');
  else if (mode === 'still') {
    mkdirSync(A[1], {recursive: true});
    for (const s of A[0].split(',')) {
      const t0 = Date.now(), [nm, tt, pp, fov] = s.split('@'), v = q => q.split(':').map(Number), o = pp ? {p: v(pp.split('>')[0]), to: v(pp.split('>')[1]), fov: Number(fov || 60), lid: 0} : null, T = Number(tt ?? nm);
      const [url, ev] = await pg.evaluate(([t, n, o]) => { film.setFree(o); const ev = film.frame(t, n); return [document.getElementById('c').toDataURL('image/png'), ev]; }, [T, Number(A[2] || 8), o]); writeFileSync(path.join(A[1], `${nm}.png`), Buffer.from(url.split(',')[1], 'base64')); console.log('still', nm, Date.now() - t0, 'ms', ev, 'draws');
    }
  } else {
    const a = Number(A[0]), b = Number(A[1]);
    ff = spawn('ffmpeg', ['-y', '-v', 'error', '-f', 'rawvideo', '-pix_fmt', 'rgba', '-s', '1920x1080', '-r', '24', '-i', '-', '-vf', 'vflip,scale=out_color_matrix=bt709:out_range=tv', '-c:v', 'libx264', '-preset', 'medium', '-crf', '15', '-maxrate', '40M', '-bufsize', '80M', '-pix_fmt', 'yuv420p', '-colorspace', 'bt709', '-color_primaries', 'bt709', '-color_trc', 'bt709', A[2]], {stdio: ['pipe', 'inherit', 'inherit']});
    const end = new Promise(k => ff.on('close', k)), tick = setInterval(() => pg.evaluate('film.done').then(n => console.log('frames', n, 'of', b - a)).catch(() => {}), 30000);
    const ms = await pg.evaluate(([u, a, b, n]) => film.stream(u, a, b, n), [base + '/frame', a, b, Number(A[3] || 16)]); clearInterval(tick); ff.stdin.end(); code = await end; console.log(`film ${a}-${b}: ${ms.toFixed(0)} ms per frame, ffmpeg ${code}`);
  }
} catch (e) { console.log('FAILED', e.message); code = 1; } finally { await ctx.close(); srv.close(); await rm(prof, {recursive: true, force: true, maxRetries: 6, retryDelay: 200}).catch(() => {}); }
process.exit(code);
