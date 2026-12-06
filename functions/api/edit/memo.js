/* 書く人用のメモの受け口（関所の内側）。
   GET  /api/edit/memo?page=<ページID>  → 下書きを含めた全部
   POST /api/edit/memo  {op, page, …}    → 操作のあとの全部
     op:'add'   dan, text, pub(なければ下書き)
     op:'edit'  id, text
     op:'pub'   id, pub(true＝公開／false＝下書きに戻す)
     op:'del'   id   （消したものは trash に残す。編集側で戻せる）
   直す・消すたびに、前の文は hist（5つまで）に残す。 */
import { json, who, sameSite, loadPage, savePage, PAGE_RE, DAN_RE, MAX_TEXT } from '../../../lib/arc-edge.js';

const now = () => new Date().toISOString();
const newId = () => Date.now().toString(36) + '-' + crypto.randomUUID().slice(0, 6);

export async function onRequestGet({ request, env }) {
  const w = await who(request, env);
  if (!w || w.kind !== 'editor') return json({ ok: false, err: 'login' }, 401);
  const page = new URL(request.url).searchParams.get('page') || '';
  if (!PAGE_RE.test(page)) return json({ ok: false, err: 'page' }, 400);
  const rec = await loadPage(env, page);
  return json({ ok: true, known: !!rec, memos: rec ? rec.memos : [] });
}

export async function onRequestPost({ request, env }) {
  const w = await who(request, env);
  if (!w || w.kind !== 'editor') return json({ ok: false, err: 'login' }, 401);
  if (!sameSite(request)) return json({ ok: false, err: 'origin' }, 403);
  let b;
  try { b = await request.json(); } catch (e) { return json({ ok: false, err: 'json' }, 400); }
  const page = String(b.page || '');
  if (!PAGE_RE.test(page)) return json({ ok: false, err: 'page' }, 400);
  const rec = (await loadPage(env, page)) || { memos: [], trash: [] };
  rec.trash = rec.trash || [];
  const find = () => rec.memos.find(m => m.id === b.id);
  const text = typeof b.text === 'string' ? b.text.replace(/\r\n?/g, '\n').replace(/\s+$/, '') : null;

  switch (b.op) {
    case 'add': {
      if (!DAN_RE.test(String(b.dan || ''))) return json({ ok: false, err: 'dan' }, 400);
      if (!text || !text.trim()) return json({ ok: false, err: '空のメモです' }, 400);
      if (text.length > MAX_TEXT) return json({ ok: false, err: '長すぎます' }, 400);
      const t = now();
      rec.memos.push({ id: newId(), dan: b.dan, text, pub: !!b.pub, created: t, updated: t, hist: [] });
      break;
    }
    case 'edit': {
      const m = find();
      if (!m) return json({ ok: false, err: 'メモが見つかりません' }, 404);
      if (!text || !text.trim()) return json({ ok: false, err: '空のメモです（消すときは「消す」で）' }, 400);
      if (text.length > MAX_TEXT) return json({ ok: false, err: '長すぎます' }, 400);
      if (text !== m.text) {
        m.hist = [{ text: m.text, at: m.updated }].concat(m.hist || []).slice(0, 5);
        m.text = text; m.updated = now();
      }
      break;
    }
    case 'pub': {
      const m = find();
      if (!m) return json({ ok: false, err: 'メモが見つかりません' }, 404);
      m.pub = !!b.pub;
      if (m.pub && !m.pubAt) m.pubAt = now();
      break;
    }
    case 'del': {
      const i = rec.memos.findIndex(m => m.id === b.id);
      if (i < 0) return json({ ok: false, err: 'メモが見つかりません' }, 404);
      const [m] = rec.memos.splice(i, 1);
      m.deleted = now();
      rec.trash = [m].concat(rec.trash).slice(0, 50);
      break;
    }
    default:
      return json({ ok: false, err: 'op' }, 400);
  }
  await savePage(env, page, rec);
  return json({ ok: true, known: true, memos: rec.memos });
}
