/* 置き換え指示を確認表の受け口（Apps Script）へ取り次ぐ（関所の内側）。POST /api/edit/okikae
   受け口の合言葉（GAS_KEY）はここで足す。ブラウザには合言葉を置かない。 */
import { json, who, sameSite } from '../../../lib/arc-edge.js';

export async function onRequestPost({ request, env }) {
  const w = await who(request, env);
  if (!w || w.kind !== 'editor') return json({ ok: false, err: 'login' }, 401);
  if (!sameSite(request)) return json({ ok: false, err: 'origin' }, 403);
  if (!env.GAS_URL || !env.GAS_KEY) return json({ ok: false, err: '受け口の設定がありません（GAS_URL・GAS_KEY）' }, 500);
  let b;
  try { b = await request.json(); } catch (e) { return json({ ok: false, err: 'json' }, 400); }
  if (!b || typeof b !== 'object') return json({ ok: false, err: 'json' }, 400);
  b.key = env.GAS_KEY;
  try {
    /* text/plain のまま送る（Apps Script はリダイレクトの先で返事を出す。fetch はそれをたどる） */
    const r = await fetch(env.GAS_URL, { method: 'POST', body: JSON.stringify(b), redirect: 'follow',
      headers: { 'content-type': 'text/plain;charset=utf-8' } });
    const t = await r.text();
    let j; try { j = JSON.parse(t); } catch (e) { return json({ ok: false, err: '受け口の返事が変です' }, 502); }
    return json(j);
  } catch (e) {
    return json({ ok: false, err: '受け口につながりません' }, 502);
  }
}
