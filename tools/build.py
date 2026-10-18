#!/usr/bin/env python3
"""浄土真宗聖教ノート：段データ（data/）からページ（HTML）を作る。

使い方（サイトのいちばん上のフォルダで）:
    python3 tools/build.py          ページを作り直す
    python3 tools/build.py --check  作り直した結果が今のページと同じかだけを確かめる（書き込まない）

正本は data/ の JSON。HTML は正本から作る「見た目」なので、HTML を直接直さない。
  data/<経>/sutra.json   経ごとの情報（経名・大正蔵番号・分の切れ目・段IDの並び）
  data/<経>/NN.json      一段一ファイル（段ID・番地・本文・書き下し・異同・大正蔵の脚注の梵語と明本の註・各派の読み・メモ・検証段階・作成記録）
  data/glossary.json     用語集（語・読み・別表記・説明・確認の状態）
  tools/templates/*.tpl  ページのひな形（__DATA__ / __GLOSSARY__ などの所に中身を入れる）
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
    return d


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


def main():
    check = '--check' in sys.argv
    plain = '--no-glossary' in sys.argv  # 用語の印を付けずに作る（移し替えの確認用）
    gpath = os.path.join(ROOT, 'data', 'glossary.json')
    gl = Glossary(load('data/glossary.json')) if (os.path.exists(gpath) and not plain) else None
    results = []
    sutras = {}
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
        write(sut['page'], page, check, results)
    if gl is not None:
        tpl = open(os.path.join(ROOT, 'tools', 'templates', 'glossary.tpl'), encoding='utf-8').read()
        page = tpl.replace('__TERMS__', json.dumps(glossary_page_data(gl, sutras), ensure_ascii=False))
        write('glossary.html', page, check, results)
    bad = [p for p, same in results if not same]
    for p, same in results:
        print(('同じ　' if same else ('違う　' if check else '更新　')) + p)
    if check and bad:
        sys.exit(1)


if __name__ == '__main__':
    main()
