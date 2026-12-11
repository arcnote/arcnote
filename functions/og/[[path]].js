/* 共有の画像：GET /og/<ページID>/<段の目印>.png?t=<語句>&v=<印>（2026-12-11。作りは lib/og/share.js・card.js）
   学習ノート：GET /og/notes/<ノートの名>.png?v=<印>（題と副題をノートのページから取る。印は build.py の note_og_image）
   描いた画像は Cloudflare に取っておき、同じ住所には描き直さずに返す。
   描けなかったときは共通の og.png を返す。 */
import { loadEntry } from '../../lib/og/share.js';
import { renderPng, renderNotePng } from '../../lib/og/card.js';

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
  if (seg[0] === 'notes') return note(request, env, url, seg[1].slice(0, -4), cache, key, waitUntil);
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

const strip = s => s.replace(/<[^>]+>/g, '').replace(/&amp;/g, '&').replace(/&lt;/g, '<').replace(/&gt;/g, '>').replace(/&quot;/g, '"').replace(/&#39;/g, "'").trim();

async function note(request, env, url, slug, cache, key, waitUntil) {
  if (!/^[a-z0-9-]{1,80}$/.test(slug) || slug === 'index') return new Response('not found', { status: 404 });
  const r = await env.ASSETS.fetch(new Request(url.origin + '/notes/' + slug));
  if (!r.ok) return fallback(env, url.origin);
  const t = await r.text();
  const h1 = t.match(/<h1>([\s\S]*?)<\/h1>/), sub = t.match(/<p class="sub">([\s\S]*?)<\/p>/);
  if (!h1) return fallback(env, url.origin);
  try {
    const png = await renderNotePng(env, url.origin, { slug, title: strip(h1[1]), sub: sub ? strip(sub[1]) : '' });
    const res = new Response(png, { headers: { 'content-type': 'image/png', 'cache-control': KEEP } });
    waitUntil(cache.put(key, res.clone()));
    return res;
  } catch (err) {
    console.log('og note render', String(err && err.stack || err));
    return fallback(env, url.origin);
  }
}
