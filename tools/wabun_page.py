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


def ruby(s):
    """エスケープ済みの文字列の 漢字《よみ》 を <ruby> にする"""
    def rep(m):
        base, rt = (m.group(1), m.group(2)) if m.group(1) else (m.group(3), m.group(4))
        return '<ruby>' + base + '<rt>' + rt + '</rt></ruby>'
    return KANJI_RUN.sub(rep, s)


def paras(s):
    return ''.join('<p>' + line + '</p>' for line in s.split('\n') if line.strip())


def mark_notes(text_esc, notes, did):
    """本文（エスケープ済み）に注の印を付ける"""
    for k, nt in enumerate(notes, 1):
        w = e(nt.get('w', ''))
        cls = 'nref dq' if nt.get('dq') else 'nref'
        ref = '<a class="' + cls + '" href="#n-' + did + '-' + str(k) + '" id="r-' + did + '-' + str(k) + '">' + str(k) + '</a>'
        if w and w in text_esc:
            i = text_esc.index(w) + len(w)
            head = text_esc[:i - len(w)]
            body = ('<span class="dq">' + w + '</span>') if nt.get('dq') else w
            text_esc = head + body + ref + text_esc[i:]
    return text_esc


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
.about{font-size:14.5px;line-height:1.85;margin:14px 0 0}
.about small{display:block;color:var(--muted);font-size:12px;margin-top:4px}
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
[data-hide-y] .Ly,[data-hide-k] .Lk,[data-hide-n] .Ln,[data-hide-c] .Lc{display:none}
footer.src{padding-top:28px;font-size:13px;color:var(--muted);display:grid;gap:8px;line-height:1.7}
footer.src h3{font-size:12px;color:var(--ink);margin:0;letter-spacing:.1em}
footer.src p{margin:0}
.foot{display:flex;justify-content:flex-end;font-size:12.5px}.foot .report{color:var(--muted)}
@media (max-width:520px){.yomi{font-size:16.5px}.kan{font-size:16px}body{font-size:15.5px}section.dan .layer{padding:12px 12px 14px;margin-inline:-4px}}
@media print{section.dan .layer{background:none!important;border:0;padding:0}.controls{display:none}}
'''

SCRIPT = r'''
<script>
(function(){
  var root=document.getElementById('root');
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

FORM = 'https://docs.google.com/forms/d/e/1FAIpQLSc5RfL1Fe6LmxCJ-X9FJDtBvTU20oiEQHAJYy-350Z-IsOZQQ/viewform'


def render(sut, recs):
    src = sut['source']
    koma_url = lambda k: 'https://dl.ndl.go.jp/pid/' + src['pid'] + '/1/' + str(k)
    ndq = sum(1 for r in recs for n in r.get('notes', []) if n.get('dq'))
    o = []
    o.append('<!doctype html>\n<html lang="ja">\n<head>\n<meta charset="utf-8">\n'
             '<meta name="viewport" content="width=device-width,initial-scale=1">\n'
             '<meta name="robots" content="noindex,nofollow">\n'
             '<title>' + e(sut['title']) + '</title>\n'
             '<link rel="preconnect" href="https://fonts.googleapis.com"><link rel="preconnect" href="https://fonts.gstatic.com" crossorigin>\n'
             '<link href="https://fonts.googleapis.com/css2?family=Zen+Kaku+Gothic+New:wght@400;500;700&family=Zen+Old+Mincho:wght@400;700&display=swap" rel="stylesheet">\n'
             '<style>' + CSS + '</style>\n</head>\n<body>\n<div class="wrap" id="root" data-ruby="on">\n')
    o.append('  <div class="site"><b><a href="/" style="color:inherit;text-decoration:none">浄土真宗聖教ノート</a></b><span>試作</span></div>\n')
    o.append('  <header class="sutra">\n'
             '    <nav class="crumb"><a href="/" style="color:inherit">トップ</a><span>›</span><a href="/#' + sut.get('crumb_hid','h-nihon') + '" style="color:inherit">' + e(sut.get('crumb_group','七高僧のうち日本の二祖')) + '</a><span>›</span><span>' + e(sut['crumb']) + '</span></nav>\n'
             '    <h1>' + e(sut['title']) + '</h1>\n'
             '    <p class="by">' + e(sut['author']) + '</p>\n')
    if sut.get('about'):
        o.append('    <p class="about">' + e(sut['about']) + '<small>説明：AI（Claude）による生成</small></p>\n')
    if sut.get('notices'):
        o.append('    <ul class="notices">' + ''.join('<li>' + e(x) + '</li>' for x in sut['notices']) + '</ul>\n')
    _rel = sut.get('related') or []
    _ps = os.environ.get('ARC_PUBLISH')  # 段階公開：まだ出していない作品へのリンクは出さない
    if _ps:
        _rel = [r for r in _rel if r['href'].split('.html')[0] in _ps.split(',')]
    if _rel:
        o.append('    <ul class="notices related"><li>別本・関連：' + ' ／ '.join('<a href="' + e(r['href']) + '">' + e(r['label']) + '</a>' for r in _rel) + '</li></ul>\n')
    o.append('    <p class="legend"><span class="dq">赤字</span>は要確認（版面の読みに自信がない所など）。'
             + ('このページでは ' + str(ndq) + ' か所。' if ndq else 'このページでは なし。') + '小さな数字は注。</p>\n')
    o.append('  </header>\n')
    o.append('  <div class="controls">'
             '<label class="chk"><input type="checkbox" data-k="k" checked>本文</label>'
             '<label class="chk"><input type="checkbox" data-k="y" checked>' + e(sut.get('yomi_label','現代仮名')) + '</label>'
             '<label class="chk"><input type="checkbox" data-k="ruby" checked>ふりがな</label>'
             '<label class="chk"><input type="checkbox" data-k="n" checked>注</label>'
             '<label class="chk"><input type="checkbox" data-k="c" checked>メモ</label></div>\n')
    for r in recs:
        did = r['id']
        notes = r.get('notes', [])
        kan = mark_notes(e(r['text']), notes, did)
        o.append('  <section class="dan" id="' + did + '">\n'
                 '    <div class="dh"><span class="no">段' + str(r['no']) + '</span><h2>' + e(r['title']) + '</h2>'
                 '<span class="ref">' + e(src['short']) + ' p.' + e(r['page']) + '・<a href="' + koma_url(r['koma']) + '" target="_blank" rel="noopener">コマ' + str(r['koma']) + '</a></span></div>\n')
        o.append('    <div class="layer Lk"><div class="lab">本文（底本どおり）</div><div class="kan">' + paras(kan) + '</div></div>\n')
        if r.get('yomi'):
            o.append('    <div class="layer Ly"><div class="lab">' + e(sut.get('yomi_label_long','現代仮名（読みやすい形・試作）')) + '</div><div class="yomi">' + paras(ruby(e(r['yomi']))) + '</div></div>\n')
        if notes:
            lis = []
            for k, nt in enumerate(notes, 1):
                cls = ' class="dq"' if nt.get('dq') else ''
                lis.append('<li id="n-' + did + '-' + str(k) + '"' + cls + '><a class="back" href="#r-' + did + '-' + str(k) + '">' + str(k) + '</a><span>' + e(nt['t']) + '</span></li>')
            o.append('    <div class="layer Ln"><div class="lab">注</div><ol class="notes">' + ''.join(lis) + '</ol></div>\n')
        memo = r.get('memo') or ''
        o.append('    <div class="layer Lc"><div class="lab">メモ（編者個人の理解）</div>'
                 + ('<div class="yomi">' + paras(e(memo)) + '</div>' if memo else '<p class="com">まだありません。</p>') + '</div>\n')
        o.append('    <div class="foot"><a class="report" href="' + FORM + '" target="_blank" rel="noopener">この段の誤りを報告</a></div>\n'
                 '  </section>\n')
    o.append('  <footer class="src">\n    <h3>本文の出典</h3>\n'
             '    <p>' + e(src['citation']) + '　<a href="' + koma_url(src['koma']) + '" target="_blank" rel="noopener">国立国会図書館デジタルコレクション</a>（DOI ' + e(src['doi']) + '、コマ' + str(src['koma']) + '）。</p>\n'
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
            with open(os.path.join(root, 'data', sid, did.split('-')[1] + '.json'), encoding='utf-8') as f:
                recs.append(json.load(f))
        out = os.path.join(root, sut['page'])
        with open(out, 'w', encoding='utf-8', newline='\n') as f:
            f.write(render(sut, recs))
        print(out)
