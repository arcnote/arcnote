/* AI の書き出し用（関所の内側）。公開済みのメモを全ページぶん返す。GET /api/edit/export
   サービストークン（読み出し専用）か編者のログインで通す。書き込みの受け口はサービストークンでは通らない。
   林はこれで受け取ったメモを site\data の memo 欄に書き写して commit する（GitHub に素のテキストで残すため）。 */
import { json, who, publicView } from '../../../lib/arc-edge.js';

export async function onRequestGet({ request, env }) {
  const w = await who(request, env);
  if (!w) return json({ ok: false, err: 'login' }, 401);
  const pages = {};
  let cursor;
  do {
    const l = await env.MEMO.list({ prefix: 'p:', cursor });
    for (const k of l.keys) {
      const rec = await env.MEMO.get(k.name, 'json');
      if (rec) pages[k.name.slice(2)] = rec.memos.filter(m => m.pub).map(publicView);
    }
    cursor = l.list_complete ? null : l.cursor;
  } while (cursor);
  return json({ ok: true, at: new Date().toISOString(), pages });
}
