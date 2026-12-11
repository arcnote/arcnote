/* 共有の画像を描く（2026-12-11）。satori で SVG にして、resvg で PNG にする。
   見た目は og.png に合わせる（生成りの地・紺の字・金の線・右の細い曲線）。1200×675。
   部品：lib/og/vendor.mjs（satori・yoga-wasm-web・resvg-wasm をまとめたもの）、yoga.wasm・resvg.wasm、
   フォント lib/og/serif-r.otf・serif-b.otf（tools/og_font.py が使う字だけに絞ったもの）、ロゴ logo-mark.png。 */
import { satori, initSatoriYoga, initYoga, initResvg, Resvg } from './vendor.mjs';
import yogaWasm from './yoga.wasm';
import resvgWasm from './resvg.wasm';
import { SITE, excerpt } from './share.js';

const W = 1200, H = 675;
const NAVY = '#1d2b45', GOLD = '#8a6a3a', LINE = '#b08a4e', BG = '#f6f1e7';

let ready = null, assets = null;

function curveSvg() {
  const ps = [];
  for (let k = 0; k < 14; k++) {
    const pts = [];
    for (let i = 0; i <= 675; i += 15) {
      const t = i / 675;
      const x = 300 - 60 * k / 13 - 170 * Math.sin(Math.PI * (t * 1.15 + 0.15 + k * 0.025)) * (0.6 + 0.4 * k / 13) + 60;
      pts.push(x.toFixed(1) + ',' + i);
    }
    ps.push('<polyline points="' + pts.join(' ') + '" fill="none" stroke="#c9b48e" stroke-opacity="0.45" stroke-width="1.2"/>');
  }
  return 'data:image/svg+xml;base64,' + btoa('<svg xmlns="http://www.w3.org/2000/svg" width="340" height="675">' + ps.join('') + '</svg>');
}

function b64(buf) {
  let s = ''; const u = new Uint8Array(buf);
  for (let i = 0; i < u.length; i += 0x8000) s += String.fromCharCode.apply(null, u.subarray(i, i + 0x8000));
  return btoa(s);
}

async function setup(env, origin) {
  if (!ready) ready = Promise.all([initYoga(yogaWasm).then(initSatoriYoga), initResvg(resvgWasm)]).catch(e => { ready = null; throw e; });
  await ready;
  if (!assets) {
    const get = async p => {
      const r = await env.ASSETS.fetch(new Request(origin + p));
      if (!r.ok) throw new Error('asset ' + p + ' ' + r.status);
      return r.arrayBuffer();
    };
    const [R, B, logo] = await Promise.all([get('/lib/og/serif-r.otf'), get('/lib/og/serif-b.otf'), get('/logo-mark.png')]);
    assets = { R, B, logo: 'data:image/png;base64,' + b64(logo), curve: curveSvg() };
  }
  return assets;
}

const h = (type, style, children) => ({ type, props: { style, children } });
const cut = (s, n) => (s.length > n ? s.slice(0, n) + '…' : s);

/* 2026-12-11 夕：Facebook のスマホは横長の画像の真ん中を正方形に切って出すので、
   文字は真ん中の幅 SAFE（正方形 675 の内側）に中央揃えで置く。曲線は左右の飾り（切れてもよい）。 */
const SAFE = 600;

function frame(a, children) {
  return h('div', { width: W, height: H, display: 'flex', background: BG, fontFamily: 'S', position: 'relative', justifyContent: 'center' }, [
    { type: 'img', props: { src: a.curve, width: 340, height: 675, style: { position: 'absolute', right: -40, top: 0 } } },
    { type: 'img', props: { src: a.curve, width: 340, height: 675, style: { position: 'absolute', left: -40, top: 0, transform: 'scaleX(-1)' } } },
    h('div', { display: 'flex', flexDirection: 'column', alignItems: 'center', width: SAFE, height: H, padding: '50px 0 44px' }, [
      h('div', { display: 'flex', alignItems: 'center', fontSize: 24, color: NAVY }, [
        { type: 'img', props: { src: a.logo, width: 46, height: 28, style: { marginRight: 12 } } }, SITE]),
      ...children,
    ]),
  ]);
}

const center = { display: 'flex', justifyContent: 'center', textAlign: 'center', width: SAFE };

function card(e, t, a) {
  const x = excerpt(e, t);
  const book = cut((e.book || '').replace(/（[^）]*）?$/, ''), 26);  // 巻の中身の書き出し（…）は外す
  const bookSize = book.length > 15 ? 32 : 40;
  const body = x.lines
    ? h('div', { display: 'flex', flexDirection: 'column', fontSize: 38, lineHeight: 1.55, color: NAVY, width: 500 },
        x.lines.map((l, i) => h('div', { display: 'flex', paddingLeft: i % 2 ? 76 : 0, whiteSpace: 'nowrap' }, l)))
    : h('div', { display: 'flex', fontSize: 38, lineHeight: 1.65, color: NAVY, width: SAFE, textAlign: 'center', justifyContent: 'center' }, x.text || '');
  return frame(a, [
    h('div', { display: 'flex', flexDirection: 'column', alignItems: 'center', marginTop: 34 }, [
      h('div', { ...center, fontSize: bookSize, fontWeight: 700, color: NAVY, lineHeight: 1.3 }, book),
      h('div', { ...center, fontSize: 26, color: GOLD, marginTop: 8 }, cut(e.label || '', 22)),
    ]),
    h('div', { display: 'flex', width: 72, height: 2, background: LINE, margin: '24px 0 22px' }, ''),
    h('div', { display: 'flex', flexGrow: 1, width: SAFE, justifyContent: 'center', overflow: 'hidden' }, [body]),
    h('div', { ...center, fontSize: 20, color: '#9a7a4a' }, 'arcnote.org' + (e.url || '')),
  ]);
}

/* 学習ノートの画像：サイト名・「学習ノート」・題（大きく）・副題・住所（2026-12-11） */
function noteCard(n, a) {
  const title = cut(n.title || '', 40);
  const size = title.length > 22 ? 42 : title.length > 10 ? 50 : 60;
  return frame(a, [
    h('div', { display: 'flex', flexDirection: 'column', alignItems: 'center', flexGrow: 1, justifyContent: 'center', width: SAFE }, [
      h('div', { ...center, fontSize: 28, color: GOLD, marginBottom: 18 }, '学習ノート'),
      h('div', { ...center, fontSize: size, fontWeight: 700, color: NAVY, lineHeight: 1.35 }, title),
      h('div', { display: 'flex', width: 72, height: 2, background: LINE, margin: '28px 0 24px' }, ''),
      h('div', { ...center, fontSize: 30, color: NAVY, lineHeight: 1.6 }, cut(n.sub || '', 60)),
    ]),
    h('div', { ...center, fontSize: 20, color: '#9a7a4a' }, 'arcnote.org/notes/' + n.slug),
  ]);
}

export async function renderNotePng(env, origin, n) {
  const a = await setup(env, origin);
  const svg = await satori(noteCard(n, a), {
    width: W, height: H,
    fonts: [{ name: 'S', data: a.R, weight: 400, style: 'normal' }, { name: 'S', data: a.B, weight: 700, style: 'normal' }],
  });
  return new Resvg(svg).render().asPng();
}

export async function renderPng(env, origin, e, t) {
  const a = await setup(env, origin);
  const svg = await satori(card(e, t, a), {
    width: W, height: H,
    fonts: [{ name: 'S', data: a.R, weight: 400, style: 'normal' }, { name: 'S', data: a.B, weight: 700, style: 'normal' }],
  });
  return new Resvg(svg).render().asPng();
}
