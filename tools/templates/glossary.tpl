<!doctype html>
<html lang="ja">
<head>
<meta charset="utf-8">
<meta name="robots" content="noindex,nofollow,noarchive">
<meta name="viewport" content="width=device-width,initial-scale=1,viewport-fit=cover">
<title>用語集｜浄土真宗聖教ノート</title>
<link rel="preconnect" href="https://fonts.googleapis.com">
<link rel="preconnect" href="https://fonts.gstatic.com" crossorigin>
<link rel="stylesheet" href="https://fonts.googleapis.com/css2?family=Zen+Old+Mincho:wght@400;700&family=Zen+Kaku+Gothic+New:wght@400;500&display=swap">
<style>
/* 用語集：入口ページと同じ白地のノート。語ごとに細い罫で区切る。このページは tools/build.py が data/glossary.json から作る */
:root{
  --paper:#ffffff; --ink:#1c1c1c; --muted:#6f6f6f; --rule:#e7e7e7; --accent:#284a8a; --mark:#9c3d27; --soft:#f6f6f4;
  --f-text:"Zen Old Mincho","Hiragino Mincho ProN","Yu Mincho",serif;
  --f-ui:"Zen Kaku Gothic New","Hiragino Sans","Yu Gothic",system-ui,sans-serif;
}
@media (prefers-color-scheme: dark){:root:not([data-theme="light"]){--paper:#161616;--ink:#e9e9e6;--muted:#a3a39f;--rule:#2e2e2c;--accent:#9db4ea;--mark:#e3907a;--soft:#1f1f1e;color-scheme:dark}}
:root[data-theme="dark"]{--paper:#161616;--ink:#e9e9e6;--muted:#a3a39f;--rule:#2e2e2c;--accent:#9db4ea;--mark:#e3907a;--soft:#1f1f1e;color-scheme:dark}
*{box-sizing:border-box}
body{background:var(--paper);color:var(--ink);font-family:var(--f-ui);font-size:15px;line-height:1.8;padding-inline:16px;padding-block:0 72px;margin:0}
.wrap{max-width:46rem;margin:0 auto}
a{color:var(--accent)}
a:focus-visible{outline:2px solid var(--accent);outline-offset:2px}
.site{display:flex;justify-content:space-between;align-items:baseline;padding-block:20px 14px;border-bottom:1px solid var(--rule);font-size:13px;gap:12px}
.site b{font-family:var(--f-text);font-size:17px;font-weight:700;letter-spacing:.06em}
.site span{color:var(--muted)}
header.top{padding-block:44px 28px;display:grid;gap:12px;border-bottom:1px solid var(--rule)}
h1{font-family:var(--f-text);font-size:clamp(28px,6vw,38px);font-weight:700;margin:0;letter-spacing:.12em;line-height:1.3}
.lead{font-size:14px;margin:0;max-width:40em;display:grid;gap:6px}
.lead p{margin:0}
.lead .note{color:var(--muted);font-size:13px}
nav.kana{display:flex;flex-wrap:wrap;gap:4px 12px;padding-block:16px;border-bottom:1px solid var(--rule);font-size:13px}
nav.kana a{text-decoration:none}
dl.terms{margin:0}
.entry{padding-block:24px 22px;border-bottom:1px solid var(--rule);display:grid;gap:8px;scroll-margin-top:12px}
.entry:target{background:var(--soft);margin-inline:-12px;padding-inline:12px}
.entry dt{font-family:var(--f-text);font-size:21px;font-weight:700;letter-spacing:.08em}
.entry dt small{font-family:var(--f-ui);font-size:13px;font-weight:400;color:var(--muted);margin-left:.7em;letter-spacing:.02em}
.entry dd{margin:0}
.entry .body{font-size:15px;max-width:40em}
.entry .meta{font-size:12.5px;color:var(--muted);display:grid;gap:2px}
.refs{font-size:13px;display:grid;gap:2px}
.refs b{font-weight:500;color:var(--muted);margin-right:.5em}
.refs a{margin-right:.55em;white-space:nowrap}
footer{padding-top:24px;font-size:12.5px;color:var(--muted);display:grid;gap:6px}
footer p{margin:0}
/* 体裁の調整（2026-10-18）：説明・注記も本文と同じ幅に。文字を少し大きく、注の行間は詰める */
body{font-size:16px}
.lead,.body,.phase,.entry .body,.lead p{max-width:none}
.body{font-size:15px;line-height:1.8}
.note{font-size:13.5px;line-height:1.7}
.ai-note{max-width:none;font-size:13.5px;line-height:1.75}
dl.layers dd{font-size:14.5px;line-height:1.75}
.meta,.count,.go{font-size:13px}
.entry .meta{font-size:13px;line-height:1.65}
.refs{font-size:13.5px;line-height:1.7}
ol.log p{font-size:14.5px;line-height:1.75}
.body li{line-height:1.75}
footer{font-size:13px;line-height:1.7}
.body,.note,.ai-note,.meta,.refs,ol.log p,footer,.lead{font-feature-settings:"palt"}
@media (max-width:520px){body{font-size:15.5px}.body{font-size:14.5px}}
</style>
<meta name="description" content="浄土真宗聖教ノートの用語集。本文・書き下しに出てくる語の説明と、その語が出てくる段。">
</head>
<body>
<div class="wrap">
  <div class="site"><b><a href="index.html" style="color:inherit;text-decoration:none">浄土真宗聖教ノート</a></b><span>校閲中</span></div>

  <header class="top">
    <h1>用語集</h1>
    <div class="lead">
      <p>各経のページで、本文・書き下しの語に点線が付いているものは、タップすると説明が出ます。ここではその語をまとめ、出てくる段を示します。</p>
      <p class="note">点線は、各段の本文と書き下しのそれぞれで、語ごとに最初の一回だけ付けています。同じ段の中で二回目からは付きません。一字の語には付けていません。</p>
      <p class="note">用語の説明は、AI（Claude）が、このサイトに収録した経の本文と仏教についての一般的な知識をもとに生成したものです。特定の辞典や註釈書を参照・引用したものではありません。くわしくは「<a href="hanrei.html">凡例</a>」をご覧ください。</p>
    </div>
  </header>

  <nav class="kana" id="kana" aria-label="五十音"></nav>
  <dl class="terms" id="terms"></dl>

  <footer>
    <p>誤りや、説明について検討が必要と思われる箇所がありましたら、「<a href="https://docs.google.com/forms/d/e/1FAIpQLSc5RfL1Fe6LmxCJ-X9FJDtBvTU20oiEQHAJYy-350Z-IsOZQQ/viewform" target="_blank" rel="noopener">ご指摘・ご意見</a>」フォームからお知らせください。</p>
    <p>このサイトの内容は <a href="https://creativecommons.org/licenses/by-nc-sa/4.0/deed.ja">CC BY-NC-SA 4.0</a> で公開しています。</p>
  </footer>
</div>
<script>
const T = __TERMS__;
const esc=s=>String(s).replace(/&/g,'&amp;').replace(/</g,'&lt;');
const ROW=['あ','か','さ','た','な','は','ま','や','ら','わ'];
const rowOf=r=>{const c=(r||'').normalize('NFD')[0]||'';const o='あかさたなはまやらわ'.split('');const b=['あ','か','さ','た','な','は','ま','や','ら','わ','ん'];for(let i=o.length-1;i>=0;i--)if(c>=b[i])return o[i];return 'あ'};
T.sort((a,b)=>a.reading.localeCompare(b.reading,'ja'));
const seen={};let h='';
T.forEach(t=>{const row=rowOf(t.reading);const anchor=!seen[row]?' data-row="'+row+'"':'';seen[row]=seen[row]||t.id;
  const by={};t.refs.forEach(r=>{(by[r.s]=by[r.s]||{p:r.p,n:[]}).n.push(r.n)});
  const refs=Object.keys(by).map(s=>'<div><b>'+esc(s)+'</b>'+by[s].n.map(n=>'<a href="'+by[s].p+'#dan'+String(n).padStart(2,'0')+'">段'+n+'</a>').join('')+'</div>').join('');
  h+='<div class="entry" id="'+t.id+'"'+anchor+'><dt>'+esc(t.term)+'<small>'+esc(t.reading)+'</small></dt>'+
     '<dd class="body">'+esc(t.body)+'</dd>'+
     (t.sanskrit?'<dd class="meta">梵語：'+esc(t.sanskrit)+'（大正蔵の脚注による）</dd>':'')+
     (t.variants.length?'<dd class="meta">別の書き方：'+t.variants.map(esc).join('・')+'</dd>':'')+
     '<dd class="meta">説明：AI（Claude）による生成'+(t.status==='確認済み'?'・編者確認済み':'')+'</dd>'+
     '<dd class="refs">'+(refs||'<span class="meta">いま収録している段には出てきません。</span>')+'</dd></div>';});
document.getElementById('terms').innerHTML=h;
document.getElementById('kana').innerHTML=ROW.map(r=>seen[r]?'<a href="#'+seen[r]+'">'+r+'</a>':'<span style="color:var(--rule)">'+r+'</span>').join('');
if(location.hash){const e=document.getElementById(location.hash.slice(1));if(e)e.scrollIntoView();}
</script>
</body>
</html>
