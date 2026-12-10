/* 共有の住所：GET /s/<ページID>/<段の目印>?t=<選んだ語句>（2026-12-11。作りは lib/og/share.js）
   SNS には段ごとの題・抜き出し・画像の印を返し、人はそのまま元のページの段へ送る。
   段ごとの画像を出すのは、Cloudflare の変数 OG_DYNAMIC が 1 のときだけ（Workers の無料プランでは描く時間の上限に掛かるため）。
   それ以外は共通の og.png を印にする。 */
import { loadEntry, description, version, esc, SITE } from '../../lib/og/share.js';

export async function onRequestGet({ request, env, params }) {
  const url = new URL(request.url);
  const seg = [].concat(params.path || []);
  const e = seg.length === 2 ? await loadEntry(env, url.origin, seg[0], seg[1]) : null;
  if (!e) return Response.redirect(url.origin + '/', 302);
  const dest = url.origin + e.url + (e.found ? '#' + e.anchor : '');
  if (!e.found) return Response.redirect(dest, 302);
  const t = url.searchParams.get('t') || '';
  const title = e.book + '　' + e.label;
  let img = url.origin + '/og.png';
  if (env.OG_DYNAMIC === '1') {
    const q = new URLSearchParams();
    if (t) q.set('t', t.slice(0, 200));
    q.set('v', await version(e, t));
    img = url.origin + '/og/' + e.pid + '/' + e.anchor + '.png?' + q.toString();
  }
  const share = url.origin + '/s/' + e.pid + '/' + e.anchor + (t ? '?t=' + encodeURIComponent(t.slice(0, 200)) : '');
  const desc = description(e, t);
  const html = `<!DOCTYPE html>
<html lang="ja"><head><meta charset="utf-8">
<title>${esc(title)}｜${SITE}</title>
<meta name="robots" content="noindex">
<meta name="description" content="${esc(desc)}">
<link rel="canonical" href="${esc(url.origin + e.url)}">
<meta property="og:type" content="article">
<meta property="og:site_name" content="${SITE}">
<meta property="og:title" content="${esc(title)}">
<meta property="og:description" content="${esc(desc)}">
<meta property="og:url" content="${esc(share)}">
<meta property="og:image" content="${esc(img)}">
<meta property="og:image:width" content="1200">
<meta property="og:image:height" content="675">
<meta property="og:locale" content="ja_JP">
<meta name="twitter:card" content="summary_large_image">
<meta http-equiv="refresh" content="0;url=${esc(dest)}">
<script>location.replace(${JSON.stringify(dest).replace(/</g, '\\u003c')})</script>
</head><body><p><a href="${esc(dest)}">${esc(title)}</a></p></body></html>
`;
  return new Response(html, { headers: { 'content-type': 'text/html; charset=utf-8', 'cache-control': 'public, max-age=300', 'x-robots-tag': 'noindex' } });
}
