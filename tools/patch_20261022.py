"""2026-10-22 三部経のひな形の修正（慈海さんの修正指示 1・2・3・8）。2度流しても同じ。
python3 tools/patch_20261022.py   （site で）
 1 注のリンク：本文の異同の番号と本文の該当箇所を双方向に結ぶ。飛んだ先は上から3分の1に止め、青い枠で2.5秒示す。
 2 層の順番：本文 → 本文の異同 → 書き下し → 各派の読み → メモ（切り替え欄も同じ並び）。
 3 ルビ：ルビが親字より長くても親字の間を空けない。
 8 スマホ：切り替え欄は「段ごと・通して読む・ルビ・本文・書き下し」だけ出し、ほかは「その他」でたたむ。
"""
import os, sys
T = os.path.join(os.path.dirname(os.path.abspath(__file__)), 'templates')
MARK = '/* 2026-10-22 */'

CSS = MARK + r'''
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
'''

JS = r'''<script>/* 2026-10-22 注のリンクの印・切り替え欄の「その他」 */(()=>{let ht;const hc=()=>{clearTimeout(ht);document.querySelectorAll('.hit').forEach(x=>x.classList.remove('hit'))};
document.addEventListener('click',e=>{hc();const a=e.target.closest('a.nref,a.back');if(!a)return;const t=document.getElementById(a.getAttribute('href').slice(1));if(t){t.classList.add('hit');ht=setTimeout(hc,2500)}});
const m=document.querySelector('.controls .more');if(m)m.addEventListener('click',()=>{const c=m.closest('.controls');const o=c.classList.toggle('open');m.setAttribute('aria-expanded',o);m.textContent=o?'閉じる':'その他'});})();</script>
</body>'''

FN = r'''const nr=(s,id)=>{const seen=new Set();return s.replace(/(\d+)(q?)/g,(m,n,q)=>{const f=!seen.has(n);seen.add(n);return '<a class="nref'+(q?' qkn':'')+'"'+(f?' id="'+id+'-r'+n+'"':'')+' href="#'+id+'-n'+n+'" title="本文の異同 '+n+'へ">'+n+'</a>'}).replace(//g,'<span class="qk">').replace(//g,'</span>')};
const vli=(x,i,id,d)=>{const n=i+1,has=(d.vr||[]).includes(n),kc=d.vk===n;return '<li id="'+id+'-n'+n+'"'+(kc?' class="kcn"':'')+'>'+(has?'<a class="back" href="#'+id+'-r'+n+'" title="本文の該当箇所へ">'+n+'</a>':'<span class="nn">'+n+'</span>')+'<span>'+esc(x)+'</span></li>'};
const paras='''

def patch(path):
    t = open(path, encoding='utf-8').read()
    if MARK in t:
        print('済', os.path.basename(path)); return
    def rep(old, new, count=1):
        nonlocal t
        n = t.count(old)
        assert n == count, (os.path.basename(path), old[:70], n)
        t = t.replace(old, new)
    # 3・1 CSS（</head> の直前の最後の <style> の後ろに足す）
    rep('</head>', '<style>' + CSS + '</style>\n</head>')
    # 8・2 切り替え欄
    L = {k: f'    <label class="chk{c}"><input type="checkbox" id="c-{k}" data-l="{k}" checked>{n}</label>\n'
         for k, c, n in [('k', '', '本文'), ('y', '', '書き下し'), ('v', ' only-dan', '異同'), ('w', ' only-dan', '各派の読み'), ('c', ' only-dan', 'メモ')]}
    old = L['k'] + L['y'] + L['v'] + L['w'] + L['c'] + '    <label class="chk"><input type="checkbox" id="c-g" checked>用語</label>\n    <select id="jump" class="only-dan" aria-label="段へ移動"><option value="">段へ移動…</option></select>\n'
    new = (L['k'] + L['v'].replace('only-dan', 'only-dan opt') + L['y'] + L['w'].replace('only-dan', 'only-dan opt') + L['c'].replace('only-dan', 'only-dan opt')
           + '    <label class="chk opt"><input type="checkbox" id="c-g" checked>用語</label>\n    <select id="jump" class="only-dan opt" aria-label="段へ移動"><option value="">段へ移動…</option></select>\n'
           + '    <button type="button" class="more" aria-expanded="false">その他</button>\n')
    rep(old, new)
    # 2 段の中の層の順番（書き下しの行と本文の異同の行を入れ替える）
    lines = t.split('\n')
    iy = [i for i, l in enumerate(lines) if l.startswith("   '<div class=\"layer Ly\">")]
    iv = [i for i, l in enumerate(lines) if l.startswith("   '<div class=\"layer Lv\">")]
    assert len(iy) == 1 and len(iv) == 1 and iv[0] == iy[0] + 1, (iy, iv)
    lines[iy[0]], lines[iv[0]] = lines[iv[0]], lines[iy[0]]
    t = '\n'.join(lines)
    # 1 注の番号
    rep("const paras=", FN)
    rep("<div class=\"kan\">'+kl(tm(esc(d.kt||d.k)))+'</div></div>'", "<div class=\"kan\">'+nr(kl(tm(esc(d.kd||d.kt||d.k))),id)+'</div></div>'")
    rep("'<ul class=\"list\">'+d.v.map(x=>'<li>'+esc(x)+'</li>').join('')+'</ul>'", "'<ul class=\"list vn\">'+d.v.map((x,i)=>vli(x,i,id,d)).join('')+'</ul>'")
    rep('</body>', JS)
    open(path, 'w', encoding='utf-8', newline='\n').write(t)
    print('直した', os.path.basename(path))

for s in ['daikyo', 'kangyo', 'amida']:
    patch(os.path.join(T, s + '.tpl'))
