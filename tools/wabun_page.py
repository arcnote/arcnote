#!/usr/bin/env python3
"""和文の作品（刊本の版面から起こしたもの）のページを data/<ID>/ から作る（2026-10-31、一枚起請文から）。
build.py から呼ばれる。sutra.json の kind が "wabun" の作品が対象。

一段のデータ（data/<ID>/NN.json）：
  id, sutra, n, no, title, page（底本の頁）, koma（国会図書館のコマ）, text（第1層：底本どおり）,
  yomi（第2層：現代仮名遣いの読みやすい形。ルビは 漢字《よみ》／｜範囲《よみ》）,
  notes（注。{"w": 本文の語句, "t": 注の文, "dq": 要確認なら true}。w は本文の最初に出る所に印を付ける）,
  verification, made, memo
"""
import html, json, os, re

KANJI_RUN = re.compile(r'｜([^《｜]+)《([^》]+)》|([㐀-鿿豈-﫿々〆]+)《([^》]+)》')


def ids(root):
    out = []
    d = os.path.join(root, 'data')
    for w in sorted(os.listdir(d)):
        p = os.path.join(d, w, 'sutra.json')
        if os.path.exists(p):
            with open(p, encoding='utf-8') as f:
                if json.load(f).get('kind') == 'wabun':
                    out.append(w)
    return out


def e(s):
    return html.escape(s or '', quote=False)


def caution(sut):
    """内容の確かでない書の断り書き（sutra.json の caution。2026-12-27 編者）。各巻のページと書全体の一覧に、枠で囲んで出す"""
    c = sut.get('caution')
    if not c:
        return ''
    return ('<div class="caution" role="note" style="border:2px solid #b3261e;border-radius:6px;padding:12px 16px;margin:14px 0">'
            '<p style="margin:0 0 4px;font-weight:700;font-size:1.05em">' + e(c['head']) + '</p><p style="margin:0">' + e(c['text']) + '</p></div>')


def yomi_lab(sut):
    # 2026-12-12 「校閲中」の札・見出しをやめた（検証段階.md）。data の（下書き）・（校閲中）は読み替える
    return re.sub(r'（(?:下書き|試作|校閲中)）', '', sut.get('yomi_label_long') or '現代仮名')


def ruby(s):
    """エスケープ済みの文字列の 漢字《よみ》 を <ruby> にする"""
    def rep(m):
        base, rt = (m.group(1), m.group(2)) if m.group(1) else (m.group(3), m.group(4))
        return '<ruby>' + base + '<rt>' + rt + '</rt></ruby>'
    return KANJI_RUN.sub(rep, s)


def title_html(t):
    """題を書名と巻・副題に分けて二段にする（最初の全角空白で切る。2026-11-01）"""
    if '\u3000' in t:
        a, b = t.split('\u3000', 1)
        return e(a) + '<span class="sub">' + e(b) + '</span>'
    return e(t)


WN = re.compile(r'〔([^〔〕\n]*)〕')


def wn(s):
    """〔 〕（割注・小字の注・唱和の句）を少し小さく薄く見せる囲みにする（2026-11-28）"""
    # 2026-12-12 編者：〔？〕（読みの確かでない所）は赤字で出す（確かめ待ち。校閲の赤に数える）
    return WN.sub(lambda m: '<span class="wn q" title="読みが確かでない">〔？〕</span>' if m.group(1) in ('？', '?') else '<span class="wn">〔' + m.group(1) + '〕</span>', s)


def paras(s):
    return ''.join('<p>' + line + '</p>' for line in s.split('\n') if line.strip())


def ryaku_ins(s, spans):
    """段の ryaku／ryaku_y（化身土巻の引文で省かれている所。[始め, 終わり]。2026-12-27 末法灯明記）を、行ごとの差し込みの列にする"""
    out = []
    for a, b in spans or []:
        p = a
        for ln in s[a:b].split('\n'):
            if ln:
                out.append((p, 3, '<span class="ryaku">'))
                out.append((p + len(ln), -1, '</span>'))
            p += len(ln) + 1
    return out


def ryaku(s, spans):
    """エスケープ済みの文に、省かれた所の囲みを付ける（ルビに変える前に使う）"""
    out, last = [], 0
    for pos, _, h in sorted(ryaku_ins(s, spans), key=lambda x: (x[0], x[1])):
        out.append(s[last:pos]); out.append(h); last = pos
    return ''.join(out) + s[last:]


def mark_notes(text_esc, notes, did, rspans=None):
    """本文（エスケープ済み）に注の印を付ける。
    2026-12-07：注の語の位置を先にすべて決めてから、一度に差し込む（それまでは一つずつ差し込んだため、
    前の注の印や赤字の囲みに重なる語の注が見つからず、本文に番号が出ないことがあった）。赤字の囲みは、ほかの囲みと交わらないものだけ"""
    hits = []
    for k, nt in enumerate(notes, 1):
        w = e(nt.get('w', ''))
        i = text_esc.find(w) if w else -1
        if i >= 0:
            hits.append((i, i + len(w), k, bool(nt.get('dq'))))
    spans = []
    for a, b, k, dq in hits:
        if dq and (a, b) not in spans and all(b <= x or a >= y or (x <= a and b <= y) or (a <= x and y <= b) for x, y in spans):
            spans.append((a, b))
    ins = []
    for a, b in spans:
        ins.append((a, 2 - (b - a) / 1e6, '<span class="dq">'))
        ins.append((b, 0, '</span>'))
    for a, b, k, dq in hits:
        ins.append((b, 1 + k / 1e5, '<a class="' + ('nref dq' if dq else 'nref') + '" href="#n-' + did + '-' + str(k) + '" id="r-' + did + '-' + str(k) + '">' + str(k) + '</a>'))
    ins += ryaku_ins(text_esc, rspans)
    ins.sort(key=lambda x: (x[0], x[1]))
    out, last = [], 0
    for pos, _, h in ins:
        out.append(text_esc[last:pos]); out.append(h); last = pos
    out.append(text_esc[last:])
    return ''.join(out)


CSS = r'''
:root{
  --paper:#ffffff; --ink:#1c1c1c; --muted:#6f6f6f; --rule:#e7e7e7; --accent:#284a8a; --mark:#9c3d27; --soft:#f6f6f4; --doubt:#c8102e; --doubt-bg:#fdecee;
  --l-k:#f9f7f1;--l-y:#f4f6f9;--l-v:#f5f5f3;--l-c:#f9f5f1;--l-line:rgba(0,0,0,.05);
  --f-text:"Zen Old Mincho","Hiragino Mincho ProN","Yu Mincho",serif;
  --f-ui:"Zen Kaku Gothic New","Hiragino Sans","Yu Gothic",system-ui,sans-serif;
}
@media (prefers-color-scheme: dark){:root:not([data-theme="light"]){--paper:#161616;--ink:#e9e9e6;--muted:#a3a39f;--rule:#2e2e2c;--accent:#9db4ea;--mark:#e3907a;--soft:#1f1f1e;--doubt:#ff6b7d;--doubt-bg:#3a1a1f;--l-k:#1e1d1a;--l-y:#1b1d21;--l-v:#1d1d1c;--l-c:#201d1b;--l-line:rgba(255,255,255,.06);color-scheme:dark}}
:root[data-theme="dark"]{--paper:#161616;--ink:#e9e9e6;--muted:#a3a39f;--rule:#2e2e2c;--accent:#9db4ea;--mark:#e3907a;--soft:#1f1f1e;--doubt:#ff6b7d;--doubt-bg:#3a1a1f;--l-k:#1e1d1a;--l-y:#1b1d21;--l-v:#1d1d1c;--l-c:#201d1b;--l-line:rgba(255,255,255,.06);color-scheme:dark}
*{box-sizing:border-box}
body{background:var(--paper);color:var(--ink);font-family:var(--f-ui);font-size:16px;line-height:1.8;padding-inline:16px;padding-block:0 72px;margin:0}
.wrap{max-width:46rem;margin:0 auto}
a{color:var(--accent)}
.site{display:flex;justify-content:space-between;align-items:baseline;padding-block:20px 14px;border-bottom:1px solid var(--rule);font-size:13px}
.site b{font-family:var(--f-text);font-size:17px;font-weight:700;letter-spacing:.06em}
.site span{color:var(--muted)}
header.sutra{padding-block:36px 20px;display:grid;gap:6px}
.crumb{font-size:12px;color:var(--muted);letter-spacing:.06em;display:flex;flex-wrap:wrap;gap:2px 6px}
h1{font-family:var(--f-text);font-size:clamp(30px,6vw,40px);font-weight:700;margin:0;letter-spacing:.08em}
.by{font-family:var(--f-text);color:var(--muted);margin:0;letter-spacing:.06em}
ul.notices{margin:14px 0 0;padding:12px 16px 12px 30px;border:1px solid var(--rule);border-radius:6px;font-size:13px;color:var(--muted);line-height:1.75;display:grid;gap:4px}
.legend{font-size:13px;color:var(--muted);margin:10px 0 0;line-height:1.7}
.legend .dq{color:var(--doubt);font-weight:700}
.controls{display:flex;flex-wrap:wrap;gap:10px 18px;align-items:center;padding-block:14px;border-block:1px solid var(--rule);margin-top:18px;font-size:13px;position:sticky;top:0;background:var(--paper);z-index:2;font-feature-settings:"palt"}
.chk{display:inline-flex;gap:5px;align-items:center;color:var(--muted);cursor:pointer}
.chk input{accent-color:var(--accent);margin:0}
section.dan{padding-block:30px 26px;display:grid;gap:14px;border-bottom:1px solid var(--rule)}
section.dan .layer{padding:14px 16px 16px;border-radius:6px;border:1px solid var(--l-line);display:grid;gap:8px}
section.dan .Lk{background:none;border-color:var(--rule)}
section.dan .Ly{background:var(--l-y)}
section.dan .Ln{background:var(--l-v)}
section.dan .Lc{background:var(--l-c)}
.dh{display:flex;flex-wrap:wrap;gap:4px 12px;align-items:baseline}
.dh .no{display:inline-block;font-size:12px;line-height:1.6;color:var(--accent);border:1px solid var(--accent);border-radius:3px;padding:0 7px;letter-spacing:.04em;transform:translateY(-2px)}
.dh h2{font-family:var(--f-text);font-size:20px;margin:0;font-weight:700}
.dh .ref{font-size:12.5px;color:var(--muted)}
.dh .ref a{color:inherit}
.lab{font-size:12px;color:var(--muted);letter-spacing:.08em;border-left:3px solid var(--rule);padding-left:8px;line-height:1.4;font-feature-settings:"palt"}
.kan{font-family:var(--f-text);font-size:17px;line-height:2.2;letter-spacing:.04em;overflow-wrap:anywhere}
.yomi{font-family:var(--f-text);font-size:17.5px;line-height:2.4;margin:0}
.kan p,.yomi p{margin:0 0 .5em}
ruby{position:relative;display:inline-block;line-height:1;text-indent:0}
rt{position:absolute;left:50%;bottom:100%;transform:translateX(-50%);white-space:nowrap;line-height:1.25;padding-bottom:1px;font-family:var(--f-ui);font-size:.5em;color:var(--muted);letter-spacing:0}
[data-ruby="off"] rt{display:none}
a.nref{font-family:var(--f-ui);font-size:10px;color:var(--accent);text-decoration:none;vertical-align:.9em;margin:0 1px;line-height:1;padding:0 1px}
.dq{color:var(--doubt)}
span.dq{background:var(--doubt-bg);border-radius:2px}
a.nref.dq{font-weight:700}
ol.notes{list-style:none;margin:0;padding:0;display:grid;gap:6px;font-size:14px;line-height:1.7}
ol.notes li{display:grid;grid-template-columns:2.2em minmax(0,1fr);gap:4px;padding-left:4px;border-left:1px solid rgba(0,0,0,.1)}
ol.notes li.dq{border-left-color:var(--doubt)}
ol.notes .back{font-size:12px;color:var(--muted);text-decoration:none;text-align:right;padding-right:6px}
ol.notes li.dq .back{color:var(--doubt);font-weight:700}
ol.notes li,a.nref{scroll-margin-top:35vh}
.com{font-size:13.5px;color:var(--muted);margin:0}
#root[data-hide-y] .Ly,#root[data-hide-k] .Lk,#root[data-hide-n] .Ln,#root[data-hide-c] .Lc{display:none}
footer.src{padding-top:28px;font-size:13px;color:var(--muted);display:grid;gap:8px;line-height:1.7}
footer.src h3{font-size:12px;color:var(--ink);margin:0;letter-spacing:.1em}
footer.src p{margin:0}
.foot{display:flex;justify-content:flex-end;font-size:12.5px}.foot .report{color:var(--muted)}
@media (max-width:520px){.yomi{font-size:16.5px}.kan{font-size:16px}body{font-size:15.5px}section.dan .layer{padding:12px 12px 14px;margin-inline:-4px}}
@media print{section.dan .layer{background:none!important;border:0;padding:0}.controls{display:none}}
/* 2026-11-01 三部経・七高僧と同じ仕様に：段ごと／通して読む・段の目次・段へ移動・その他 */
.seg{display:inline-flex;border:1px solid var(--rule);border-radius:4px;overflow:hidden}
.seg button{font:inherit;border:0;background:transparent;color:var(--muted);padding:4px 12px;cursor:pointer}
.seg button+button{border-left:1px solid var(--rule)}
.seg button[aria-pressed="true"]{background:var(--ink);color:var(--paper)}
.seg button:focus-visible,.chk input:focus-visible{outline:2px solid var(--accent);outline-offset:2px}
.controls select{font:inherit;font-size:12.5px;color:var(--muted);background:var(--paper);border:1px solid var(--rule);border-radius:4px;padding:2px 6px;max-width:16em}
.controls .more{display:none;font:inherit;font-size:12.5px;color:var(--muted);background:transparent;border:1px solid var(--rule);border-radius:4px;padding:2px 10px;cursor:pointer}
details.tocd{border-bottom:1px solid var(--rule)}
details.tocd summary{cursor:pointer;list-style:none;display:flex;align-items:center;gap:6px;padding-block:12px;font-size:13px;color:var(--muted);letter-spacing:.06em;user-select:none}
details.tocd summary::-webkit-details-marker{display:none}
details.tocd summary::before{content:"";width:0;height:0;border-left:5px solid currentColor;border-block:4px solid transparent;transition:transform .15s}
details.tocd[open] summary::before{transform:rotate(90deg)}
details.tocd summary:hover{color:var(--accent)}
nav.toc{font-size:13px;padding-block:0 18px}
nav.toc ol{list-style:none;margin:0;padding:0;columns:2;column-gap:24px}
nav.toc li{break-inside:avoid}
nav.toc li.tsec{font-weight:700;padding:8px 0 2px;break-after:avoid}
.sec{font-family:var(--f-text);font-size:clamp(19px,4vw,22px);font-weight:700;letter-spacing:.06em;margin:34px 0 0;padding-top:12px;border-top:2px solid var(--ink)}
.all .sec{font-size:17px;margin:22px 0 6px;border-top:0;padding-top:0}
nav.toc a{text-decoration:none;color:var(--ink);display:flex;gap:8px;padding:2px 0}
nav.toc a span{color:var(--muted);font-variant-numeric:tabular-nums;min-width:2.6em}
.all{display:none;padding-block:28px;gap:28px}
.all .layer{padding:16px 18px;border-radius:6px;border:1px solid var(--l-line);display:grid;gap:8px}
.all .Lk{border-color:var(--rule)}
.all .Ly{background:var(--l-y)}
.all h3{font-size:12px;color:var(--muted);letter-spacing:.1em;font-weight:500;margin:0 0 4px}
.all p{margin:0 0 1em}
.all sup{font-family:var(--f-ui);font-size:10px;color:var(--accent);margin-right:4px;vertical-align:.6em}
#root[data-mode="all"] .all{display:grid}
#root[data-mode="all"] .dans,#root[data-mode="all"] details.tocd,#root[data-mode="all"] .only-dan{display:none}
@media (max-width:520px){nav.toc ol{columns:1}.controls{gap:8px 14px}.controls .opt{display:none}.controls.open .opt{display:inline-flex}.controls.open select.opt{display:inline-block}#root[data-mode="all"] .controls.open .opt.only-dan{display:none}.controls .more{display:inline-block}}
'''

SCRIPT = r'''
<script>
(function(){
  var root=document.getElementById('root');
  document.querySelectorAll('.seg button').forEach(function(b){
    b.addEventListener('click',function(){
      root.setAttribute('data-mode',b.getAttribute('data-mode'));
      document.querySelectorAll('.seg button').forEach(function(x){x.setAttribute('aria-pressed',x===b?'true':'false');});
    });
  });
  var j=document.getElementById('jump');
  if(j)j.addEventListener('change',function(){var t=document.getElementById(j.value);if(t){t.scrollIntoView();history.replaceState(null,'','#'+j.value);}j.value='';});
  var m=document.querySelector('.controls .more');
  if(m)m.addEventListener('click',function(){var c=m.closest('.controls');var o=c.classList.toggle('open');m.setAttribute('aria-expanded',o);m.textContent=o?'閉じる':'その他';});
  try{if(matchMedia('(min-width:721px)').matches){var d=document.getElementById('tocd');if(d)d.open=true;}}catch(_){}
  document.querySelectorAll('.controls input[data-k]').forEach(function(c){
    c.addEventListener('change',function(){
      var k=c.getAttribute('data-k');
      if(k==='ruby'){root.setAttribute('data-ruby',c.checked?'on':'off');return;}
      if(c.checked)root.removeAttribute('data-hide-'+k);else root.setAttribute('data-hide-'+k,'');
    });
  });
})();
</script>
'''


# 2026-12-06 和讃（sutra.json の form が "wasan"）：一首を四行に組み、底本の振り仮名（ruby）を本文に、左訓（sakun）を別の層に出す
WASAN = False
WASAN_CSS = "\n#root[data-hide-s] .Ls{display:none}\nsection.dan .Ls{background:var(--soft)}\n.ku4 p.ku{margin:0}\n.ku4 p.ku+p.ku{padding-left:1em}\nul.sakun{list-style:none;margin:0;padding:0;font-family:var(--f-text);font-size:15px;line-height:1.9}\nul.sakun .sw{font-weight:700;margin-right:.6em}\nul.sakun .sw::after{content:'：';font-weight:400}"


RYAKU_CSS = '\nsection.dan .Li{background:var(--l-v)}\n.ryaku{text-decoration:underline dotted var(--muted) 1.5px;text-underline-offset:.35em}\ndetails.ihon summary{cursor:pointer}\ndetails.ihon ul{margin:8px 0 0;padding:0;list-style:none;display:grid;gap:4px;font-size:14px;line-height:1.7}\ndetails.ihon b{margin-right:.8em}'


def is_ku(r):
    return WASAN and r.get('kind') != 'prose'


def lab(r):
    return r.get('label') or ('段' + str(r['no']))


def apply_ruby(kan, rubies):
    """注の印を付けたあとの本文（エスケープ済み）に、語ごとの振り仮名を前から順に当てる"""
    pos = 0
    for rb in rubies or []:
        w, rt = e(rb.get('w', '')), e(rb.get('r', ''))
        if not w or not rt:
            continue
        i = kan.find(w, pos)
        if i < 0:
            i = kan.find(w)
            if i < 0:
                continue
        rep = '<ruby>' + w + '<rt>' + rt + '</rt></ruby>'
        kan = kan[:i] + rep + kan[i + len(w):]
        pos = i + len(rep)
    return kan


def ku_lines(s):
    return '<div class="ku4">' + ''.join('<p class="ku">' + x + '</p>' for x in s.split('　') if x.strip()) + '</div>'


def tx(r):
    return r['text'].replace('　', '\n') if is_ku(r) else r['text']


def ty(r):
    return (r.get('yomi') or '').replace('　', '\n') if is_ku(r) else (r.get('yomi') or '')


FORM = 'https://docs.google.com/forms/d/e/1FAIpQLSc5RfL1Fe6LmxCJ-X9FJDtBvTU20oiEQHAJYy-350Z-IsOZQQ/viewform'


def render(sut, recs):
    global WASAN
    WASAN = sut.get('form') == 'wasan'
    src = sut['source']
    koma_url = lambda k, pid=None: 'https://dl.ndl.go.jp/pid/' + (pid or src['pid']) + '/1/' + str(k)  # 段の pid：底本が二冊にわたる書（2026-12-27）
    ndq = sum(1 for r in recs for n in r.get('notes', []) if n.get('dq'))
    o = []
    o.append('<!doctype html>\n<html lang="ja">\n<head>\n<meta charset="utf-8">\n'
             '<meta name="viewport" content="width=device-width,initial-scale=1">\n'
             '<meta name="robots" content="noindex,nofollow">\n'
             '<title>' + e(sut['title']) + '</title>\n'
             '<link rel="preconnect" href="https://fonts.googleapis.com"><link rel="preconnect" href="https://fonts.gstatic.com" crossorigin>\n'
             '<link href="https://fonts.googleapis.com/css2?family=Zen+Kaku+Gothic+New:wght@400;500;700&family=Zen+Old+Mincho:wght@400;700&display=swap" rel="stylesheet">\n'
             '<style>' + CSS + (WASAN_CSS if WASAN else '') + (RYAKU_CSS if any(r.get('ihon') or r.get('ryaku') for r in recs) else '') + '</style>\n</head>\n<body>\n<div class="wrap" id="root" data-ruby="on" data-mode="dan">\n')
    o.append('  <div class="site"><b><a href="/" style="color:inherit;text-decoration:none">浄土真宗聖教ノート</a></b></div>\n')
    o.append('  <header class="sutra">\n'
             '    <nav class="crumb"><a href="/" style="color:inherit">トップ</a><span>›</span><a href="/#' + sut.get('crumb_hid','h-nihon') + '" style="color:inherit">' + e(sut.get('crumb_group','七高僧のうち日本の二祖')) + '</a><span>›</span><span>' + e(sut['crumb']) + '</span></nav>\n'
             '    <h1>' + title_html(sut['title']) + '</h1>\n'
             '    <p class="by">' + e(sut['author']) + '</p>\n')
    if sut.get('about'):
        o.append('    <div class="about"><p class="lead">' + e(sut['about']) + '</p>' + caution(sut) + '<p class="lead-note">説明：AI（Claude）による生成</p></div>\n')
    if sut.get('notices'):
        o.append('    <ul class="notices">' + ''.join('<li>' + e(x) + '</li>' for x in sut['notices']) + '</ul>\n')
    _rel = sut.get('related') or []
    _ps = os.environ.get('ARC_PUBLISH')  # 段階公開：まだ出していない作品へのリンクは出さない
    if _ps:
        _rel = [r for r in _rel if r['href'].split('.html')[0] in _ps.split(',')]
    if _rel:
        o.append('    <ul class="notices related"><li>別本・関連：' + ' ／ '.join('<a href="' + e(r['href']) + '">' + e(r['label']) + '</a>' for r in _rel) + '</li></ul>\n')
    if ndq:
        o.append('    <p class="legend"><span class="dq">赤字</span>は要確認（版面の読みに自信がない所など）。このページでは ' + str(ndq) + ' か所。小さな数字は注。</p>\n')
    o.append('  </header>\n')
    o.append('  <div class="controls" role="group" aria-label="表示の切り替え">'
             '<span class="seg"><button type="button" data-mode="dan" aria-pressed="true">段ごと</button><button type="button" data-mode="all" aria-pressed="false">通して読む</button></span>'
             '<label class="chk"><input type="checkbox" data-k="ruby" checked>ルビ</label>'
             '<label class="chk"><input type="checkbox" data-k="k" checked>本文</label>'
             + ('<label class="chk"><input type="checkbox" data-k="s" checked>左訓</label>' if sut.get('form') == 'wasan' else '') +
             ''
             '<label class="chk only-dan opt"><input type="checkbox" data-k="n" checked>注</label>'
             '<label class="chk"><input type="checkbox" data-k="y" checked>' + e(sut.get('yomi_label','現代仮名')) + '</label>'
             '<label class="chk only-dan opt"><input type="checkbox" data-k="c" checked>メモ</label>'
             '<select id="jump" class="only-dan opt" aria-label="段へ移動"><option value="">段へ移動…</option>'
             + ''.join((('<option disabled>― ' + e(r['heading']) + '</option>') if isinstance(r.get('heading'), str) and r['heading'] else '') + '<option value="' + r['id'] + '">' + lab(r) + '　' + e(r['title']) + '</option>' for r in recs) + '</select>'
             '<button type="button" class="more" aria-expanded="false">その他</button></div>\n')
    o.append('  <details class="tocd" id="tocd"><summary>段の目次</summary><nav class="toc" aria-label="段の目次"><ol>'
             + ''.join((('<li class="tsec">' + e(r['heading']) + '</li>') if isinstance(r.get('heading'), str) and r['heading'] else '') + '<li><a href="#' + r['id'] + '"><span>' + lab(r) + '</span>' + e(r['title']) + '</a></li>' for r in recs)
             + '</ol></nav></details>\n  <div class="dans">\n')
    for r in recs:
        did = r['id']
        notes = r.get('notes', [])
        kan = mark_notes(e(r['text']), notes, did, r.get('ryaku'))
        if isinstance(r.get('heading'), str) and r['heading']:  # 2026-11-02 巻の中の見出し（往生要集の大文など）
            o.append('  <h2 class="sec">' + e(r['heading']) + '</h2>\n')
        o.append('  <section class="dan" id="' + did + '">\n'
                 + (('    <span id="' + e(r['old_id']) + '"></span>\n') if r.get('old_id') else '')  # 前の段ID へのリンクのため
                 + ''
                 '    <div class="dh"><span class="no">' + lab(r) + '</span><h2>' + e(r['title']) + '</h2>'
                 '<span class="ref">' + e(src['short']) + ((' p.' + e(r['page'])) if r.get('page') else '') + '・<a href="' + koma_url(r['koma'], r.get('pid')) + '" target="_blank" rel="noopener">コマ' + str(r['koma']) + '</a></span></div>\n')
        o.append('    <div class="layer Lk"><div class="lab">本文（底本どおり）</div><div class="kan">' + (ku_lines(apply_ruby(kan, r.get('ruby'))) if is_ku(r) else paras(wn(apply_ruby(kan, r.get('ruby')) if WASAN else kan))) + '</div></div>\n')
        if notes:
            lis = []
            for k, nt in enumerate(notes, 1):
                cls = ' class="dq"' if nt.get('dq') else ''
                lis.append('<li id="n-' + did + '-' + str(k) + '"' + cls + '><a class="back" href="#r-' + did + '-' + str(k) + '">' + str(k) + '</a><span>' + e(nt['t']) + '</span></li>')
            o.append('    <div class="layer Ln"><div class="lab">注</div><ol class="notes">' + ''.join(lis) + '</ol></div>\n')
        if r.get('ihon'):  # 2026-12-27 底本の校異の割注（末法灯明記）
            o.append('    <div class="layer Li"><details class="ihon"><summary class="lab">本文の異同（底本の割注のまま）　' + str(len(r['ihon'])) + '件</summary><ul>'
                     + ''.join('<li><b>' + e(x['w']) + '</b>' + e(x['t']) + '</li>' for x in r['ihon']) + '</ul></details></div>\n')
        if r.get('sakun'):
            o.append('    <div class="layer Ls"><div class="lab">左訓（語の左の小さな仮名）</div><ul class="sakun">' + ''.join('<li><span class="sw">' + e(x['w']) + '</span>' + wn(e(x['t'])) + '</li>' for x in r['sakun']) + '</ul></div>\n')
        if r.get('yomi'):
            o.append('    <div class="layer Ly"><div class="lab">' + e(yomi_lab(sut)) + '</div><div class="yomi">' + (ku_lines(ruby(e(r['yomi']))) if is_ku(r) else paras(wn(ruby(ryaku(e(r['yomi']), r.get('ryaku_y')))))) + '</div></div>\n')
        memo = r.get('memo') or ''
        o.append('    <div class="layer Lc"><div class="lab">メモ（編者個人の理解）</div>'
                 + ('<div class="yomi">' + paras(e(memo)) + '</div>' if memo else '<p class="com">まだありません。</p>') + '</div>\n')
        o.append('    <div class="foot"><a class="report" href="' + FORM + '" target="_blank" rel="noopener">この段の誤りを報告</a></div>\n'
                 '  </section>\n')
    o.append('  </div>\n  <div class="all">\n'
             '    <div class="layer Lk"><h3>本文（底本どおり）</h3><div class="kan">'
             + ''.join((('<p class="sec">' + e(r['heading']) + '</p>') if isinstance(r.get('heading'), str) and r['heading'] else '') + ''.join('<p>' + ('<sup>' + str(r['no']) + '</sup>' if i == 0 else '') + ln + '</p>' for i, ln in enumerate(x for x in ryaku(e(tx(r)), r.get('ryaku')).split('\n') if x.strip())) for r in recs) + '</div></div>\n'
             '    <div class="layer Ly"><h3>' + e(yomi_lab(sut)) + '</h3><div class="yomi">'
             + ''.join((('<p class="sec">' + e(r['heading']) + '</p>') if isinstance(r.get('heading'), str) and r['heading'] else '') + ''.join('<p>' + ('<sup>' + str(r['no']) + '</sup>' if i == 0 else '') + ruby(ln) + '</p>' for i, ln in enumerate(x for x in ryaku(e(ty(r)), r.get('ryaku_y')).split('\n') if x.strip())) for r in recs) + '</div></div>\n'
             '  </div>\n')
    o.append('  <footer class="src">\n    <h3>出典と状態</h3>\n'
             '    <p>' + e(src['citation']) + '　<a href="' + koma_url(src['koma']) + '" target="_blank" rel="noopener">国立国会図書館デジタルコレクション</a>（DOI ' + e(src['doi']) + '、コマ' + str(src['koma']) + '）。</p>\n'
             '    <p>状態：本文は底本の版面から AI（Claude）が読み取った下書き、' + e(sut.get('yomi_label', '現代仮名')) + 'も AI（Claude）による下書きです。照合前で、編者の確認はこれからです。</p>\n'
             '  </footer>\n')
    o.append('<!--SITEFOOT--><!--/SITEFOOT-->\n</div>\n' + SCRIPT + '</body>\n</html>\n')
    return ''.join(o)


if __name__ == '__main__':
    import sys
    root = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
    for sid in (sys.argv[1:] or ids(root)):
        with open(os.path.join(root, 'data', sid, 'sutra.json'), encoding='utf-8') as f:
            sut = json.load(f)
        recs = []
        for did in sut['dan_ids']:
            with open(os.path.join(root, 'data', sid, did[len(sid) + 1:] + '.json'), encoding='utf-8') as f:
                recs.append(json.load(f))
        out = os.path.join(root, sut['page'])
        with open(out, 'w', encoding='utf-8', newline='\n') as f:
            f.write(render(sut, recs))
        print(out)
