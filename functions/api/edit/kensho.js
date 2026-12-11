/* 編者の「通読した」「校閲済みにする」（2026-12-12。決まりは claude/検証段階.md）。関所の内側。
   GET  /api/edit/kensho?page=<ページID>  → {ok, dans:{段の目印:{t:{at,h}, k:{at,h}}}}
   GET  /api/edit/kensho?all=1            → {ok, pages:{ページID:{dans}}}（入口の進み具合と、林の書き出し用。サービストークンでも読める）
   POST /api/edit/kensho {op, page, dan, h, title, path} → 操作のあとのそのページの記録
     op:'tsudoku'   通読した（赤が0の段だけ）
     op:'kousetsu'  校閲済みにする（同じ指紋で通読済み・赤が0・照合の記録がそろった段だけ）
     op:'undo'      what:'t'（通読を外す。校閲済みも外れる）か 'k'（校閲済みだけ外す）
   指紋・赤の数・照合は、公開している data/kensho_index.json と突き合わせる（直した段は指紋が変わり、記録が効かなくなる）。
   上げるのは人（編者）だけ。下げる（記録が効かなくなる）のは指紋で自動。
   KV の形：キー v:<ページID> → {page, title, path, updated, dans:{段:{t:{at,h}, k:{at,h}}}, hist:[{dan, op, at, h}]（新しい順に300まで）} */
import { json, who, sameSite, PAGE_RE, DAN_RE } from '../../../lib/arc-edge.js';

const key = page => 'v:' + page;
const now = () => new Date().toISOString();
const jstDate = () => new Date(Date.now() + 9 * 3600e3).toISOString().slice(0, 10);

async function load(env, page) { return (await env.MEMO.get(key(page), 'json')) || { dans: {}, hist: [] }; }

async function indexOf(request, env, page) {
  const u = new URL('/data/kensho_index.json', request.url);
  const r = env.ASSETS ? await env.ASSETS.fetch(u) : await fetch(u);
  if (!r.ok) return null;
  const j = await r.json();
  return (j.p || {})[page] || null;
}

export async function onRequestGet({ request, env }) {
  const w = await who(request, env);
  if (!w) return json({ ok: false, err: 'login' }, 401);
  const q = new URL(request.url).searchParams;
  if (q.get('all')) {
    const pages = {};
    let cursor;
    do {
      const l = await env.MEMO.list({ prefix: 'v:', cursor });
      for (const k of l.keys) {
        const rec = await env.MEMO.get(k.name, 'json');
        if (rec && rec.dans && Object.keys(rec.dans).length) pages[k.name.slice(2)] = { dans: rec.dans };
      }
      cursor = l.list_complete ? null : l.cursor;
    } while (cursor);
    return json({ ok: true, at: now(), pages });
  }
  if (w.kind !== 'editor') return json({ ok: false, err: 'login' }, 401);
  const page = q.get('page') || '';
  if (!PAGE_RE.test(page)) return json({ ok: false, err: 'page' }, 400);
  return json({ ok: true, dans: (await load(env, page)).dans });
}

export async function onRequestPost({ request, env }) {
  const w = await who(request, env);
  if (!w || w.kind !== 'editor') return json({ ok: false, err: 'login' }, 401);
  if (!sameSite(request)) return json({ ok: false, err: 'origin' }, 403);
  let b;
  try { b = await request.json(); } catch (e) { return json({ ok: false, err: 'json' }, 400); }
  const page = String(b.page || ''), dan = String(b.dan || '');
  if (!PAGE_RE.test(page)) return json({ ok: false, err: 'page' }, 400);
  if (!DAN_RE.test(dan)) return json({ ok: false, err: 'dan' }, 400);
  const rec = await load(env, page);
  if (typeof b.title === 'string' && b.title.trim()) rec.title = b.title.trim().slice(0, 80);
  if (typeof b.path === 'string' && /^\/[A-Za-z0-9\/._-]{0,120}$/.test(b.path)) rec.path = b.path;
  const cur = rec.dans[dan] || {};

  if (b.op === 'undo') {
    if (b.what === 't') { delete cur.t; delete cur.k; }
    else if (b.what === 'k') delete cur.k;
    else return json({ ok: false, err: 'what' }, 400);
  } else if (b.op === 'tsudoku' || b.op === 'kousetsu') {
    const idx = await indexOf(request, env, page);
    const d = idx && idx.d.find(x => x[0] === dan);
    if (!d) return json({ ok: false, err: 'この段が校閲の索引にありません（公開の前のページかもしれません）' }, 409);
    const [, fp, red, shogo] = d;
    if (b.h !== fp) return json({ ok: false, err: 'この段は直されています。ページを開き直してください' }, 409);
    if (red) return json({ ok: false, err: '確かめ待ちが ' + red + ' か所残っています' }, 409);
    if (b.op === 'tsudoku') {
      cur.t = { at: jstDate(), h: fp };
      if (cur.k && cur.k.h !== fp) delete cur.k;
    } else {
      if (!cur.t || cur.t.h !== fp) return json({ ok: false, err: '先に「通読した」を押してください' }, 409);
      if (!shogo) return json({ ok: false, err: '照合の記録（本文の照合・書き下しの比較の判定）がまだそろっていません' }, 409);
      cur.k = { at: jstDate(), h: fp };
    }
  } else {
    return json({ ok: false, err: 'op' }, 400);
  }
  if (cur.t || cur.k) rec.dans[dan] = cur; else delete rec.dans[dan];
  rec.hist = [{ dan, op: b.op + (b.what ? ':' + b.what : ''), at: now(), h: String(b.h || '').slice(0, 16) }].concat(rec.hist || []).slice(0, 300);
  rec.page = page; rec.updated = now();
  await env.MEMO.put(key(page), JSON.stringify(rec));
  return json({ ok: true, dans: rec.dans });
}
