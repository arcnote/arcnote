/* 編者のしおり（2026-12-10）。関所の内側。編者だけが使い、読む人には出ない。
   段ごとに挟む。全ページぶんを一つのキーに置く（一覧を一度で読めるように）。
   GET  /api/edit/shiori               → {ok, items:[…]}（新しい順）
   POST /api/edit/shiori  {op, …}      → 操作のあとの全部
     op:'add'  page, path, title, dan, label   （同じ段にもうあれば、時刻だけ新しくする）
     op:'del'  id
   KV の形：キー b:list → {updated, items:[{id, page, path, title, dan, label, created}]} */
import { json, who, sameSite, PAGE_RE, DAN_RE } from '../../../lib/arc-edge.js';

const KEY = 'b:list';
const MAX = 2000;
const now = () => new Date().toISOString();
const newId = () => Date.now().toString(36) + '-' + crypto.randomUUID().slice(0, 6);
const str = (s, n) => (typeof s === 'string' ? s.replace(/\s+/g, ' ').trim().slice(0, n) : '');

async function load(env) { return (await env.MEMO.get(KEY, 'json')) || { items: [] }; }
const sorted = rec => rec.items.slice().sort((a, b) => (a.created < b.created ? 1 : -1));

export async function onRequestGet({ request, env }) {
  const w = await who(request, env);
  if (!w || w.kind !== 'editor') return json({ ok: false, err: 'login' }, 401);
  return json({ ok: true, items: sorted(await load(env)) });
}

export async function onRequestPost({ request, env }) {
  const w = await who(request, env);
  if (!w || w.kind !== 'editor') return json({ ok: false, err: 'login' }, 401);
  if (!sameSite(request)) return json({ ok: false, err: 'origin' }, 403);
  let b;
  try { b = await request.json(); } catch (e) { return json({ ok: false, err: 'json' }, 400); }
  const rec = await load(env);

  switch (b.op) {
    case 'add': {
      const page = String(b.page || ''), dan = String(b.dan || '');
      if (!PAGE_RE.test(page)) return json({ ok: false, err: 'page' }, 400);
      if (!DAN_RE.test(dan)) return json({ ok: false, err: 'dan' }, 400);
      const path = typeof b.path === 'string' && /^\/[A-Za-z0-9\/._-]{0,120}$/.test(b.path) ? b.path : '/' + page;
      const old = rec.items.find(x => x.page === page && x.dan === dan);
      if (old) { old.created = now(); old.label = str(b.label, 80) || old.label; old.title = str(b.title, 80) || old.title; break; }
      if (rec.items.length >= MAX) return json({ ok: false, err: 'しおりが多すぎます' }, 400);
      rec.items.push({ id: newId(), page, path, title: str(b.title, 80), dan, label: str(b.label, 80), created: now() });
      break;
    }
    case 'del': {
      const i = rec.items.findIndex(x => x.id === b.id);
      if (i < 0) return json({ ok: false, err: 'しおりが見つかりません' }, 404);
      rec.items.splice(i, 1);
      break;
    }
    default:
      return json({ ok: false, err: 'op' }, 400);
  }
  rec.updated = now();
  await env.MEMO.put(KEY, JSON.stringify(rec));
  return json({ ok: true, items: sorted(rec) });
}
