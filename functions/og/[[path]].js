/* 共有の画像：GET /og/<ページID>/<段の目印>.png?t=<語句>&v=<印>（2026-12-11。作りは lib/og/share.js・card.js）
   描いた画像は Cloudflare に取っておき、同じ住所には描き直さずに返す。
   描けなかったときは共通の og.png を返す。 */
import { loadEntry } from '../../lib/og/share.js';
import { renderPng } from '../../lib/og/card.js';

const KEEP = 'public, max-age=31536000, immutable';

async function fallback(env, origin) {
  const r = await env.ASSETS.fetch(new Request(origin + '/og.png'));
  return new Response(r.body, { status: 200, headers: { 'content-type': 'image/png', 'cache-control': 'public, max-age=300' } });
}

export async function onRequestGet({ request, env, params, waitUntil }) {
  const url = new URL(request.url);
  const seg = [].concat(params.path || []);
  if (seg.length !== 2 || !/\.png$/.test(seg[1])) return new Response('not found', { status: 404 });
  const cache = caches.default;
  const key = new Request(url.toString(), { method: 'GET' });
  const hit = await cache.match(key);
  if (hit) return hit;
  const e = await loadEntry(env, url.origin, seg[0], seg[1].slice(0, -4));
  if (!e || !e.found) return fallback(env, url.origin);
  try {
    const png = await renderPng(env, url.origin, e, url.searchParams.get('t'));
    const res = new Response(png, { headers: { 'content-type': 'image/png', 'cache-control': KEEP } });
    waitUntil(cache.put(key, res.clone()));
    return res;
  } catch (err) {
    console.log('og render', String(err && err.stack || err));
    return fallback(env, url.origin);
  }
}
