<!doctype html>
<html lang="ja">
<head>
<meta charset="utf-8">
<meta name="robots" content="noindex,nofollow,noarchive">
<meta name="viewport" content="width=device-width,initial-scale=1,viewport-fit=cover">
<title>仏説観無量寿経</title>
<link rel="preconnect" href="https://fonts.googleapis.com">
<link rel="preconnect" href="https://fonts.gstatic.com" crossorigin>
<link rel="stylesheet" href="https://fonts.googleapis.com/css2?family=Zen+Old+Mincho:wght@400;700&family=Zen+Kaku+Gothic+New:wght@400;500&display=swap">
<style>
/* Layout: 白地のノート。一段組・本文幅およそ40字。段は細い罫で区切り、層は小さな見出しで示す */
:root{
  --paper:#ffffff; --ink:#1c1c1c; --muted:#6f6f6f; --rule:#e7e7e7; --accent:#284a8a; --mark:#9c3d27; --soft:#f6f6f4;
  --f-text:"Zen Old Mincho","Hiragino Mincho ProN","Yu Mincho",serif;
  --f-ui:"Zen Kaku Gothic New","Hiragino Sans","Yu Gothic",system-ui,sans-serif;
}
@media (prefers-color-scheme: dark){:root:not([data-theme="light"]){--paper:#161616;--ink:#e9e9e6;--muted:#a3a39f;--rule:#2e2e2c;--accent:#9db4ea;--mark:#e3907a;--soft:#1f1f1e;color-scheme:dark}}
:root[data-theme="dark"]{--paper:#161616;--ink:#e9e9e6;--muted:#a3a39f;--rule:#2e2e2c;--accent:#9db4ea;--mark:#e3907a;--soft:#1f1f1e;color-scheme:dark}
*{box-sizing:border-box}
body{background:var(--paper);color:var(--ink);font-family:var(--f-ui);font-size:15px;line-height:1.8;padding-inline:16px;padding-block:0 72px}
.wrap{max-width:46rem;margin:0 auto}
a{color:var(--accent)}
.site{display:flex;justify-content:space-between;align-items:baseline;padding-block:20px 14px;border-bottom:1px solid var(--rule);font-size:13px}
.site b{font-family:var(--f-text);font-size:17px;font-weight:700;letter-spacing:.06em}
.site span{color:var(--muted)}
header.sutra{padding-block:36px 20px;display:grid;gap:6px}
.crumb{font-size:12px;color:var(--muted);letter-spacing:.06em;display:flex;flex-wrap:wrap;gap:2px 6px;align-items:baseline}.crumb a{color:var(--muted);text-decoration:none}.crumb a:hover{color:var(--accent);text-decoration:underline}.crumb .sep{opacity:.6}
h1{font-family:var(--f-text);font-size:clamp(30px,6vw,40px);font-weight:700;margin:0;letter-spacing:.08em}
.by{font-family:var(--f-text);color:var(--muted);margin:0;letter-spacing:.06em}
.lead{font-size:13.5px;color:var(--muted);margin:10px 0 0;max-width:40em}
.controls{display:flex;flex-wrap:wrap;gap:10px 18px;align-items:center;padding-block:14px;border-block:1px solid var(--rule);margin-top:18px;font-size:13px;position:sticky;top:env(safe-area-inset-top,0px);background:var(--paper);z-index:2}
.seg{display:inline-flex;border:1px solid var(--rule);border-radius:4px;overflow:hidden}
.seg button{font:inherit;border:0;background:transparent;color:var(--muted);padding:4px 12px;cursor:pointer}
.seg button+button{border-left:1px solid var(--rule)}
.seg button[aria-pressed="true"]{background:var(--ink);color:var(--paper)}
.seg button:focus-visible,.chk input:focus-visible{outline:2px solid var(--accent);outline-offset:2px}
.chk{display:inline-flex;gap:5px;align-items:center;color:var(--muted);cursor:pointer}
.chk input{accent-color:var(--accent);margin:0}
nav.toc{font-size:13px;padding-block:18px;border-bottom:1px solid var(--rule)}
nav.toc ol{list-style:none;margin:0;padding:0;columns:2;column-gap:24px}
nav.toc li{break-inside:avoid}
nav.toc a{text-decoration:none;color:var(--ink);display:flex;gap:8px;padding:2px 0}
nav.toc a span{color:var(--muted);font-variant-numeric:tabular-nums;min-width:2em}
nav.toc .bun{display:block;color:var(--muted);font-size:11px;letter-spacing:.1em;margin-top:6px}
section.dan{padding-block:30px 26px;border-bottom:1px solid var(--rule);scroll-margin-top:140px;display:grid;grid-template-columns:minmax(0,1fr);gap:16px}
.dh{display:flex;flex-wrap:wrap;gap:4px 12px;align-items:baseline}
.dh .no{font-size:12px;color:var(--accent);font-variant-numeric:tabular-nums;letter-spacing:.06em}
.dh h2{font-family:var(--f-text);font-size:19px;margin:0;font-weight:700}
.dh .kamon{width:100%;font-size:12px;color:var(--muted)}.dh .kamon a{color:inherit;text-underline-offset:2px}.dh .kamon a:hover{color:var(--accent)}
.layer{display:grid;grid-template-columns:minmax(0,1fr);gap:6px}
.lab{font-size:11.5px;color:var(--muted);letter-spacing:.08em;display:flex;gap:8px;align-items:center;flex-wrap:wrap}
.tag{font-size:10.5px;border:1px solid var(--rule);border-radius:3px;padding:0 6px;letter-spacing:0}
.kan{font-family:var(--f-text);font-size:18px;line-height:2.1;letter-spacing:.08em;margin:0;overflow-wrap:anywhere}
.kan mark{background:none;color:var(--mark);border-bottom:1px solid var(--mark)}
.yomi{font-family:var(--f-text);font-size:17px;line-height:2.4;margin:0}
.yomi p{margin:0 0 .6em}
rt{font-family:var(--f-ui);font-size:.5em;color:var(--muted);letter-spacing:0}
[data-ruby="off"] rt{display:none}
ul.list{margin:0;padding-left:1.1em;font-size:14px;display:grid;gap:6px}
ul.list .note{display:block;color:var(--muted);font-size:13px}
.w{font-size:14px;display:grid;gap:12px}
.w .item{display:grid;gap:2px}
.w .h{font-family:var(--f-text)}
.w dl{display:grid;grid-template-columns:auto minmax(0,1fr);gap:1px 10px;margin:0;font-family:var(--f-text)}
.w dt{font-family:var(--f-ui);font-size:11.5px;color:var(--muted);padding-top:2px;white-space:nowrap}
.w dd{margin:0}
.w .src{font-family:var(--f-ui);color:var(--muted);font-size:12px}
.w .note{color:var(--muted);font-size:13px}
.com{font-family:var(--f-text);font-size:15px;margin:0;padding:10px 14px;background:var(--soft);border-radius:4px}
.com.empty{background:none;padding:0;color:var(--muted);font-family:var(--f-ui);font-size:13px}
.foot{display:flex;flex-wrap:wrap;justify-content:space-between;align-items:center;gap:8px 16px;font-size:12.5px}.pnw{display:flex;gap:16px}.pn{text-decoration:none}.foot .r{display:flex;flex-wrap:wrap;gap:6px 16px;align-items:center}.cp{font:inherit;font-size:12px;color:var(--muted);background:none;border:0;padding:0;cursor:pointer;text-decoration:underline;text-underline-offset:3px}.cp:focus-visible,#jump:focus-visible{outline:2px solid var(--accent);outline-offset:2px}#jump{font:inherit;font-size:13px;color:var(--ink);background:var(--paper);border:1px solid var(--rule);border-radius:4px;padding:3px 6px;max-width:12em}.rel{padding-top:28px;display:grid;gap:8px}.rel h3{font-size:12px;letter-spacing:.1em;margin:0;color:var(--muted);font-weight:500}.rel ul{margin:0;padding-left:1.1em;font-size:14px;display:grid;gap:4px}.rel .k{color:var(--muted);font-size:12px;margin-left:.6em}
.report{font-size:12px;color:var(--muted)}a.report{text-decoration:underline;text-underline-offset:3px}
[data-hide-k] .Lk,[data-hide-y] .Ly,[data-hide-v] .Lv,[data-hide-w] .Lw,[data-hide-c] .Lc{display:none}
.all{display:none;padding-block:28px;gap:28px}
[data-mode="all"] .all{display:grid}
[data-mode="all"] .dans,[data-mode="all"] nav.toc,[data-mode="all"] .only-dan{display:none}
.all .kan p,.all .yomi p{margin:0 0 1em}
.all sup{font-family:var(--f-ui);font-size:10px;color:var(--accent);margin-right:4px;vertical-align:.6em}
.all h3{font-size:12px;color:var(--muted);letter-spacing:.1em;font-weight:500;margin:0 0 8px}
footer{padding-top:32px;font-size:12.5px;color:var(--muted);display:grid;gap:8px}
footer h3{font-size:12px;color:var(--ink);margin:0;letter-spacing:.1em}
footer p{margin:0}
@media (max-width:520px){nav.toc ol{columns:1}.kan{font-size:17px}.yomi{font-size:16px}}
@media (prefers-reduced-motion:no-preference){html{scroll-behavior:smooth}}
/* 用語：本文・書き下しの中の語。タップで語意カード */
.term{font:inherit;color:inherit;background:none;border:0;padding:0;margin:0;cursor:pointer;border-bottom:1px dotted var(--accent);line-height:inherit;letter-spacing:inherit}
.term:hover{color:var(--accent)}
.term:focus-visible{outline:2px solid var(--accent);outline-offset:2px}
#root[data-terms="off"] .term{border-bottom:0;cursor:text;pointer-events:none}
.tcard{position:absolute;z-index:20;width:min(22rem,calc(100vw - 32px));background:var(--paper);color:var(--ink);border:1px solid var(--rule);border-radius:6px;box-shadow:0 6px 24px rgba(0,0,0,.14);padding:14px 16px 12px;display:grid;gap:6px;font-family:var(--f-ui);font-size:14px;line-height:1.75}
.tcard[hidden]{display:none}
.tcard .tw{font-family:var(--f-text);font-size:18px;font-weight:700;letter-spacing:.06em;padding-right:28px}
.tcard .tw small{font-family:var(--f-ui);font-size:12.5px;font-weight:400;color:var(--muted);margin-left:.6em;letter-spacing:0}
.tcard .tb{margin:0}
.tcard .ts{margin:0;font-size:12px;color:var(--muted)}
.tcard .tl{font-size:13px}
.tcard .x{position:absolute;top:6px;right:8px;width:32px;height:32px;border:0;background:none;color:var(--muted);font-size:20px;line-height:1;cursor:pointer}
.tcard .x:hover{color:var(--ink)}
.lead-note{font-size:12.5px;color:var(--muted);margin:6px 0 0}
/* 体裁の調整（2026-10-18）：注も本文と同じ幅に。文字を少し大きく、注の行間は詰める。装飾は細い罫だけ */
body{font-size:16px}
.lead{max-width:none}
details.about{margin-top:10px}
details.about summary{cursor:pointer;list-style:none;display:inline-flex;align-items:center;gap:6px;font-size:13px;color:var(--muted);letter-spacing:.06em;padding:2px 0;user-select:none}
details.about summary::-webkit-details-marker{display:none}
details.about summary::before{content:"";width:0;height:0;border-left:5px solid currentColor;border-block:4px solid transparent;transition:transform .15s}
details.about[open] summary::before{transform:rotate(90deg)}
details.about summary:hover{color:var(--accent)}
details.about summary:focus-visible{outline:2px solid var(--accent);outline-offset:2px}
details.about .lead{font-size:14.5px;line-height:1.75;color:var(--ink);margin:8px 0 0}
details.about .lead-note{margin-top:6px}
section.dan{padding-block:36px 30px;gap:20px}
.dh .no{font-size:12.5px}
.dh h2{font-size:20px}
.dh .kamon{font-size:12.5px;line-height:1.7}
.layer{gap:8px}
.lab{font-size:12px;border-left:3px solid var(--rule);padding-left:8px;line-height:1.4}
ul.list{font-size:14.5px;line-height:1.7;gap:4px}
ul.list .note{font-size:13.5px}
.w{font-size:14.5px;line-height:1.7;gap:14px}
.w .item{padding-left:12px;border-left:1px solid var(--rule);gap:3px}
.w .h{font-weight:700;letter-spacing:.04em}
.w dl{gap:2px 12px}
.w dt{font-size:12px}
.w .note{font-size:13.5px;line-height:1.65;margin-top:2px}
.com{font-size:15.5px;line-height:1.85}
.com.empty{font-size:13.5px}
footer{font-size:13px;line-height:1.7}
.lab,.w dt,.w .note,ul.list,.dh .kamon,.controls,.foot,footer,details.about,.crumb{font-feature-settings:"palt"}
@media (max-width:520px){body{font-size:15.5px}.w,ul.list{font-size:14px}.w .note,ul.list .note{font-size:13px}}
/* 提案の反映（2026-10-18）：目次をたためる・段番号を札に・「この書き下し」の行に薄い下地・印刷用 */
details.tocd{border-bottom:1px solid var(--rule)}
details.tocd summary{cursor:pointer;list-style:none;display:flex;align-items:center;gap:6px;padding-block:12px;font-size:13px;color:var(--muted);letter-spacing:.06em;user-select:none}
details.tocd summary::-webkit-details-marker{display:none}
details.tocd summary::before{content:"";width:0;height:0;border-left:5px solid currentColor;border-block:4px solid transparent;transition:transform .15s}
details.tocd[open] summary::before{transform:rotate(90deg)}
details.tocd summary:hover{color:var(--accent)}
details.tocd summary:focus-visible{outline:2px solid var(--accent);outline-offset:2px}
details.tocd nav.toc{border-bottom:0;padding-top:0}
[data-mode="all"] details.tocd{display:none}
.dh .no{display:inline-block;font-size:12px;line-height:1.6;color:var(--accent);border:1px solid var(--accent);border-radius:3px;padding:0 7px;letter-spacing:.04em;transform:translateY(-2px)}
.w dl dt:first-of-type,.w dl dd:first-of-type{background:var(--soft);padding-block:2px}
.w dl dt:first-of-type{padding-left:6px;border-radius:3px 0 0 3px}
.w dl dd:first-of-type{padding-right:6px;border-radius:0 3px 3px 0}
@media print{
  body{font-size:11pt;padding:0;background:#fff;color:#000}
  .site,.crumb,.controls,details.tocd,nav.toc,.foot,.rel,.totop,.tcard,details.about,.lab .tag{display:none!important}
  .wrap{max-width:none}
  header.sutra{padding-block:0 8pt}
  section.dan{padding-block:12pt;border-bottom:.5pt solid #999}
  .dh{break-after:avoid}
  .layer{break-inside:avoid-page}
  .term{border-bottom:0}
  a{color:inherit;text-decoration:none}
  .kan{font-size:12.5pt;line-height:1.9}
  .yomi{font-size:12pt;line-height:2.2}
  .w,ul.list{font-size:9.5pt}
  footer{font-size:9pt}
}
/* 層の下地（2026-10-18）：本文・書き下し・異同・書き下しの比較・メモを、それぞれごく薄い色の上に載せて区切りを見やすく */
:root{--l-k:#f9f7f1;--l-y:#f4f6f9;--l-v:#f5f5f3;--l-w:#f3f6f3;--l-c:#f9f5f1;--l-line:rgba(0,0,0,.05)}
@media (prefers-color-scheme: dark){:root:not([data-theme="light"]){--l-k:#1e1d1a;--l-y:#1b1d21;--l-v:#1d1d1c;--l-w:#1b1e1c;--l-c:#201d1b;--l-line:rgba(255,255,255,.06)}}
:root[data-theme="dark"]{--l-k:#1e1d1a;--l-y:#1b1d21;--l-v:#1d1d1c;--l-w:#1b1e1c;--l-c:#201d1b;--l-line:rgba(255,255,255,.06)}
section.dan .layer{padding:14px 16px 16px;border-radius:6px;border:1px solid var(--l-line)}
section.dan .Lk{background:var(--l-k)}
section.dan .Ly{background:var(--l-y)}
section.dan .Lv{background:var(--l-v)}
section.dan .Lw{background:var(--l-w)}
section.dan .Lc{background:var(--l-c)}
section.dan{gap:14px}
.lab{border-left-color:rgba(0,0,0,.12);margin-bottom:2px}
.com{background:none;padding:0;border-radius:0}
.w dl dt:first-of-type,.w dl dd:first-of-type{background:var(--paper)}
.w .item{border-left-color:rgba(0,0,0,.1)}
.all .Lk,.all .Ly{padding:16px 18px;border-radius:6px;border:1px solid var(--l-line)}
.all .Lk{background:var(--l-k)}
.all .Ly{background:var(--l-y)}
@media (max-width:520px){section.dan .layer{padding:12px 12px 14px;margin-inline:-4px}}
@media print{section.dan .layer,.all .Lk,.all .Ly{background:none!important;border:0;padding:0}}
/* 層の下地の調整（2026-10-18）：本文は枠だけ（段の区別をつけやすく）、メモは生成り（ノートらしく） */
:root{--l-c:#f9f7f1}
@media (prefers-color-scheme: dark){:root:not([data-theme="light"]){--l-c:#1e1d1a}}
:root[data-theme="dark"]{--l-c:#1e1d1a}
section.dan .Lk,.all .Lk{background:none;border-color:var(--rule)}
/* 本文の段落頭の括弧（2026-10-18 試し）：段落の頭で繰り返す開き括弧を薄くし、左の余白にぶら下げて字の頭をそろえる */
.kan .kl{display:block}
section.dan .Lk .kan{padding-left:2.3em}
.kan .q{color:var(--muted);opacity:.55}
.kan .hq1{text-indent:-1.08em}
.kan .hq2{text-indent:-2.16em}
.kan .hq3{text-indent:-3.24em}
.all .kan p{padding-left:2.3em}
.all .kan p.hq1{text-indent:-1.08em}.all .kan p.hq2{text-indent:-2.16em}
@media (max-width:520px){section.dan .Lk .kan,.all .kan p{padding-left:1.7em}}
/* コピーのボタン（2026-10-18）：本文は「そのまま」「白文」、書き下しはルビなし */
.lab .cpy,.all h3 .cpy{margin-left:auto;display:inline-flex;gap:12px;letter-spacing:0}
.cb{font:inherit;font-size:11.5px;color:var(--muted);background:none;border:0;padding:0;cursor:pointer;text-decoration:underline;text-underline-offset:3px}
.cb:hover{color:var(--accent)}
.cb:focus-visible{outline:2px solid var(--accent);outline-offset:2px}
.all h3{display:flex;align-items:baseline;gap:8px}
@media print{.cpy{display:none!important}}
/* コピーのボタンをアイコンに（2026-10-18） */
.cb{display:inline-flex;align-items:center;gap:3px;text-decoration:none;padding:2px 4px;margin:-2px -4px;border-radius:4px;line-height:1}
.cb:hover{background:var(--soft)}
.cb svg{display:block}
.cb span{font-size:11px}
.cb.ok{color:var(--accent)}
.lab .cpy,.all h3 .cpy{gap:14px}
/* 大正蔵の脚注の梵語・明本の註（2026-10-18）：異同とは分けて小さく */
.fnl{margin:6px 0 0;padding:0;list-style:none;font-size:13.5px;line-height:1.7;display:grid;gap:2px;color:var(--muted);font-feature-settings:"palt"}
.fnl b{font-weight:500;margin-right:.5em}
.fnl i{font-style:normal;font-family:"Times New Roman",serif;font-size:1.05em;color:var(--ink);letter-spacing:.01em}
.tcard .tw .sk{font-family:"Times New Roman",serif;font-size:13px;font-weight:400;color:var(--muted);margin-left:.6em;letter-spacing:.01em}
.only{margin:14px 0 0;padding:12px 16px;border:1px solid var(--rule);border-left:3px solid var(--accent);border-radius:4px;font-size:13.5px;display:grid;gap:4px}.only b{font-weight:500;color:var(--accent)}.only p{margin:0}.only ul{margin:0;padding-left:1.2em}
</style>
<meta name="description" content="仏説観無量寿経の本文・書き下し・本文の異同・書き下しの比較。">
<style>/* 表示の切り替え欄：下へスクロールで隠れ、上へスクロールで出る（2026-10-18） */.controls{transition:transform .25s ease,box-shadow .25s ease}.controls.ctl-hide{transform:translateY(calc(-100% - 2px))}.controls.ctl-float{box-shadow:0 2px 8px rgba(0,0,0,.06)}@media (prefers-reduced-motion: reduce){.controls{transition:none}}</style>
<style>/* 2026-10-22 */
ruby{position:relative;display:inline-block;line-height:1;text-indent:0}
rt{position:absolute;left:50%;bottom:100%;transform:translateX(-50%);white-space:nowrap;line-height:1.25;padding-bottom:1px}
a.nref{font-family:var(--f-ui);font-size:10px;color:var(--accent);text-decoration:none;vertical-align:.9em;margin:0 1px;line-height:1;padding:0 1px;letter-spacing:0}
ul.list.vn{list-style:none;padding-left:0}
ul.list.vn li{display:grid;grid-template-columns:2em minmax(0,1fr);gap:2px}
ul.list.vn .back,ul.list.vn .nn{font-family:var(--f-ui);font-size:12px;color:var(--muted);text-decoration:none;font-variant-numeric:tabular-nums;text-align:right;padding-right:8px;line-height:inherit}
ul.list.vn a.back{color:var(--accent)}
ul.list.vn li.kcn{color:#b3261e}
ul.list.vn li.kcn .back{color:#b3261e;font-weight:700}
.qk{color:#b3261e;background:rgba(179,38,30,.07);border-radius:2px}
a.nref.qkn{color:#b3261e;font-weight:700}
@media (prefers-color-scheme: dark){:root:not([data-theme="light"]) ul.list.vn li.kcn,:root:not([data-theme="light"]) ul.list.vn li.kcn .back,:root:not([data-theme="light"]) .qk,:root:not([data-theme="light"]) a.nref.qkn{color:#ff8a80}}
:root[data-theme="dark"] ul.list.vn li.kcn,:root[data-theme="dark"] ul.list.vn li.kcn .back,:root[data-theme="dark"] .qk,:root[data-theme="dark"] a.nref.qkn{color:#ff8a80}
ul.list.vn li,a.nref{scroll-margin-top:35vh}
ul.list.vn li.hit{background:var(--paper);outline:2px solid var(--accent);outline-offset:2px;border-radius:3px;animation:hl 2.4s ease-out}
a.nref.hit{background:var(--accent);color:var(--paper);border-radius:3px;outline:3px solid var(--accent);animation:hl 2.4s ease-out}
@keyframes hl{0%,30%{box-shadow:0 0 0 6px color-mix(in srgb,var(--accent) 35%,transparent)}100%{box-shadow:0 0 0 0 transparent}}
@media (prefers-reduced-motion:reduce){ul.list.vn li.hit,a.nref.hit{animation:none}}
.controls .more{display:none;font:inherit;font-size:12.5px;color:var(--muted);background:transparent;border:1px solid var(--rule);border-radius:4px;padding:2px 10px;cursor:pointer}
@media (max-width:520px){.controls{gap:8px 14px}.controls .opt{display:none}.controls.open .opt{display:inline-flex}.controls.open select.opt{display:inline-block}#root[data-mode="all"] .controls.open .opt.only-dan{display:none}.controls .more{display:inline-block}}
</style>
</head>
<body>
<div class="wrap" id="root" data-mode="dan">
  <div class="site"><b><a href="index.html" style="color:inherit;text-decoration:none">浄土真宗聖教ノート</a></b><span>校閲中</span></div>
  <header class="sutra">
    <nav class="crumb" aria-label="パンくずリスト"><a href="index.html">トップ</a><span class="sep">›</span><a href="index.html#h-sutras">浄土三部経</a><span class="sep">›</span><span aria-current="page">仏説観無量寿経</span></nav>
    <h1>仏説観無量寿経</h1>
    <p class="by">宋 畺良耶舎 訳</p>
    <details class="about">
      <summary>この経について</summary>
      <p class="lead">浄土三部経の一つで、一巻からなります。王舎城で、阿闍世が父の頻婆娑羅王を幽閉し、母の韋提希夫人をも閉じこめたことをきっかけに、苦しみのない世界を願う韋提希に応えて、釈尊が阿弥陀仏とその浄土を観る道を説かれます。心を静めて浄土を観る十三の観（定善）と、人の行いに応じた九品の往生（散善）が説かれ、最後に釈尊は阿難に、無量寿仏の名を持つよう託されます。善導大師はこの経の要を念仏にあると読まれ、法然聖人・親鸞聖人はその読みを受け継がれました。</p>
      <p class="lead-note">説明：AI（Claude）による生成　／　本文・書き下し・段の分け方などは<a href="hanrei.html#kangyo">凡例</a>へ</p>
    </details>
    <div class="only" role="note"><ul><li>比べた相手：本願寺派（『浄土真宗聖典（註釈版）第二版』）・大谷派（『真宗聖典 第二版』）。</li><li>ここに挙げたのは、音にして読みが変わる所です。送りがな・仮名と漢字の書き分け・句読点など、表記だけの違いは挙げていません。</li></ul></div>
  </header>
  <div class="controls" role="group" aria-label="表示の切り替え">
    <span class="seg"><button type="button" id="b-dan" data-mode="dan" aria-pressed="true">段ごと</button><button type="button" id="b-all" data-mode="all" aria-pressed="false">通して読む</button></span>
    <label class="chk"><input type="checkbox" id="c-ruby" checked>ルビ</label>
    <label class="chk"><input type="checkbox" id="c-k" data-l="k" checked>本文</label>
    <label class="chk only-dan opt"><input type="checkbox" id="c-v" data-l="v" checked>異同</label>
    <label class="chk"><input type="checkbox" id="c-y" data-l="y" checked>書き下し</label>
    <label class="chk only-dan opt"><input type="checkbox" id="c-w" data-l="w" checked>書き下しの比較</label>
    <label class="chk only-dan opt"><input type="checkbox" id="c-c" data-l="c" checked>メモ</label>
    <label class="chk opt"><input type="checkbox" id="c-g" checked>用語</label>
    <select id="jump" class="only-dan opt" aria-label="段へ移動"><option value="">段へ移動…</option></select>
    <button type="button" class="more" aria-expanded="false">その他</button>
  </div>
  <details class="tocd" id="tocd"><summary>段の目次</summary>
  <nav class="toc" aria-label="段の目次"><ol id="toc"></ol></nav>
  </details>
<script>(()=>{const d=document.getElementById('tocd');try{if(matchMedia('(min-width:721px)').matches)d.open=true}catch(_){}})();</script>
  <main class="dans" id="dans"></main>
  <div class="all" id="all">
    <div class="Lk"><h3>本文（流布本）<span class="cpy"><button type="button" class="cb" data-t="k" data-n="all" title="そのままコピー（句読点・括弧つき）" aria-label="そのままコピー（句読点・括弧つき）"><svg viewBox="0 0 16 16" width="14" height="14" aria-hidden="true"><rect x="5.5" y="5.5" width="8" height="8" rx="1.5" fill="none" stroke="currentColor" stroke-width="1.3"/><path d="M10.5 3.5v-.5a1.5 1.5 0 0 0-1.5-1.5H4a1.5 1.5 0 0 0-1.5 1.5v5A1.5 1.5 0 0 0 4 9.5h.5" fill="none" stroke="currentColor" stroke-width="1.3"/></svg></button><button type="button" class="cb" data-t="h" data-n="all" title="白文でコピー（句読点・括弧なし）" aria-label="白文でコピー（句読点・括弧なし）"><svg viewBox="0 0 16 16" width="14" height="14" aria-hidden="true"><rect x="5.5" y="5.5" width="8" height="8" rx="1.5" fill="none" stroke="currentColor" stroke-width="1.3"/><path d="M10.5 3.5v-.5a1.5 1.5 0 0 0-1.5-1.5H4a1.5 1.5 0 0 0-1.5 1.5v5A1.5 1.5 0 0 0 4 9.5h.5" fill="none" stroke="currentColor" stroke-width="1.3"/></svg><span>白文</span></button></span></h3><div class="kan" id="all-k"></div></div>
    <div class="Ly"><h3>書き下し<span class="cpy"><button type="button" class="cb" data-t="y" data-n="all" title="コピー（ルビなし）" aria-label="コピー（ルビなし）"><svg viewBox="0 0 16 16" width="14" height="14" aria-hidden="true"><rect x="5.5" y="5.5" width="8" height="8" rx="1.5" fill="none" stroke="currentColor" stroke-width="1.3"/><path d="M10.5 3.5v-.5a1.5 1.5 0 0 0-1.5-1.5H4a1.5 1.5 0 0 0-1.5 1.5v5A1.5 1.5 0 0 0 4 9.5h.5" fill="none" stroke="currentColor" stroke-width="1.3"/></svg></button></span></h3><div class="yomi" id="all-y"></div></div>
  </div>
<!--REL--><section class="rel" aria-labelledby="h-rel"><h3 id="h-rel">関連</h3><ul><li><a href="daikyo.html">仏説無量寿経</a><span class="k">浄土三部経</span></li><li><a href="amida.html">仏説阿弥陀経</a><span class="k">浄土三部経</span></li></ul></section><!--/REL-->
  <footer>
    <h3>出典と状態</h3>
    <p>本文：『大正新脩大藏經』第12巻 No.365（CBETA版、CC BY-NC-SA 4.0）に、同書の校勘記が記録する流布本の読みを当てて、流布本の形に改めたもの。句読点は便宜上付した。</p>
    <p>書き下し：AI（Claude）による下書き。各派の書き下しを見る前に起こし、比較のあとで直した所は原稿に記録した。校閲中。</p>
    <p>書き下しの比較：音にして読みが変わる所だけを短く引用。本願寺派『浄土真宗聖典（註釈版）第二版』（本願寺出版社）、大谷派『真宗聖典 第二版』（東本願寺出版）。頁は刊本による。</p>
    <p>ご指摘があれば速やかに対応します。各段の「この段の誤りを報告」からお知らせください。</p>
  </footer>
<!--SITEFOOT--><!--/SITEFOOT-->
</div>
<script>
const TNO='0365',TVOL='12';const tl=r=>{const m=r.match(/^(\d+)([abc]\d\d)/);return m[1].padStart(4,'0')+m[2]};const sat=r=>'https://21dzk.l.u-tokyo.ac.jp/SAT2018/T'+TNO+'_.'+TVOL+'.'+tl(r)+'.html';const cb=r=>'https://cbetaonline.dila.edu.tw/zh/T'+TVOL+'n'+TNO+'_p'+tl(r);
const REPORT='https://docs.google.com/forms/d/e/1FAIpQLSc5RfL1Fe6LmxCJ-X9FJDtBvTU20oiEQHAJYy-350Z-IsOZQQ/viewform?usp=pp_url&entry.798515969=';
const D = __DATA__;
const G = __GLOSSARY__;
const tm=s=>s.replace(/\ue000([^\ue001]+)\ue001([\s\S]*?)\ue002/g,(m,i,t)=>G[i]?'<button type="button" class="term" data-t="'+i+'" aria-expanded="false">'+t+'</button>':t);
const esc=s=>s.replace(/&/g,'&amp;').replace(/</g,'&lt;');
const ruby=s=>esc(s).replace(/(?:｜([^《｜]+)|([一-鿿㐀-䶿\u{20000}-\u{2a6df}々]+))《([^》]+)》/gu,(m,a,b,r)=>'<ruby>'+(a||b)+'<rt>'+r+'</rt></ruby>').replace(/｜/g,'');
const nr=(s,id)=>{const seen=new Set();return s.replace(/(\d+)(q?)/g,(m,n,q)=>{const f=!seen.has(n);seen.add(n);return '<a class="nref'+(q?' qkn':'')+'"'+(f?' id="'+id+'-r'+n+'"':'')+' href="#'+id+'-n'+n+'" title="本文の異同 '+n+'へ">'+n+'</a>'}).replace(//g,'<span class="qk">').replace(//g,'</span>')};
const vli=(x,i,id,d)=>{const n=i+1,has=(d.vr||[]).includes(n),kc=d.vk===n;return '<li id="'+id+'-n'+n+'"'+(kc?' class="kcn"':'')+'>'+(has?'<a class="back" href="#'+id+'-r'+n+'" title="本文の該当箇所へ">'+n+'</a>':'<span class="nn">'+n+'</span>')+'<span>'+esc(x)+'</span></li>'};
const paras=s=>s.split('\n').map(p=>'<p>'+tm(ruby(p))+'</p>').join('');
const BUN={1:'序分',9:'正宗分',31:'得益分',32:'流通分',33:'耆闍分'};
const qh=l=>{const m=l.match(/^([「『]+)/);return m?[' hq hq'+m[1].length,'<span class="q">'+m[1]+'</span>'+l.slice(m[1].length)]:['',l]};
const kl=s=>s.split('\n').map(l=>{const [c,h]=qh(l);return '<span class="kl'+c+'">'+h+'</span>'}).join('');
const toc=document.getElementById('toc'), dans=document.getElementById('dans');
const N=D.map(x=>x.n),pad=n=>String(n).padStart(2,'0');
const pn=n=>{const i=N.indexOf(n);return '<span class="pnw">'+(i>0?'<a class="pn" href="#dan'+pad(N[i-1])+'">‹ 段'+N[i-1]+'</a>':'')+(i<N.length-1?'<a class="pn" href="#dan'+pad(N[i+1])+'">段'+N[i+1]+' ›</a>':'')+'</span>'};
D.forEach(d=>{
  const id='dan'+String(d.n).padStart(2,'0');
  toc.insertAdjacentHTML('beforeend',(BUN[d.n]?'<li><span class="bun">'+BUN[d.n]+'</span></li>':'')+'<li><a href="#'+id+'"><span>'+d.n+'</span>'+d.t+'</a></li>');
  const v=d.v.length?'<ul class="list vn">'+d.v.map((x,i)=>vli(x,i,id,d)).join('')+'</ul>':'<p class="com empty">大正蔵と流布本で異同なし。</p>';
  const w=d.w.length?'<div class="w">'+d.w.map(x=>'<div class="item"><div class="h">'+esc(x.h)+'</div><dl><dt>この書き下し</dt><dd>「'+esc(x.ai)+'」</dd><dt>本願寺派</dt><dd>「'+esc(x.hk)+'」<span class="src">　註釈版 '+x.hp+'頁</span></dd><dt>大谷派</dt><dd>「'+esc(x.ot)+'」<span class="src">　真宗聖典 '+x.op+'頁</span></dd></dl>'+(x.note?'<div class="note">'+esc(x.note)+'</div>':'')+'</div>').join('')+'</div>':'<p class="com empty">'+'目立った分かれ目なし。'+'</p>';
  dans.insertAdjacentHTML('beforeend',
   '<section class="dan" id="'+id+'"><div class="dh"><span class="no">段 '+d.n+'</span><h2>'+d.t+'</h2><span class="kamon">科文：'+esc(d.kamon)+'　／　大正蔵 <a href="'+sat(d.tref)+'" target="_blank" rel="noopener" title="SAT大蔵経テキストデータベースで開く">'+d.tref+'</a>（<a href="'+cb(d.tref)+'" target="_blank" rel="noopener" title="CBETAで開く">CBETA</a>）　／　註釈版 '+d.hp+'頁・真宗聖典 <a href="https://shinshuseiten.higashihonganji.or.jp/contents.html?id=2&amp;page='+parseInt(d.op)+'" target="_blank" rel="noopener" title="真宗聖典検索（東本願寺）で開く">'+d.op+'頁</a></span></div>'+
   '<div class="layer Lk"><div class="lab">本文<span class="tag">流布本</span><span class="cpy"><button type="button" class="cb" data-t="k" data-n="'+d.n+'" title="そのままコピー（句読点・括弧つき）" aria-label="そのままコピー（句読点・括弧つき）"><svg viewBox="0 0 16 16" width="14" height="14" aria-hidden="true"><rect x="5.5" y="5.5" width="8" height="8" rx="1.5" fill="none" stroke="currentColor" stroke-width="1.3"/><path d="M10.5 3.5v-.5a1.5 1.5 0 0 0-1.5-1.5H4a1.5 1.5 0 0 0-1.5 1.5v5A1.5 1.5 0 0 0 4 9.5h.5" fill="none" stroke="currentColor" stroke-width="1.3"/></svg></button><button type="button" class="cb" data-t="h" data-n="'+d.n+'" title="白文でコピー（句読点・括弧なし）" aria-label="白文でコピー（句読点・括弧なし）"><svg viewBox="0 0 16 16" width="14" height="14" aria-hidden="true"><rect x="5.5" y="5.5" width="8" height="8" rx="1.5" fill="none" stroke="currentColor" stroke-width="1.3"/><path d="M10.5 3.5v-.5a1.5 1.5 0 0 0-1.5-1.5H4a1.5 1.5 0 0 0-1.5 1.5v5A1.5 1.5 0 0 0 4 9.5h.5" fill="none" stroke="currentColor" stroke-width="1.3"/></svg><span>白文</span></button></span></div><div class="kan">'+nr(kl(tm(esc(d.kd||d.kt||d.k))),id)+'</div></div>'+
   '<div class="layer Lv"><div class="lab">本文の異同<span class="tag">大正蔵 校勘記</span></div>'+v+(d.fn?'<ul class="fnl">'+d.fn.map(x=>'<li><b>'+esc(x[0])+'</b>'+(x[0]==='梵語'?'<i>'+esc(x[1])+'</i>'+(x[2]?'（'+esc(x[2])+'）':''):esc(x[1]))+'</li>').join('')+'</ul>':'')+'</div>'+
   '<div class="layer Ly"><div class="lab">書き下し<span class="tag">'+'校閲中'+'</span><span class="cpy"><button type="button" class="cb" data-t="y" data-n="'+d.n+'" title="コピー（ルビなし）" aria-label="コピー（ルビなし）"><svg viewBox="0 0 16 16" width="14" height="14" aria-hidden="true"><rect x="5.5" y="5.5" width="8" height="8" rx="1.5" fill="none" stroke="currentColor" stroke-width="1.3"/><path d="M10.5 3.5v-.5a1.5 1.5 0 0 0-1.5-1.5H4a1.5 1.5 0 0 0-1.5 1.5v5A1.5 1.5 0 0 0 4 9.5h.5" fill="none" stroke="currentColor" stroke-width="1.3"/></svg></button></span></div><div class="yomi">'+paras(d.yt||d.y)+'</div></div>'+
   '<div class="layer Lw"><div class="lab">書き下しの比較</div>'+w+'</div>'+
   '<div class="layer Lc"><div class="lab">メモ</div>'+(d.c?'<p class="com">'+esc(d.c)+'<br><span class="src">— 編者</span></p>':'<p class="com empty">まだありません。</p>')+'</div>'+
   '<div class="foot">'+pn(d.n)+'<span class="r"><button type="button" class="cp" data-id="'+id+'">この段へのリンクをコピー</button><a class="report" target="_blank" rel="noopener" href="'+REPORT+encodeURIComponent('仏説観無量寿経 段'+d.n+'（'+d.t+'）')+'">この段の誤りを報告</a></span></div></section>');
  document.getElementById('jump').insertAdjacentHTML('beforeend','<option value="'+id+'">段'+d.n+'　'+esc(d.t)+'</option>');
});
const num=(n,s)=>s.split('\n').map((p,j)=>{const [c,h]=qh(p);return '<p class="'+c.trim()+'">'+(j===0?'<sup>'+n+'</sup>':'')+h+'</p>'}).join('');
document.getElementById('all-k').innerHTML=D.map(d=>num(d.n,tm(esc(d.kt||d.k)))).join('');
document.getElementById('all-y').innerHTML=D.map(d=>(d.yt||d.y).split('\n').map((p,j)=>'<p>'+(j===0?'<sup>'+d.n+'</sup>':'')+tm(ruby(p))+'</p>').join('')).join('');
const root=document.getElementById('root');
const st={};try{Object.assign(st,JSON.parse(localStorage.getItem('arc-kangyo')||'{}'))}catch(e){}
const save=()=>{try{localStorage.setItem('arc-kangyo',JSON.stringify(st))}catch(e){}};
function mode(m){root.dataset.mode=m;document.querySelectorAll('.seg button').forEach(b=>b.setAttribute('aria-pressed',b.dataset.mode===m));st.m=m;save();}
document.querySelectorAll('.seg button').forEach(b=>b.addEventListener('click',()=>mode(b.dataset.mode)));
const rb=document.getElementById('c-ruby');rb.addEventListener('change',()=>{root.dataset.ruby=rb.checked?'on':'off';st.r=rb.checked;save();});
document.querySelectorAll('input[data-l]').forEach(i=>{const l=i.dataset.l;if(st['h'+l]){i.checked=false;root.setAttribute('data-hide-'+l,'');}
  i.addEventListener('change',()=>{i.checked?root.removeAttribute('data-hide-'+l):root.setAttribute('data-hide-'+l,'');st['h'+l]=!i.checked;save();});});
if(st.r===false){rb.checked=false;root.dataset.ruby='off';}
mode(st.m==='all'?'all':'dan');
</script>

<style>
.totop{position:fixed;right:max(16px,env(safe-area-inset-right));bottom:max(20px,env(safe-area-inset-bottom));width:44px;height:44px;border-radius:50%;border:1px solid var(--rule);background:var(--paper);color:var(--muted);display:grid;place-items:center;text-decoration:none;font-size:18px;line-height:1;box-shadow:0 2px 8px rgba(0,0,0,.08);opacity:0;visibility:hidden;transition:opacity .2s,visibility .2s;z-index:5}
.totop.on{opacity:1;visibility:visible}
.totop:hover{color:var(--accent);border-color:var(--accent)}
.totop:focus-visible{outline:2px solid var(--accent);outline-offset:2px}
@media print{.totop{display:none}}
</style>
<script>/* ctl-autohide */(()=>{const c=document.querySelector(".controls");if(!c)return;let last=scrollY,acc=0;const f=()=>{const y=scrollY,d=y-last;last=y;const top=c.parentElement.offsetTop;const start=document.querySelector("header.sutra");const lim=start?start.offsetTop+start.offsetHeight+c.offsetHeight:300;if(y<lim||c.contains(document.activeElement)){c.classList.remove("ctl-hide");c.classList.toggle("ctl-float",y>=lim);acc=0;return}c.classList.add("ctl-float");acc=(Math.sign(d)===Math.sign(acc))?acc+d:d;if(acc>24)c.classList.add("ctl-hide");else if(acc<-24)c.classList.remove("ctl-hide");};addEventListener("scroll",f,{passive:true});})();</script>
<a href="#" class="totop" id="totop" aria-label="ページの先頭へ戻る" title="ページの先頭へ">↑</a>
<script>
(()=>{const t=document.getElementById('totop');const f=()=>t.classList.toggle('on',scrollY>600);addEventListener('scroll',f,{passive:true});f();
t.addEventListener('click',e=>{e.preventDefault();scrollTo({top:0,behavior:matchMedia('(prefers-reduced-motion: reduce)').matches?'auto':'smooth'});});})();
</script>
<script>
(()=>{const j=document.getElementById('jump');j.addEventListener('change',()=>{const t=document.getElementById(j.value);if(t){t.scrollIntoView();history.replaceState(null,'','#'+j.value)}j.value='';});
document.addEventListener('click',async e=>{const b=e.target.closest('.cp');if(!b)return;const u=location.href.split('#')[0]+'#'+b.dataset.id;const o=b.textContent;
try{await navigator.clipboard.writeText(u);b.textContent='コピーしました'}catch(_){history.replaceState(null,'','#'+b.dataset.id);b.textContent='アドレス欄のURLをお使いください'}setTimeout(()=>b.textContent=o,2000);});})();
</script>

<div class="tcard" id="tcard" role="dialog" aria-label="語の説明" hidden><button type="button" class="x" aria-label="閉じる">×</button><div class="tw"></div><p class="tb"></p><p class="ts"></p><a class="tl" href="glossary.html">用語集で見る</a></div>
<script>
(()=>{const c=document.getElementById('tcard');let cur=null;
const hide=()=>{c.hidden=true;if(cur){cur.setAttribute('aria-expanded','false');cur=null}};
const show=b=>{const g=G[b.dataset.t];if(!g)return;if(cur===b){hide();return}if(cur)cur.setAttribute('aria-expanded','false');cur=b;b.setAttribute('aria-expanded','true');
 c.querySelector('.tw').innerHTML=esc(g.term)+(g.reading?'<small>'+esc(g.reading)+'</small>':'')+(g.sanskrit?'<span class="sk">'+esc(g.sanskrit)+'</span>':'');
 c.querySelector('.tb').textContent=g.body;
 c.querySelector('.ts').textContent=g.status==='確認済み'?'説明：AI（Claude）による生成・編者確認済み':'説明：AI（Claude）による生成';
 c.querySelector('.tl').href='glossary.html#'+b.dataset.t;
 c.hidden=false;const r=b.getBoundingClientRect(),w=c.offsetWidth,h=c.offsetHeight;
 let x=r.left+scrollX;x=Math.max(scrollX+16,Math.min(x,scrollX+document.documentElement.clientWidth-16-w));
 let y=r.bottom+scrollY+6;if(r.bottom+6+h>innerHeight&&r.top-6-h>0)y=r.top+scrollY-6-h;
 c.style.left=x+'px';c.style.top=y+'px';};
document.addEventListener('click',e=>{const b=e.target.closest('.term');if(b){e.preventDefault();show(b);return}if(!e.target.closest('#tcard'))hide();});
c.querySelector('.x').addEventListener('click',hide);
document.addEventListener('keydown',e=>{if(e.key==='Escape'&&!c.hidden){const b=cur;hide();if(b)b.focus()}});
const gb=document.getElementById('c-g'),root=document.getElementById('root');let s={};try{s=JSON.parse(localStorage.getItem('arc-terms')||'{}')}catch(_){}
if(s.off){gb.checked=false;root.dataset.terms='off'}
gb.addEventListener('change',()=>{root.dataset.terms=gb.checked?'on':'off';if(!gb.checked)hide();try{localStorage.setItem('arc-terms',JSON.stringify({off:!gb.checked}))}catch(_){}});})();
</script>
<script>
(()=>{const plainY=s=>s.replace(/《[^》]*》/g,'').replace(/｜/g,'');
const haku=s=>s.replace(/[、。，．・：；！？「」『』（）〈〉\s]/g,'');
const txt=(t,n)=>{const ds=n==='all'?D:D.filter(x=>x.n===+n);if(t==='y')return ds.map(d=>plainY(d.y)).join('\n\n');const k=ds.map(d=>d.k).join('\n');return t==='h'?haku(k):k};
document.addEventListener('click',async e=>{const b=e.target.closest('.cb');if(!b)return;const o=b.innerHTML,ti=b.title;
try{await navigator.clipboard.writeText(txt(b.dataset.t,b.dataset.n));b.innerHTML='<svg viewBox="0 0 16 16" width="14" height="14" aria-hidden="true"><path d="M3 8.5l3.2 3L13 4.5" fill="none" stroke="currentColor" stroke-width="1.6" stroke-linecap="round" stroke-linejoin="round"/></svg>'+(b.querySelector('span')?'<span>コピーしました</span>':'');b.classList.add('ok');b.title='コピーしました'}catch(_){b.title='コピーできませんでした'}setTimeout(()=>{b.innerHTML=o;b.classList.remove('ok');b.title=ti},1600);});})();
</script>
<script>/* 2026-10-22 注のリンクの印・切り替え欄の「その他」 */(()=>{let ht;const hc=()=>{clearTimeout(ht);document.querySelectorAll('.hit').forEach(x=>x.classList.remove('hit'))};
document.addEventListener('click',e=>{hc();const a=e.target.closest('a.nref,a.back');if(!a)return;const t=document.getElementById(a.getAttribute('href').slice(1));if(t){t.classList.add('hit');ht=setTimeout(hc,2500)}});
const m=document.querySelector('.controls .more');if(m)m.addEventListener('click',()=>{const c=m.closest('.controls');const o=c.classList.toggle('open');m.setAttribute('aria-expanded',o);m.textContent=o?'閉じる':'その他'});})();</script>
</body>
</html>
