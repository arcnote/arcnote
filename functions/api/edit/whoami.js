/* ログインしているかを返す。GET /api/edit/whoami（関所の内側） */
import { json, who } from '../../../lib/arc-edge.js';

export async function onRequestGet({ request, env }) {
  const w = await who(request, env);
  if (!w || w.kind !== 'editor') return json({ ok: false, err: 'login' }, 401);
  return json({ ok: true, email: w.email });
}
