/* 読む人用：そのページの公開済みのメモだけを返す（下書きは返さない）。GET /api/memo?page=<ページID>
   known：このページのメモを KV で扱っているか。true のとき、ページはこの一覧をメモ欄の正とする。 */
import { json, loadPage, publicView, PAGE_RE } from '../../lib/arc-edge.js';

export async function onRequestGet({ request, env }) {
  const page = new URL(request.url).searchParams.get('page') || '';
  if (!PAGE_RE.test(page)) return json({ ok: false, err: 'page' }, 400);
  if (!env.MEMO) return json({ ok: true, known: false, memos: [] });
  const rec = await loadPage(env, page);
  const memos = rec ? rec.memos.filter(m => m.pub).map(publicView) : [];
  return json({ ok: true, known: !!rec, memos }, 200, { 'cache-control': 'public, max-age=30' });
}
