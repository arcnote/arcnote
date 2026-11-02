#!/usr/bin/env python3
"""置き換え指示を元データに当てる（2026-11-02）。

確認表「置き換え指示」タブの行（林が Sheets コネクタで読んで TSV にしたもの）を受け、
site/data/<書>/*.json の中で、指示の場所を探す。既定は探すだけ（何も書かない）。
--apply を付けると、場所が一つに決まった指示だけ置き換える。決まらないものは「手で」と出す。

TSV の列（見出しなし・タブ区切り）：行番号, 作品, 段ID, 層, 元の文字, 前後, 直した後
  前後は「…前【元の文字】後…」の形。ルビは「親字《…【ルビの一部】…》」。

使い方（site\\ で）：
  python3 tools/okikae.py ../_staging/okikae.tsv            # 探すだけ（前と後を見せる）
  python3 tools/okikae.py ../_staging/okikae.tsv --apply    # 慈海さんの OK のあと

注意：site/data が正本でない作品がある（御文章は books\\rennyo\\gobunsho\\data\\gobunsho が正本。
組み上げで作る作品は、組み上げの元も直すかを作品の README で確かめる）。直したら build し直す。
"""
import json, re, sys, glob, os

DATA = os.path.join(os.path.dirname(os.path.abspath(__file__)), '..', 'data')
CANON_ELSEWHERE = {'gobunsho': r'books\rennyo\gobunsho\data\gobunsho（正本。site\data へは写し）'}
RUBY = re.compile(r'《[^》]*》')
_CACHE = {}


def norm_id(s):
    return re.sub(r'-0+(\d)', r'-\1', (s or '').strip())


def sheet_dan(work, dan):
    m = re.fullmatch(r'dan(\d+)', dan)
    return re.sub(r'-(jo|ge)$', '', work) + '-' + m.group(1) if m else dan


def fmt_of(text):
    """元のファイルの書き方（字下げの幅・末尾の改行）。同じ書き方で書き戻せないときは None"""
    m = re.match(r'[\[{]\n( +)', text)
    ind = len(m.group(1)) if m else None
    nl = '\n' if text.endswith('\n') else ''
    try:
        if json.dumps(json.loads(text), ensure_ascii=False, indent=ind) + nl == text:
            return ind, nl
    except Exception:
        pass
    return None


def find_json(work, dan):
    want = {norm_id(dan), norm_id(sheet_dan(work, dan))}
    book = work.split('-')[0]
    dirs = [os.path.join(DATA, book)] + [d for d in glob.glob(os.path.join(DATA, book + '*')) if os.path.isdir(d)]
    hits = []
    for d in dict.fromkeys(dirs):
        for f in glob.glob(os.path.join(d, '*.json')):
            if f not in _CACHE:   # 同じファイルへの指示が続いても、直した中身を引き継ぐ
                try:
                    _CACHE[f] = json.load(open(f, encoding='utf-8'))
                except Exception:
                    _CACHE[f] = None
            j = _CACHE[f]
            if j is None:
                continue
            for o in (j if isinstance(j, list) else [j]):
                if isinstance(o, dict) and (norm_id(o.get('id')) in want or norm_id(o.get('old_id')) in want):
                    hits.append((f, j, o))
    return hits


def fields(o, layer):
    """層の名前 → (名前, 文字列を返す・書き戻す手段) の並び"""
    base = layer.replace('（ルビ）', '')
    out = []
    def plain(key):
        if isinstance(o.get(key), str):
            out.append((key, lambda k=key: o[k], lambda v, k=key: o.__setitem__(k, v)))
    if base == '本文':
        plain('text')
    elif base in ('書き下し', '現代仮名'):
        plain('yomi')
    elif base == 'メモ':
        plain('memo')
    elif base == '注':
        for i, n in enumerate(o.get('notes') or []):
            if isinstance(n, dict) and isinstance(n.get('t'), str):
                out.append((f'notes[{i}].t', lambda n=n: n['t'], lambda v, n=n: n.__setitem__('t', v)))
    if not out:   # 分からない層は文字列の欄を全部見る
        for k, v in o.items():
            if isinstance(v, str):
                plain(k)
    return out


def strip_ruby(raw):
    """ルビ《…》を除いた文字列と、その一字ずつの raw での位置"""
    plain, pos, i = [], [], 0
    for m in RUBY.finditer(raw):
        for k in range(i, m.start()):
            plain.append(raw[k]); pos.append(k)
        i = m.end()
    for k in range(i, len(raw)):
        plain.append(raw[k]); pos.append(k)
    return ''.join(plain), pos


def locate(raw, orig, ctx, ruby):
    """raw の中で置き換える範囲 (s, e) の候補"""
    m = re.fullmatch(r'(.*)【(.*)】(.*)', ctx or '', re.S)
    before, after = (m.group(1), m.group(3)) if m else ('', '')
    if ruby:
        # ルビ：親字《前【orig】後》
        mm = re.fullmatch(r'(.*)《(.*)【(.*)】(.*)》', ctx or '', re.S)
        if not mm:
            return []
        oy, pre, _, post = mm.groups()
        pat = re.escape(oy) + '《' + re.escape(pre) + '(' + re.escape(orig) + ')' + re.escape(post) + '》'
        return [(x.start(1), x.end(1)) for x in re.finditer(pat, raw)]
    plain, pos = strip_ruby(raw)
    # 前後は空白を除いて比べる（ページの表示と data で空白の扱いが違うことがある）
    sq = lambda t: re.sub(r'\s+', '', t)
    b, a = sq(before), sq(after)
    cands, good = [], []
    for x in re.finditer(re.escape(orig), plain):
        s, e = x.start(), x.end()
        cands.append((s, e))
        if sq(plain[:s]).endswith(b) and sq(plain[e:]).startswith(a):
            good.append((s, e))
    return [(pos[s], pos[e - 1] + 1) for s, e in (good or cands)]


def main():
    if len(sys.argv) < 2:
        print(__doc__); return
    apply = '--apply' in sys.argv
    rows = [l.rstrip('\n').split('\t') for l in open(sys.argv[1], encoding='utf-8') if l.strip()]
    changed = {}
    for r in rows:
        r += [''] * (7 - len(r))
        no, work, dan, layer, orig, ctx, after = r[:7]
        ruby = layer.endswith('（ルビ）')
        head = f'[{no}] {work} {dan} {layer}「{orig}」→「{after}」'
        hits = find_json(work, dan)
        if len(hits) != 1:
            print(head, f'\n   × 段のデータが {len(hits)} 件（手で）'); continue
        f, j, o = hits[0]
        found = []
        for name, get, put in fields(o, layer):
            for s, e in locate(get(), orig, ctx, ruby):
                found.append((name, get, put, s, e))
        rel = os.path.relpath(f, os.path.join(DATA, '..'))
        if len(found) != 1:
            print(head, f'\n   × {rel} で {len(found)} か所（手で）'); continue
        name, get, put, s, e = found[0]
        raw = get()
        seg = raw[s:e]
        print(head, f'\n   {rel} {name}', f'\n   前：…{raw[max(0, s-15):s]}【{seg}】{raw[e:e+15]}…',
              f'\n   後：…{raw[max(0, s-15):s]}【{after}】{raw[e:e+15]}…')
        if RUBY.search(seg):
            print('   ！ 範囲にルビ《》がかかっている（ルビも消える。手で確かめる）')
        elif raw[e:e + 1] == '《' and not ruby:
            print('   ！ 直後にルビ' + RUBY.match(raw, e).group(0) + 'がある（親字を変えるなら、ルビも直すか確かめる）')
        book = o.get('sutra') or work.split('-')[0]
        if book in CANON_ELSEWHERE:
            print('   ！ 正本は', CANON_ELSEWHERE[book])
        if apply:
            if f not in changed and fmt_of(open(f, encoding='utf-8').read()) is None:
                print('   × ファイルの書き方を保てないので書かない（手で）'); continue
            put(raw[:s] + after + raw[e:])
            changed[f] = j
            print('   → 置き換えた')
    for f, j in changed.items():
        ind, nl = fmt_of(open(f, encoding='utf-8').read())
        open(f, 'w', encoding='utf-8', newline='\n').write(json.dumps(j, ensure_ascii=False, indent=ind) + nl)
    if apply:
        print(f'{len(changed)} ファイルを書いた。build し直す。')


if __name__ == '__main__':
    main()
