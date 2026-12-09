<!doctype html>
<html lang="ja">
<head>
<meta charset="utf-8">
<meta name="robots" content="noindex,nofollow,noarchive">
<meta name="viewport" content="width=device-width,initial-scale=1,viewport-fit=cover">
<title>__TITLE__</title>
<link rel="preconnect" href="https://fonts.googleapis.com">
<link rel="preconnect" href="https://fonts.gstatic.com" crossorigin>
<link rel="stylesheet" href="https://fonts.googleapis.com/css2?family=Zen+Old+Mincho:wght@400;700&family=Zen+Kaku+Gothic+New:wght@400;500&display=swap">
<style>
/* 本文先行（2026-10-25）：本文だけのページ。三部経のページと同じ体裁で、層は本文のみ */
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
.site{display:flex;justify-content:space-between;align-items:baseline;padding-block:20px 14px;border-bottom:1px solid var(--rule);font-size:13px}
.site b{font-family:var(--f-text);font-size:17px;font-weight:700;letter-spacing:.06em}
.site span{color:var(--muted)}
header.sutra{padding-block:36px 20px;display:grid;gap:6px}
.crumb{font-size:12px;color:var(--muted);letter-spacing:.06em;display:flex;flex-wrap:wrap;gap:2px 6px;align-items:baseline}.crumb a{color:var(--muted);text-decoration:none}.crumb a:hover{color:var(--accent);text-decoration:underline}.crumb .sep{opacity:.6}
h1{font-family:var(--f-text);font-size:clamp(28px,6vw,38px);font-weight:700;margin:0;letter-spacing:.08em}
.full{font-family:var(--f-text);margin:0;letter-spacing:.04em}
.by{font-family:var(--f-text);color:var(--muted);margin:0;letter-spacing:.06em}
.only{margin:14px 0 0;padding:12px 16px;border:1px solid var(--rule);border-left:3px solid var(--accent);border-radius:4px;font-size:13.5px;color:var(--ink);display:grid;gap:4px}
.only b{font-weight:500;color:var(--accent)}
.only p{margin:0}.only ul{margin:0;padding-left:1.2em}
details.about{margin-top:10px;font-size:14px}details.about summary{cursor:pointer;color:var(--accent);font-size:13px}details.about .lead{font-family:var(--f-text);line-height:2;margin:10px 0 6px}details.about .lead-note{font-size:12px;color:var(--muted);margin:0}
.dnote a{color:var(--accent)}
mark.hl{background:none;color:inherit;text-decoration:underline;text-decoration-thickness:2px;text-decoration-color:var(--accent);text-underline-offset:6px}
.dnote{margin:0;font-size:12.5px;color:var(--muted);border-left:2px solid var(--rule);padding-left:10px}
.kan.empty{font-family:var(--f-ui);font-size:13px;color:var(--muted);letter-spacing:0}
.colo{margin-top:28px;font-size:13px;color:var(--muted)}.colo h3{font-size:12px;color:var(--ink);letter-spacing:.1em;margin:0 0 6px}.colo p{margin:0 0 6px}.colo .kan{font-size:15px;line-height:1.9;color:var(--muted)}
.controls{display:flex;flex-wrap:wrap;gap:10px 18px;align-items:center;padding-block:14px;border-block:1px solid var(--rule);margin-top:18px;font-size:13px;position:sticky;top:env(safe-area-inset-top,0px);background:var(--paper);z-index:2}
.seg{display:inline-flex;border:1px solid var(--rule);border-radius:4px;overflow:hidden}
.seg button{font:inherit;border:0;background:transparent;color:var(--muted);padding:4px 12px;cursor:pointer}
.seg button+button{border-left:1px solid var(--rule)}
.seg button[aria-pressed="true"]{background:var(--ink);color:var(--paper)}
.seg button:focus-visible,#jump:focus-visible{outline:2px solid var(--accent);outline-offset:2px}
#jump{font:inherit;font-size:13px;color:var(--ink);background:var(--paper);border:1px solid var(--rule);border-radius:4px;padding:3px 6px;max-width:14em}
.tocd summary{cursor:pointer;font-size:13px;color:var(--muted);padding-block:12px}
nav.toc{font-size:13px;padding-bottom:18px;border-bottom:1px solid var(--rule)}
nav.toc ol{list-style:none;margin:0;padding:0;columns:2;column-gap:24px}
nav.toc li{break-inside:avoid}
nav.toc a{text-decoration:none;color:var(--ink);display:flex;gap:8px;padding:2px 0}
nav.toc a span{color:var(--muted);font-variant-numeric:tabular-nums;min-width:2.4em}
nav.toc .bun{display:block;color:var(--muted);font-size:11px;letter-spacing:.1em;margin-top:8px}
.jh{font-family:var(--f-text);font-size:15px;color:var(--muted);letter-spacing:.1em;margin:36px 0 0;padding-bottom:6px;border-bottom:1px solid var(--rule)}
section.dan{padding-block:26px 22px;border-bottom:1px solid var(--rule);scroll-margin-top:90px;display:grid;gap:12px}
.dh{display:flex;flex-wrap:wrap;gap:4px 12px;align-items:baseline}
.dh .no{font-size:12px;color:var(--accent);font-variant-numeric:tabular-nums;letter-spacing:.06em}
.dh h2{font-family:var(--f-text);font-size:18px;margin:0;font-weight:700}
.dh h2.auto{font-weight:400;color:var(--muted);font-size:15px}
.dh .ref{width:100%;font-size:12px;color:var(--muted)}.dh .ref a{color:inherit;text-underline-offset:2px}.dh .ref a:hover{color:var(--accent)}
.kan{font-family:var(--f-text);font-size:18px;line-height:2.1;letter-spacing:.08em;margin:0;overflow-wrap:anywhere}
.kan{white-space:pre-line}
.foot{display:flex;flex-wrap:wrap;justify-content:space-between;gap:8px 16px;font-size:12.5px}
.foot .st{color:var(--muted)}
a.report{font-size:12px;color:var(--muted);text-underline-offset:3px}
.all{display:none;padding-block:20px}
[data-mode="all"] .all{display:block}
[data-mode="all"] .dans,[data-mode="all"] .tocd,[data-mode="all"] #jump{display:none}
.all .kan p{margin:0 0 1em}
.all sup{font-family:var(--f-ui);font-size:10px;color:var(--accent);margin-right:4px;vertical-align:.6em;letter-spacing:0}
footer.src{padding-top:32px;font-size:12.5px;color:var(--muted);display:grid;gap:8px}
footer.src h3{font-size:12px;color:var(--ink);margin:0;letter-spacing:.1em}
footer.src p{margin:0}
@media (max-width:520px){nav.toc ol{columns:1}.kan{font-size:17px}}
@media (prefers-reduced-motion:no-preference){html{scroll-behavior:smooth}}
</style>
</head>
<body>
<div class="wrap" id="root" data-mode="dan">
  <div class="site"><b><a href="index.html" style="color:inherit;text-decoration:none">浄土真宗聖教ノート</a></b><span>本文のみ</span></div>
  <header class="sutra">
    <nav class="crumb" aria-label="パンくずリスト"><a href="index.html">トップ</a><span class="sep">›</span>__CRUMB__<span class="sep">›</span><span aria-current="page">__TITLE__</span></nav>
    <h1>__TITLE__</h1>
    <p class="full" id="full"></p>
    <p class="by" id="by"></p>
    <details class="about" id="about" hidden><summary>この聖教について</summary><p class="lead" id="lead"></p><p class="lead-note">説明：AI（Claude）による生成　／　本文・段の分け方などは<a href="hanrei.html#h-honbun">凡例</a>へ</p></details>
    <div class="only" role="note"><p><b>本文のみ・書き下し準備中</b></p><ul id="notes"></ul></div>
  </header>
  <div class="controls" role="group" aria-label="表示の切り替え">
    <span class="seg"><button type="button" data-mode="dan" aria-pressed="true">段ごと</button><button type="button" data-mode="all" aria-pressed="false">通して読む</button></span>
    <select id="jump" aria-label="段へ移動"><option value="">段へ移動…</option></select>
  </div>
  <details class="tocd" id="tocd"><summary>段の目次</summary><nav class="toc" aria-label="段の目次"><ol id="toc"></ol></nav></details>
  <main class="dans" id="dans"></main>
  <div class="all" id="all"><div class="kan" id="all-k"></div></div>
  <section class="colo" id="colo" hidden><h3>底本の奥書・刊記など（本文には入れていないもの）</h3><div id="colo-b"></div></section>
  <footer class="src">
    <h3>出典と状態</h3>
    <p id="srcline"></p>
    <p>状態：全段 検証段階0（校閲中）。本文は CBETA 版のままで、編者による原典との照合はこれからです。</p>
    <p>ご指摘があれば速やかに対応します。各段の「この段の誤りを報告」からお知らせください。</p>
  </footer>
<!--SITEFOOT--><!--/SITEFOOT-->
</div>
<script>
const S = __META__;
const D = __DATA__;
const REPORT='https://docs.google.com/forms/d/e/1FAIpQLSc5RfL1Fe6LmxCJ-X9FJDtBvTU20oiEQHAJYy-350Z-IsOZQQ/viewform?usp=pp_url&entry.798515969=';
const TNO=S.taisho.no, TVOL=S.taisho.vol, CAN=S.taisho.canon||'T';
const tl=r=>{const m=r.match(/^(\d+)([abc]\d\d)/);return m[1].padStart(4,'0')+m[2]};
const sat=r=>'https://21dzk.l.u-tokyo.ac.jp/SAT2018/T'+TNO+'_.'+TVOL+'.'+tl(r)+'.html';
const cb=r=>'https://cbetaonline.dila.edu.tw/zh/'+CAN+TVOL+'n'+TNO+'_p'+tl(r);
const CANON=CAN==='X'?'卍新纂續藏經':'大正新脩大藏經', CSH=CAN==='X'?'続蔵':'大正蔵';
const mk=(t,hl)=>{if(!hl||!hl.length)return esc(t);let o='',p=0;for(const [a,b] of hl){o+=esc(t.slice(p,a))+'<mark class="hl">'+esc(t.slice(a,b))+'</mark>';p=b}return o+esc(t.slice(p))};
const ibh=d=>d.ib&&d.ib.length?'<p class="dnote">顕浄土真実教行証文類の '+d.ib.map(x=>'<a href="'+x[1]+'">'+esc(x[0])+'</a>').join('、')+' に引かれる（印の所）。</p>':(d.dn?'<p class="dnote">'+esc(d.dn)+'</p>':'');
const esc=s=>s.replace(/&/g,'&amp;').replace(/</g,'&lt;');
const J=Object.keys(S.juans).length>1;
document.getElementById('full').textContent=S.full_title;
document.getElementById('by').textContent=S.translator;
document.getElementById('srcline').textContent='本文：『'+CANON+'』第'+(+TVOL)+'巻 No.'+(+TNO)+' '+S.full_title+(S.juans_label||'')+'（CBETA 版、CC BY-NC-SA 4.0）。句読点は CBETA 版により、新式の記号（？！：；——《》など）は除いて句点・読点に改めた。';
if(S.about){document.getElementById('lead').textContent=S.about;document.getElementById('about').hidden=false}
document.getElementById('notes').innerHTML=(S.notices||[]).map(x=>'<li>'+esc(x)+'</li>').join('');
if(S.colophon&&S.colophon.length){document.getElementById('colo-b').innerHTML=S.colophon.map(c=>'<p>'+esc(c.note)+'（大正蔵 '+esc(c.ref)+'）</p><p class="kan verse">'+esc(c.text)+'</p>').join('');document.getElementById('colo').hidden=false}
const toc=document.getElementById('toc'),dans=document.getElementById('dans'),jump=document.getElementById('jump'),allk=document.getElementById('all-k');
let lastJ=null,th='',dh='',ah='',jh='';
const jname=j=>(S.juans[j]&&S.juans[j].title)||('巻'+j);
for(const d of D){
  const id=d.id;
  if(J&&d.juan!==lastJ){th+='<li><span class="bun">'+esc(jname(d.juan))+'</span></li>';dh+='<h3 class="jh">'+esc(jname(d.juan))+'</h3>';ah+='<h3 class="jh">'+esc(jname(d.juan))+'</h3>';jh+='<optgroup label="'+esc(jname(d.juan))+'">';lastJ=d.juan}
  th+='<li><a href="#'+id+'"><span>'+d.no+'</span>'+esc(d.title)+'</a></li>';
  jh+='<option value="'+id+'">'+d.no+'　'+esc(d.title)+'</option>';
  dh+='<section class="dan" id="'+id+'"><div class="dh"><span class="no">段'+d.no+'</span><h2'+(d.heading?'':' class="auto"')+'>'+esc(d.title)+'</h2>'
    +'<span class="ref">'+(d.taisho.ref?CSH+' 第'+(+TVOL)+'巻 '+esc(d.taisho.ref)+(CAN==='T'?'　<a href="'+sat(d.taisho.ref)+'" target="_blank" rel="noopener">SAT</a>':'')+'　<a href="'+cb(d.taisho.ref)+'" target="_blank" rel="noopener">CBETA</a>':'')+(d.hp?'　／　註釈版七祖篇 '+esc(d.hp)+'頁':'')+'</span></div>'
    +ibh(d)
    +(d.text?'<p class="kan'+(d.verse?' verse':'')+'">'+mk(d.text,d.hl)+'</p>':'<p class="kan empty">（大正蔵の本文にこの段に当たる文はありません）</p>')
    +'<div class="foot"><span class="st">本文のみ　検証段階0（校閲中）</span><a class="report" href="'+REPORT+encodeURIComponent(id)+'" target="_blank" rel="noopener">この段の誤りを報告</a></div></section>';
  if(d.text)ah+='<p style="white-space:pre-line"><sup>'+d.no+'</sup>'+mk(d.text,d.hl)+'</p>';
}
toc.innerHTML=th;dans.innerHTML=dh;allk.innerHTML=ah;jump.insertAdjacentHTML('beforeend',jh);
jump.addEventListener('change',()=>{if(jump.value){location.hash=jump.value;jump.value=''}});
const root=document.getElementById('root');
document.querySelectorAll('.seg button').forEach(b=>b.addEventListener('click',()=>{root.dataset.mode=b.dataset.mode;document.querySelectorAll('.seg button').forEach(x=>x.setAttribute('aria-pressed',x===b?'true':'false'));try{localStorage.setItem('hb-mode',b.dataset.mode)}catch(_){}}));
try{const m=localStorage.getItem('hb-mode');if(m==='all'&&!location.hash)document.querySelector('.seg button[data-mode="all"]').click()}catch(_){}
try{if(matchMedia('(min-width:721px)').matches&&D.length<=80)document.getElementById('tocd').open=true}catch(_){}
</script>
</body>
</html>
