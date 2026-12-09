/* 編者のマーカー（2026-12-10）。関所の内側。編者だけが使い、読む人には出ない。
   GET  /api/edit/mark?page=<ページID>  → そのページの印
   GET  /api/edit/mark?all=1           → 全ページの印（入口の一覧用。{pages:{ページID:{title, path, marks}}}）
   POST /api/edit/mark  {op, page, title, path, …}  → 操作のあとのそのページの印
     title・path はページの題と道（一覧に出すため。来たら上書き）
     op:'add'    mark:{dan, layer, text, pre, post, start, color}
     op:'color'  id, color
     op:'del'    id
   KV の形：キー h:<ページID> → {page, title, path, updated, marks:[{id, dan, layer, text, pre, post, start, color, created, updated}]}
   印は「段・層・引いた文字・前後の文字・位置」で持つ。本文を直して位置がずれても、ページの側で引いた文字を探し直す。 */
import { json, who, sameSite, PAGE_RE, DAN_RE } from '../../../lib/arc-edge.js';

const COLORS = ['y', 'g', 'b', 'p'];          /* 黄・緑・青・桃 */
const LAYER_RE = /^L[a-z]:\d{1,2}$/;          /* 層の class と、同じ class の中での順番 */
const MAX_MARK_TEXT = 2000;
const MAX_CTX = 40;
const MAX_PER_PAGE = 5000;

const now = () => new Date().toISOString();
const newId = () => Date.now().toString(36) + '-' + crypto.randomUUID().slice(0, 6);
const key = page => 'h:' + page;

async function load(env, page) {
  return (await env.MEMO.get(key(page), 'json')) || { marks: [] };
}
async function save(env, page, rec) {
  rec.page = page;
  rec.updated = now();
  if (rec.marks.length) await env.MEMO.put(key(page), JSON.stringify(rec));
  else await env.MEMO.delete(key(page));
}

export async function onRequestGet({ request, env }) {
  const w = await who(request, env);
  if (!w || w.kind !== 'editor') return json({ ok: false, err: 'login' }, 401);
  const q = new URL(request.url).searchParams;
  if (q.get('all')) {
    const pages = {};
    let cursor;
    do {
      const l = await env.MEMO.list({ prefix: 'h:', cursor });
      for (const k of l.keys) {
        const rec = await env.MEMO.get(k.name, 'json');
        if (rec && rec.marks && rec.marks.length) pages[k.name.slice(2)] = { title: rec.title || '', path: rec.path || '', marks: rec.marks };
      }
      cursor = l.list_complete ? null : l.cursor;
    } while (cursor);
    return json({ ok: true, pages });
  }
  const page = q.get('page') || '';
  if (!PAGE_RE.test(page)) return json({ ok: false, err: 'page' }, 400);
  const rec = await load(env, page);
  return json({ ok: true, marks: rec.marks });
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
  const find = () => rec.marks.find(m => m.id === b.id);
  const okColor = c => COLORS.includes(c);

  switch (b.op) {
    case 'add': {
      const m = b.mark || {};
      const dan = String(m.dan || ''), layer = String(m.layer || '');
      const text = typeof m.text === 'string' ? m.text : '';
      if (!DAN_RE.test(dan)) return json({ ok: false, err: 'dan' }, 400);
      if (!LAYER_RE.test(layer)) return json({ ok: false, err: 'layer' }, 400);
      if (!text.trim()) return json({ ok: false, err: '空の印です' }, 400);
      if (text.length > MAX_MARK_TEXT) return json({ ok: false, err: '長すぎます（2000字まで）' }, 400);
      if (rec.marks.length >= MAX_PER_PAGE) return json({ ok: false, err: 'このページの印が多すぎます' }, 400);
      const t = now();
      const mk = {
        id: newId(), dan, layer, text,
        pre: String(m.pre || '').slice(-MAX_CTX), post: String(m.post || '').slice(0, MAX_CTX),
        start: Math.max(0, Math.min(1e7, parseInt(m.start, 10) || 0)),
        color: okColor(m.color) ? m.color : 'y', created: t, updated: t,
      };
      rec.marks.push(mk);
      break;
    }
    case 'color': {
      const m = find();
      if (!m) return json({ ok: false, err: '印が見つかりません' }, 404);
      if (!okColor(b.color)) return json({ ok: false, err: 'color' }, 400);
      m.color = b.color; m.updated = now();
      break;
    }
    case 'del': {
      const i = rec.marks.findIndex(m => m.id === b.id);
      if (i < 0) return json({ ok: false, err: '印が見つかりません' }, 404);
      rec.marks.splice(i, 1);
      break;
    }
    default:
      return json({ ok: false, err: 'op' }, 400);
  }
  await save(env, page, rec);
  return json({ ok: true, marks: rec.marks });
}
