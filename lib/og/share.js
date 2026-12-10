/* 段ごとの共有（2026-12-11）。functions/s（共有の住所）と functions/og（共有の画像）が使う。
   共有の住所：/s/<ページID>/<段の目印>?t=<選んだ語句>
     SNS には段ごとの題と画像の印を返し、人はそのまま元の段へ送る。
   共有の画像：/og/<ページID>/<段の目印>.png?t=…&v=…（v は中身が変わったら変わる印。画像を取っておくときの鍵）
   段の引き方：data/share/<ページID>.json（tools/share_index.py が build のときに作る）。
   語句（t）は、その段の書き下しにあるときだけ使う（arcnote.org の名で好きな文を画像にされないように）。 */
import { PAGE_RE, DAN_RE } from '../arc-edge.js';

export const SITE = '浄土真宗聖教ノート';
const WASAN = /^(jodowasan|kosowasan|shozomatsuwasan)$/;
const MAX_T = 200;   // 受け付ける語句の長さ
const LEN = 52;      // 画像に出す書き下しの字数のめやす
const RENDER = 'r2';  // 画像の描き方を変えたら上げる（取っておいた画像を使わなくなる）

export async function loadEntry(env, origin, pid, anchor) {
  if (!PAGE_RE.test(pid || '') || !DAN_RE.test(anchor || '')) return null;
  const r = await env.ASSETS.fetch(new Request(origin + '/data/share/' + pid + '.json'));
  if (!r.ok) return null;
  let page;
  try { page = await r.json(); } catch (_) { return null; }
  const d = page.d && page.d[anchor];
  return { pid, anchor, book: page.t, url: page.u, label: d ? d[0] : '', yomi: d ? d[1] : '', found: !!d };
}

const squash = s => (s || '').replace(/[\s　]+/g, '');

/* 画像に出す文。{ lines: [..] }（和讃の四句）か { text } */
export function excerpt(e, t) {
  const y = (e.yomi || '').replace(/\n+/g, '　');
  t = (t || '').slice(0, MAX_T).trim();
  if (t) {
    const yy = squash(y), tt = squash(t);
    const i = tt.length >= 2 ? yy.indexOf(tt) : -1;
    if (i >= 0) {
      let s = tt.length > LEN ? tt.slice(0, LEN) + '…' : tt;
      if (i > 0) s = '…' + s;
      if (tt.length <= LEN && i + tt.length < yy.length) s += '…';
      return { text: s, picked: true };
    }
  }
  if (WASAN.test(e.pid) && !/-b\d/.test(e.anchor)) {
    const ls = y.split(/　+/).filter(Boolean);
    if (ls.length === 4) return { lines: ls };
  }
  return { text: y.length > LEN ? y.slice(0, LEN) + '…' : y };
}

export function description(e, t) {
  const x = excerpt(e, t);
  return x.lines ? x.lines.join('　') : x.text;
}

/* 中身が変わったら変わる短い印（画像の住所に付ける） */
export async function version(e, t) {
  const x = excerpt(e, t);
  const s = [e.book, e.label, x.lines ? x.lines.join('|') : x.text, RENDER].join('\n');
  const h = await crypto.subtle.digest('SHA-1', new TextEncoder().encode(s));
  return [...new Uint8Array(h).slice(0, 5)].map(b => b.toString(16).padStart(2, '0')).join('');
}

export const esc = s => String(s).replace(/[&<>"']/g, c => ({ '&': '&amp;', '<': '&lt;', '>': '&gt;', '"': '&quot;', "'": '&#39;' }[c]));
