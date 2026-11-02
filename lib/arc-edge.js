/* 編者モードの受け口の共通部品（2026-11-02）。functions/api/ の各ファイルが読み込む。
   ここには秘密を書かない（合言葉・鍵は Cloudflare の Pages の設定〈環境変数〉にだけ置く）。

   使う環境変数（Pages の設定 → 変数とシークレット）：
     MEMO          KV の結びつけ（Bindings → KV namespace）。メモの保存場所
     TEAM_DOMAIN   Cloudflare Access のチームの URL（例 https://arcnote.cloudflareaccess.com）
     ACCESS_AUD    Access のアプリの「Application Audience (AUD) Tag」
     EDITOR_EMAIL  書いてよい人のメールアドレス（（編者のメールアドレス））
     EXPORT_CLIENT_ID  林の書き出し用のサービストークンの Client ID（読み出しだけ許す）
     GAS_URL       確認表の受け口（Apps Script）の URL
     GAS_KEY       受け口の合言葉（シークレット）

   守り方：
   - arcnote.org/api/edit/* と /edit には Cloudflare Access（Google ログイン）の関所を置く。
   - そのうえで、ここでも Access の署名つきの印（Cf-Access-Jwt-Assertion）を自分で確かめる。
     関所は arcnote.org にしか掛からず、arcnote.pages.dev からは素通りで来られるため。
   - 書き込みは X-Arc: 1 の見出しと、同じサイトからの送信（Origin）だけ受ける（よそのページからの送りつけよけ）。 */

export const json = (o, status = 200, extra = {}) => new Response(JSON.stringify(o), {
  status,
  headers: Object.assign({
    'content-type': 'application/json; charset=utf-8',
    'cache-control': 'no-store',
    'x-robots-tag': 'noindex, nofollow, noarchive',
  }, extra),
});

const b64u = s => {
  s = s.replace(/-/g, '+').replace(/_/g, '/');
  while (s.length % 4) s += '=';
  const bin = atob(s), u = new Uint8Array(bin.length);
  for (let i = 0; i < bin.length; i++) u[i] = bin.charCodeAt(i);
  return u;
};
const dec = u => JSON.parse(new TextDecoder().decode(u));

let certCache = { at: 0, url: '', keys: [] };
async function certs(team, force) {
  const url = team.replace(/\/+$/, '') + '/cdn-cgi/access/certs';
  if (!force && certCache.url === url && Date.now() - certCache.at < 3600e3) return certCache.keys;
  const r = await fetch(url);
  if (!r.ok) throw new Error('certs ' + r.status);
  const j = await r.json();
  certCache = { at: Date.now(), url, keys: j.keys || [] };
  return certCache.keys;
}

/* Access の印を確かめる。通れば {kind:'editor', email} か {kind:'service', id}、だめなら null */
export async function who(request, env) {
  const tok = request.headers.get('cf-access-jwt-assertion');
  if (!tok || !env.TEAM_DOMAIN || !env.ACCESS_AUD) return null;
  const parts = tok.split('.');
  if (parts.length !== 3) return null;
  let head, pay;
  try { head = dec(b64u(parts[0])); pay = dec(b64u(parts[1])); } catch (e) { return null; }
  if (head.alg !== 'RS256') return null;
  let keys = await certs(env.TEAM_DOMAIN);
  let jwk = keys.find(k => k.kid === head.kid);
  if (!jwk) { keys = await certs(env.TEAM_DOMAIN, true); jwk = keys.find(k => k.kid === head.kid); }
  if (!jwk) return null;
  const key = await crypto.subtle.importKey('jwk', jwk, { name: 'RSASSA-PKCS1-v1_5', hash: 'SHA-256' }, false, ['verify']);
  const ok = await crypto.subtle.verify('RSASSA-PKCS1-v1_5', key, b64u(parts[2]),
    new TextEncoder().encode(parts[0] + '.' + parts[1]));
  if (!ok) return null;
  const now = Math.floor(Date.now() / 1000);
  const aud = Array.isArray(pay.aud) ? pay.aud : [pay.aud];
  if (!aud.includes(env.ACCESS_AUD)) return null;
  if (pay.iss !== env.TEAM_DOMAIN.replace(/\/+$/, '')) return null;
  if (!pay.exp || pay.exp < now - 30) return null;
  if (pay.nbf && pay.nbf > now + 30) return null;
  if (pay.email) {
    if (env.EDITOR_EMAIL && pay.email.toLowerCase() === env.EDITOR_EMAIL.toLowerCase()) return { kind: 'editor', email: pay.email };
    return null;
  }
  if (pay.common_name && env.EXPORT_CLIENT_ID && pay.common_name === env.EXPORT_CLIENT_ID) return { kind: 'service', id: pay.common_name };
  return null;
}

/* 書き込みの送りつけよけ */
export function sameSite(request) {
  if (request.headers.get('x-arc') !== '1') return false;
  const o = request.headers.get('origin');
  if (o && o !== new URL(request.url).origin) return false;
  return true;
}

export const PAGE_RE = /^[a-z0-9][a-z0-9-]{0,79}$/;
export const DAN_RE = /^[A-Za-z0-9][A-Za-z0-9_-]{0,79}$/;
export const MAX_TEXT = 20000;

/* KV の形：キー p:<ページID> → {page, memos:[{id, dan, text, pub, created, updated, hist:[…]}], trash:[…]} */
export async function loadPage(env, page) {
  const v = await env.MEMO.get('p:' + page, 'json');
  return v || null;
}
export async function savePage(env, page, rec) {
  rec.page = page;
  rec.updated = new Date().toISOString();
  await env.MEMO.put('p:' + page, JSON.stringify(rec));
}
export const publicView = m => ({ id: m.id, dan: m.dan, text: m.text, created: m.created, updated: m.updated });
