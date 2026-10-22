#!/usr/bin/env python3
"""浄土真宗聖教ノート：段データ（data/）からページ（HTML）を作る。

使い方（サイトのいちばん上のフォルダで）:
    python3 tools/build.py          ページを作り直す
    python3 tools/build.py --check  作り直した結果が今のページと同じかだけを確かめる（書き込まない）

正本は data/ の JSON。HTML は正本から作る「見た目」なので、HTML を直接直さない。
  data/<経>/sutra.json   経ごとの情報（経名・大正蔵番号・分の切れ目・段IDの並び）
  data/<経>/NN.json      一段一ファイル（段ID・番地・本文・書き下し・異同・大正蔵の脚注の梵語と明本の註・各派の読み・メモ・検証段階・作成記録）
  data/glossary.json     用語集（語・読み・別表記・説明・確認の状態）
  data/updated.json      ページごとの最終更新日（フッターを除いた中身が変わったときだけ日付を改める）
  tools/templates/*.tpl  ページのひな形（__DATA__ / __GLOSSARY__ などの所に中身を入れる）
  共通のフッターは、どのページにも <!--SITEFOOT--><!--/SITEFOOT--> を置いておけば、ここで入れる
"""
import json, os, sys, re, html

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
SUTRAS = ['daikyo', 'kangyo', 'amida']


def load(path):
    with open(os.path.join(ROOT, path), encoding='utf-8') as f:
        return json.load(f)


def write(path, text, check, results):
    p = os.path.join(ROOT, path)
    old = open(p, encoding='utf-8').read() if os.path.exists(p) else None
    same = old == text
    results.append((path, same))
    if not check and not same:
        with open(p, 'w', encoding='utf-8', newline='\n') as f:
            f.write(text)


def dan_records(sid):
    sut = load(f'data/{sid}/sutra.json')
    recs = []
    for did in sut['dan_ids']:
        n = did.split('-')[1]
        r = load(f'data/{sid}/{n}.json')
        assert r['id'] == did, (did, r['id'])
        recs.append(r)
    return sut, recs


def to_page_data(r, gl):
    """段データをページ内のJS用の形（短い名前）に直す。順番も今のページに合わせる。"""
    d = {
        'n': r['n'], 't': r['title'], 'kamon': r['kamon'], 'tref': r['taisho']['ref'],
        'hp': r['pages']['chushakuban'], 'op': r['pages']['shinshu_seiten'],
        'k': r['text'], 'y': r['yomi'], 'v': r['variants'],
        'w': [{'h': w['phrase'], 'ai': w['this'], 'hk': w['hongwanji']['text'], 'hp': w['hongwanji']['page'],
               'ot': w['otani']['text'], 'op': w['otani']['page'], 'note': w['note']} for w in r['readings']],
        'c': r['memo'],
    }
    if r.get('footnotes'):
        d['fn'] = [[x['kind'], x['text'], x.get('gloss', '')] for x in r['footnotes']]
    if gl is not None:
        kt = gl.mark(r['text'], kanbun=True)
        yt = gl.mark(r['yomi'], kanbun=False)
        if kt != r['text']:
            d['kt'] = kt
        if yt != r['yomi']:
            d['yt'] = yt
    # 2026-10-22 本文の異同の番号を本文の該当箇所に置く（ページ側で双方向のリンクにする）
    vp = r.get('variant_pos')
    if vp is None:
        vp, st = [], 0
        for v in r['variants']:
            p, st2 = locate_variant(r['text'], v, st)
            if p is None: p, st2 = locate_variant2(r['text'], v, st)
            vp.append(p)
            if p is not None:
                st = st2
    marks = [(p, NOTE_A + str(i + 1) + NOTE_Z) for i, p in enumerate(vp) if p is not None]
    if marks:
        d['kd'] = insert_marks(d.get('kt', r['text']), marks)
        d['vr'] = [i + 1 for i, p in enumerate(vp) if p is not None]
    return d


# ---------------- 本文の異同の番号（2026-10-22） ----------------
# 本文の中の印：  + 番号 (+ q) +   赤字の範囲：  …  。ページ側（nr）でリンクと赤字に置き換える。
NOTE_A, NOTE_Z, RED_A, RED_Z = '\ue010', '\ue011', '\ue012', '\ue013'
_SKIP = set('、。，「」『』〈〉\n\u3000 ')


def _norm(s):
    chars, idx = [], []
    for i, ch in enumerate(s):
        if ch not in _SKIP:
            chars.append(ch); idx.append(i)
    return ''.join(chars), idx


_KJ = str.maketrans('仏来尽寿国弥説発経楽帰声実宝体処応当円竜観歓縁衆真浄恵徳戯悪覚礼万与参伝転軽満猶総証辺両亀聴龍', '佛來盡壽國彌說發經樂歸聲實寶體處應當圓龍觀歡緣眾眞淨惠德戲惡覺禮萬與參傳轉輕滿猶總證邊兩龜聽龍')
_KJ2 = str.maketrans({'雑': '雜', '鉢': '盋', '蔵': '藏', '痴': '癡', '仮': '假', '碍': '礙', '汚': '污', '余': '餘', '双': '雙', '鉄': '鐵', '図': '圖', '画': '畫', '花': '華', '真': '眞', '衆': '眾', '説': '說', '碼': '瑪', '碯': '瑙', '硨': '車', '磲': '𤦲', '迴': '廻', '回': '廻'})


def _kn(s):
    """字体の違い（新字・旧字・異体字）を寄せて比べるための形。"""
    return s.translate(_KJ).translate(_KJ2)


_VAR_AT = {'訳者表記：': '', '凡生西方有九品人': '佛告阿難及韋提希、', '想見西方一切皆是大水': '次作水想。'}


def locate_variant2(text, v, start=0):
    """locate_variant で見つからない注の位置（2026-10-22）。前後の文脈を短くして探し、
    それでもなければ注の中の「…」を本文から探す。最後は段の末尾。必ず位置を返す。"""
    nt, idx = _norm(text); kt = _kn(nt)
    end = lambda e: (idx[e - 1] + 1 if e > 0 else 0)
    for key, at in _VAR_AT.items():  # 本文にない句で、置き場所を決めてあるもの
        if key in v:
            k = text.find(at)
            if k >= 0: return k + len(at), start
    m = re.match(r'(.*?)「(.+?)」(.*?)（', v)
    if m:
        pre, word, post = (_kn(_norm(x)[0]) for x in m.groups())
        alts = [word] + [_kn(_norm(a)[0]) for a in re.findall(r'「(.*?)」', v[m.end():])]
        for c in range(max(len(pre), len(post)), -1, -1):
            pr, po = pre[max(0, len(pre) - c):], post[:c]
            for a in alts:
                a = '' if a == 'なし' else a
                if len(pr + a + po) < 2: continue
                k = kt.find(pr + a + po, start)
                if k < 0 and kt.count(pr + a + po) == 1: k = kt.find(pr + a + po)
                if k >= 0: return end(k + len(pr) + len(a)), k
        for pat, e in [(pre, len(pre)), (post, 0)]:  # 前だけ・後ろだけ
            if len(pat) < 2: continue
            k = kt.find(pat, start)
            if k < 0 and kt.count(pat) == 1: k = kt.find(pat)
            if k >= 0: return end(k + e), k
    for q in re.findall(r'「([^」]+)」', v):
        for part in re.split(r'[…＊（）()]', q):
            a = _kn(_norm(part)[0])
            if not a or a == 'なし' or (len(a) < 2 and kt.count(a) != 1): continue
            k = kt.find(a, start)
            if k < 0: k = kt.find(a)
            if k >= 0: return end(k + len(a)), k
    return len(text), start


def locate_variant(text, v, start=0):
    """三部経の異同「前「語」後（大正蔵）／…」から、本文の中の語の終わりの位置を探す。
    異同は本文の順に並んでいるので、前の異同の後ろから探す。見つからなければ (None, start)。"""
    m = re.match(r'(.*?)「(.+?)」(.*?)（', v)
    if not m:
        return None, start
    pre, word, post = (_norm(x)[0] for x in m.groups())
    if not (pre or post):
        return None, start
    nt, idx = _norm(text)
    alts = [word] + [_norm(a)[0] for a in re.findall(r'「(.*?)」', v[m.end():])]
    for a in alts:
        a = '' if a == 'なし' else a
        pat = pre + a + post
        k = nt.find(pat, start)
        if k < 0 and nt.count(pat) == 1:
            k = nt.find(pat)
        if k >= 0:
            e = k + len(pre) + len(a)
            return (idx[e - 1] + 1 if e > 0 else 0), k
    return None, start


def insert_marks(s, marks):
    """本文（用語の印を含んでもよい）の、印を除いた文字の位置に、marks [(位置, 文字列)] を差し込む。
    用語の印の中に入る所は、用語の終わりの後ろへずらす（ボタンの中にリンクを入れない）。"""
    marks = sorted(marks, key=lambda x: x[0])
    out, plain, inside, pend, j = [], 0, False, [], 0
    i = 0
    while i < len(s):
        while j < len(marks) and marks[j][0] == plain:
            pend.append(marks[j][1]); j += 1
        if pend and not inside:
            out.extend(pend); pend = []
        ch = s[i]
        if ch == OPEN:
            k = s.index(MID, i)
            out.append(s[i:k + 1]); i = k + 1; inside = True; continue
        if ch == CLOSE:
            out.append(ch); i += 1; inside = False
            if pend:
                out.extend(pend); pend = []
            continue
        out.append(ch); i += 1; plain += 1
    while j < len(marks):
        pend.append(marks[j][1]); j += 1
    out.extend(pend)
    return ''.join(out)


# ---------------- 用語集 ----------------
# 本文・書き下しの中の語に印を付ける。印は私用領域の文字で、ページ側で語意カードのボタンに置き換える。
#    + 語ID +  + 語 + 
OPEN, MID, CLOSE = '', '', ''
RUBY_RE = re.compile(r'(?:｜([^《｜]+)|([一-鿿㐀-䶿\U00020000-\U0002a6df々]+))《([^》]+)》')


class Glossary:
    def __init__(self, data):
        self.terms = data['terms']
        forms = []  # (表記, 語ID, 漢文か書き下しか)
        for t in self.terms:
            for f in [t['term']] + t.get('variants', []):
                if len(f) >= 2:  # 一字の語は自動リンクしない
                    forms.append((f, t['id']))
        forms.sort(key=lambda x: -len(x[0]))  # 長い語を先に
        self.forms = forms
        self.hits = {}  # 語ID -> [(段ID, 層)]

    def _plain(self, s):
        """ルビの記法を外した文字列と、各文字が元の文字列のどこにあったかの表を作る。"""
        plain, pos, units = [], [], []  # units: ルビのまとまり（元の始め・終わり）
        i = 0
        for m in RUBY_RE.finditer(s):
            for j in range(i, m.start()):
                plain.append(s[j]); pos.append(j)
            base = m.group(1) or m.group(2)
            bstart = m.start() + (1 if m.group(1) else 0)
            for j, ch in enumerate(base):
                plain.append(ch); pos.append(bstart + j)
            units.append((m.start(), m.end(), len(plain) - len(base), len(plain)))
            i = m.end()
        for j in range(i, len(s)):
            plain.append(s[j]); pos.append(j)
        return ''.join(plain), pos, units

    def mark(self, s, kanbun):
        plain, pos, units = self._plain(s)
        taken = [False] * len(plain)
        found = []
        seen = set()
        for f, tid in self.forms:
            start = 0
            while True:
                k = plain.find(f, start)
                if k < 0:
                    break
                e = k + len(f)
                start = k + 1
                if any(taken[k:e]):
                    continue
                # ルビのまとまりの途中で切れる所には付けない
                ok = True
                for (us, ue, ps, pe) in units:
                    if (ps < k < pe) or (ps < e < pe):
                        ok = False; break
                if not ok:
                    continue
                for j in range(k, e):
                    taken[j] = True
                found.append((k, e, tid))
        # 同じ語は一つの層で最初の一回だけ（長い語を先に取ったうえで、位置の早いもの）
        found.sort()
        keep = []
        for x in found:
            if x[2] not in seen:
                seen.add(x[2]); keep.append(x)
        found = keep
        if not found:
            return s
        # 元の文字列の上での始め・終わりに直す（ルビのまとまりは丸ごと含める）
        out, cur = [], 0
        for (k, e, tid) in found:
            a = pos[k]
            b = pos[e - 1] + 1
            for (us, ue, ps, pe) in units:
                if ps == k:
                    a = us
                if pe == e:
                    b = ue
            out.append(s[cur:a]); out.append(OPEN + tid + MID + s[a:b] + CLOSE)
            cur = b
        out.append(s[cur:])
        return ''.join(out)


def collect_hits(gl, sid, d):
    for layer in ('kt', 'yt'):
        for m in re.finditer(OPEN + '([^' + MID + ']+)' + MID, d.get(layer, '')):
            gl.hits.setdefault(m.group(1), [])
            key = (sid, d['n'])
            if key not in gl.hits[m.group(1)]:
                gl.hits[m.group(1)].append(key)


def glossary_page_data(gl, sutras):
    terms = []
    for t in gl.terms:
        refs = []
        for (sid, n) in gl.hits.get(t['id'], []):
            refs.append({'p': sutras[sid]['page'], 's': sutras[sid]['short'], 'n': n})
        terms.append({'id': t['id'], 'term': t['term'], 'reading': t.get('reading', ''),
                      'variants': t.get('variants', []), 'body': t['body'], 'sanskrit': t.get('sanskrit', ''),
                      'status': t['status'], 'refs': refs})
    return terms


def card_data(gl):
    return {t['id']: {'term': t['term'], 'reading': t.get('reading', ''), 'body': t['body'], 'sanskrit': t.get('sanskrit', ''),
                      'status': t['status']} for t in gl.terms}


# ---------------- 共通のフッター ----------------
# どのページにも <!--SITEFOOT--><!--/SITEFOOT--> の差し込み口を置き、ここで同じフッターを入れる。
# 最終更新日は、フッターを除いた中身が前回と変わったページだけ、その日の日付にする（data/updated.json に記録）。
STATIC_PAGES = ['index.html', 'hanrei.html', 'log.html', 'about.html', '404.html']  # 学習ノート notes/negai.html は 2026-10-22 取り下げ（見直し中）
# 御文章のページ（gobunsho/、books/rennyo/gobunsho/tools/teihon_page.py --site で作る）は、フッターの本文の出典だけ替える
GOBUNSHO_SRC = '本文は稲葉昌丸編『諸版対校 五帖御文定本』（国立国会図書館デジタルコレクション）によります。'
FOOT_RE = re.compile(r'<!--SITEFOOT-->.*?<!--/SITEFOOT-->', re.S)
FORM = 'https://docs.google.com/forms/d/e/1FAIpQLSc5RfL1Fe6LmxCJ-X9FJDtBvTU20oiEQHAJYy-350Z-IsOZQQ/viewform'


def footer_html(date):
    return ('<style>'
            '.sitefoot{margin-top:56px;padding-top:20px;border-top:1px solid var(--rule,#e7e7e7);font-family:var(--f-ui,system-ui,sans-serif);'
            'font-size:12.5px;line-height:1.75;color:var(--muted,#6f6f6f);display:grid;gap:6px;font-feature-settings:"palt"}'
            '.sitefoot p{margin:0}'
            '.sitefoot nav{display:flex;flex-wrap:wrap;justify-content:center;gap:8px;font-size:13px;margin-bottom:10px}'
            '.sitefoot a{color:inherit;text-underline-offset:3px}'
            '.sitefoot nav a{text-decoration:none;color:var(--ink,#1c1c1c);border:1px solid var(--rule,#e7e7e7);border-radius:999px;padding:4px 14px;line-height:1.5;background:var(--paper,#fff);transition:border-color .15s,color .15s}'
            '.sitefoot nav a:hover,.sitefoot nav a:focus-visible{color:var(--accent,#284a8a);border-color:var(--accent,#284a8a)}'
            '.sitefoot nav a:focus-visible{outline:2px solid var(--accent,#284a8a);outline-offset:2px}'
            '.sitefoot .fbox{border:1px solid var(--rule,#e7e7e7);border-radius:6px;padding:12px 16px;display:grid;gap:4px}'
            '.sitefoot .copy{text-align:center;margin-top:8px}.sitefoot .copy span{display:inline-block;white-space:nowrap}.sitefoot .copy .sep{margin:0 .9em;opacity:.6}'
            '@media (max-width:520px){.sitefoot nav{gap:6px}.sitefoot nav a{padding:4px 12px}.sitefoot .copy .sep{display:none}.sitefoot .copy span{display:block}}'
            '@media print{.sitefoot nav{display:none}}'
            '</style>'
            '<footer class="sitefoot">'
            '<nav aria-label="サイトの案内"><a href="/">トップ</a><a href="/hanrei">凡例</a><a href="/glossary">用語集</a>'
            '<a href="/log">開発ログ</a><a href="/about">このノートについて</a>'
            '<a href="' + FORM + '" target="_blank" rel="noopener">ご指摘・ご意見</a></nav>'
            '<div class="fbox"><p>書き下し・各派の読みの比較・用語の説明は、AI（Claude）を用いて作り、編者が確かめています。</p>'
            '<p>本文は CBETA 版『大正新脩大藏經』によります。このサイトの内容は '
            '<a href="https://creativecommons.org/licenses/by-nc-sa/4.0/deed.ja">CC BY-NC-SA 4.0</a> で公開しています。'
            '　<a href="/hanrei#h-data" style="white-space:nowrap">データ（JSON）</a></p></div>'
            '<p class="copy"><span>© 2026 浄土真宗聖教ノート</span><span class="sep">／</span><span>このページの最終更新 ' + date + '</span></p>'
            '</footer>')


def today():
    from datetime import datetime, timezone, timedelta
    return datetime.now(timezone(timedelta(hours=9))).strftime('%Y-%m-%d')


def apply_footer(path, page, upd, foot=None):
    import hashlib
    assert FOOT_RE.search(page), path + ' にフッターの差し込み口がない'
    bare = FOOT_RE.sub('<!--SITEFOOT--><!--/SITEFOOT-->', page)
    h = hashlib.sha256(bare.encode('utf-8')).hexdigest()
    rec = upd.get(path)
    if not rec or rec['sha256'] != h:
        rec = {'sha256': h, 'date': today()}
        upd[path] = rec
    return FOOT_RE.sub(lambda m: '<!--SITEFOOT-->' + (foot or footer_html)(rec['date']) + '<!--/SITEFOOT-->', page)


def main():
    check = '--check' in sys.argv
    plain = '--no-glossary' in sys.argv  # 用語の印を付けずに作る（移し替えの確認用）
    gpath = os.path.join(ROOT, 'data', 'glossary.json')
    gl = Glossary(load('data/glossary.json')) if (os.path.exists(gpath) and not plain) else None
    results = []
    sutras = {}
    upath = os.path.join(ROOT, 'data', 'updated.json')
    upd = json.load(open(upath, encoding='utf-8')) if os.path.exists(upath) else {}
    upd_before = json.dumps(upd, sort_keys=True)
    for sid in SUTRAS:
        sut, recs = dan_records(sid)
        sutras[sid] = sut
        D = [to_page_data(r, gl) for r in recs]
        if gl is not None:
            for d in D:
                collect_hits(gl, sid, d)
        tpl = open(os.path.join(ROOT, 'tools', 'templates', sid + '.tpl'), encoding='utf-8').read()
        page = tpl.replace('__DATA__', json.dumps(D, ensure_ascii=False))
        if gl is not None:
            page = page.replace('__GLOSSARY__', json.dumps(card_data(gl), ensure_ascii=False))
        else:
            page = page.replace('__GLOSSARY__', '{}')
        write(sut['page'], apply_footer(sut['page'], page, upd), check, results)
    if gl is not None:
        tpl = open(os.path.join(ROOT, 'tools', 'templates', 'glossary.tpl'), encoding='utf-8').read()
        page = tpl.replace('__TERMS__', json.dumps(glossary_page_data(gl, sutras), ensure_ascii=False))
        write('glossary.html', apply_footer('glossary.html', page, upd), check, results)
    for p in STATIC_PAGES:
        page = open(os.path.join(ROOT, p), encoding='utf-8').read()
        write(p, apply_footer(p, page, upd), check, results)
    import glob
    gfoot = lambda d: footer_html(d).replace('本文は CBETA 版『大正新脩大藏經』によります。', GOBUNSHO_SRC)
    for f in sorted(glob.glob(os.path.join(ROOT, 'gobunsho', '*.html'))):
        p = 'gobunsho/' + os.path.basename(f)
        page = open(f, encoding='utf-8').read()
        write(p, apply_footer(p, page, upd, gfoot), check, results)
    upd.pop('notes/negai.html', None)
    utext = json.dumps(dict(sorted(upd.items())), ensure_ascii=False, indent=2) + '\n'
    write('data/updated.json', utext, check, results)
    bad = [p for p, same in results if not same]
    for p, same in results:
        print(('同じ　' if same else ('違う　' if check else '更新　')) + p)
    if check and bad:
        sys.exit(1)


if __name__ == '__main__':
    main()
