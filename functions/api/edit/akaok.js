/* 編者の「このままでOK」（2026-12-12。決まりは claude/検証段階.md「赤字」）。関所の内側。
   赤字（注の赤字・教行信証の [?]・報告確認中）を、直さずにこのままとする印。読む人には出ない。
   ページの赤字は、公開のときに林が tools/akaok_apply.py で data に当てて外す（注には何も残さない。慈海さん）。
   GET  /api/edit/akaok?page=<ページID>  → {ok, items:[…]}
   GET  /api/edit/akaok?all=1            → {ok, pages:{ページID:[…]}}（林の書き出し用。サービストークンでも読める）
   POST /api/edit/akaok {op, page, …}    → 操作のあとのそのページの印
     op:'add'  item:{dan, kind, k, n, cnt, w}
        kind 'dq'：注の赤字。k は注の番号（1から）
        kind 'q' ：教行信証の訓点の [?]。n はその段の本文の [?] の何番目か（0から）、cnt はそのときの [?] の数
        kind 'rp'：報告確認中の段（誤りではなかった）
     op:'del'  id
   KV の形：キー a:<ページID> → {page, title, path, updated, items:[{id, dan, kind, k, n, cnt, w, at}]} */
import { json, who, sameSite, PAGE_RE, DAN_RE } from '../../../lib/arc-edge.js';

const key = page => 'a:' + page;
const now = () => new Date().toISOString();
const newId = () => Date.now().toString(36) + '-' + crypto.randomUUID().slice(0, 6);
const KINDS = ['dq', 'q', 'rp'];
const int = (v, lo, hi) => { const n = parseInt(v, 10); return Number.isFinite(n) && n >= lo && n <= hi ? n : null; };

async function load(env, page) { return (await env.MEMO.get(key(page), 'json')) || { items: [] }; }

export async function onRequestGet({ request, env }) {
  const w = await who(request, env);
  if (!w) return json({ ok: false, err: 'login' }, 401);
  const q = new URL(request.url).searchParams;
  if (q.get('all')) {
    const pages = {};
    let cursor;
    do {
      const l = await env.MEMO.list({ prefix: 'a:', cursor });
      for (const k of l.keys) {
        const rec = await env.MEMO.get(k.name, 'json');
        if (rec && rec.items && rec.items.length) pages[k.name.slice(2)] = rec.items;
      }
      cursor = l.list_complete ? null : l.cursor;
    } while (cursor);
    return json({ ok: true, at: now(), pages });
  }
  if (w.kind !== 'editor') return json({ ok: false, err: 'login' }, 401);
  const page = q.get('page') || '';
  if (!PAGE_RE.test(page)) return json({ ok: false, err: 'page' }, 400);
  return json({ ok: true, items: (await load(env, page)).items });
}

export async function onRequestPost({ request, env }) {
  const w = await who(request, env);
  if (!w || w.kind !== 'editor') return json({ ok: false, err: 'login' }, 401);
  if (!sameSite(request)) return json({ ok: false, err: 'origin' }, 403);
  let b;
  try { b = await request.json(); } catch (e) { return json({ ok: false, err: 'json' }, 400); }
  const page = String(b.page || '');
  if (!PAGE_RE.test(page)) return json({ ok: false, err: 'page' }, 400);
  const rec = await load(env, page);
  if (typeof b.title === 'string' && b.title.trim()) rec.title = b.title.trim().slice(0, 80);
  if (typeof b.path === 'string' && /^\/[A-Za-z0-9\/._-]{0,120}$/.test(b.path)) rec.path = b.path;

  if (b.op === 'add') {
    const it = b.item || {};
    const dan = String(it.dan || ''), kind = String(it.kind || '');
    if (!DAN_RE.test(dan)) return json({ ok: false, err: 'dan' }, 400);
    if (!KINDS.includes(kind)) return json({ ok: false, err: 'kind' }, 400);
    const x = { id: newId(), dan, kind, at: now() };
    if (kind === 'dq') { x.k = int(it.k, 1, 999); if (x.k === null) return json({ ok: false, err: 'k' }, 400); }
    if (kind === 'q') {
      x.n = int(it.n, 0, 9999); x.cnt = int(it.cnt, 1, 9999);
      if (x.n === null || x.cnt === null || x.n >= x.cnt) return json({ ok: false, err: 'n' }, 400);
    }
    x.w = typeof it.w === 'string' ? it.w.slice(0, 40) : '';
    const same = rec.items.find(y => y.dan === dan && y.kind === kind && y.k === x.k && y.n === x.n && y.cnt === x.cnt);
    if (!same) {
      if (rec.items.length >= 3000) return json({ ok: false, err: '多すぎます' }, 400);
      rec.items.push(x);
    }
  } else if (b.op === 'del') {
    const i = rec.items.findIndex(y => y.id === b.id);
    if (i < 0) return json({ ok: false, err: '見つかりません' }, 404);
    rec.items.splice(i, 1);
  } else {
    return json({ ok: false, err: 'op' }, 400);
  }
  rec.page = page; rec.updated = now();
  if (rec.items.length) await env.MEMO.put(key(page), JSON.stringify(rec)); else await env.MEMO.delete(key(page));
  return json({ ok: true, items: rec.items });
}
