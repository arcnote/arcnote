#!/usr/bin/env python3
"""共有の索引 data/share/<ページID>.json を作る（build.py から呼ばれる。2026-12-11）。
共有の住所 /s/<ページID>/<段の目印> と共有の画像 /og/<ページID>/<段の目印>.png（functions/s・functions/og）が読む。
材料は検索の索引（search_index.build）と同じ。段階公開で出していない作品は入らない（共有もできない）。
ページID は URL の道の / を - にしたもの（/gobunsho/5 → gobunsho-5。メモの KV と同じ）。
形：{"t": ページの題, "u": ページの道, "d": {段の目印: [段の名, 書き下し（なければ本文）]}}"""
import json, os, re, sys
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import search_index

ROOT = search_index.ROOT
SITE = '｜浄土真宗聖教ノート'
WASAN = ('/jodowasan', '/kosowasan', '/shozomatsuwasan')
KAN = '〇一二三四五六七八九'


def kansuji(n):
    n = int(n)
    if n < 10: return KAN[n]
    t, o = divmod(n, 10)
    return ('' if t == 1 else KAN[t]) + '十' + (KAN[o] if o else '')


def page_title(u):
    p = os.path.join(ROOT, u.lstrip('/') + '.html')
    if not os.path.exists(p):
        p = os.path.join(ROOT, u.lstrip('/'), 'index.html')
    m = re.search(r'<title>([^<]*)</title>', open(p, encoding='utf-8').read()) if os.path.exists(p) else None
    return (m.group(1).split(SITE)[0].strip() if m else '')


def _subseq(a, b):
    it = iter(b)
    return all(c in it for c in a)


def _title(t, book):
    """段の題の頭に書名（略称）が付いていれば外し、全体を囲む（ ）も外す"""
    t = (t or '').strip('　 ')
    head, sep, rest = t.partition('　')
    if sep and rest and _subseq(head, book):
        t = rest.strip('　 ')
    if t.startswith('（') and t.endswith('）') and t.count('（') == 1:
        t = t[1:-1]
    return t


def label(u, a, l, book):
    """検索の索引の段の名を、画像に出す形にする"""
    l = (l or '').strip()
    m = re.match(r'^(\d+)-(\d+)\s+(.*)$', l)
    if u.startswith('/gobunsho/') and m:  # 帖内御文章 5-16 白骨の章
        return '第%s通' % kansuji(m.group(2)) + ('「%s」' % m.group(3) if m.group(3) else '')
    m = re.match(r'^段(\d+)\s*(.*)$', l) or re.match(r'^\S+\s+(\d+)\s+(.*)$', l)
    if m:
        t = _title(m.group(2), book)
        if '-b' in a:  # 和讃の前の付録（冠頭の偈・夢告など）は番号を出さない
            return t
        unit = '首' if u.startswith(WASAN) else '段'
        return '第%s%s' % (m.group(1), unit) + ('「%s」' % t if t else '')
    m = re.match(r'^段\s+(.*)$', l)
    if m:
        return _title(m.group(1), book)
    m = re.match(r'^(\S+)\s+(.+)$', l)  # 教行信証の 標挙・総序・別序
    if m:
        return m.group(1) if m.group(1) == m.group(2) else '%s「%s」' % (m.group(1), m.group(2))
    return l


def build_files():
    data = json.loads(search_index.build())
    pages = {}
    for r in data['recs']:
        u, a = r['u'].split('#', 1)
        pid = u.strip('/').replace('/', '-')
        p = pages.setdefault(pid, {'t': page_title(u) or data['works'][r['w']], 'u': u, 'd': {}})
        p['d'][a] = [label(u, a, r.get('l'), p['t']), r.get('y') or r.get('h') or '']
    return {'data/share/%s.json' % pid: json.dumps(p, ensure_ascii=False, separators=(',', ':')) + '\n' for pid, p in pages.items()}


if __name__ == '__main__':
    fs = build_files()
    os.makedirs(os.path.join(ROOT, 'data', 'share'), exist_ok=True)
    for path, t in fs.items():
        with open(os.path.join(ROOT, path), 'w', encoding='utf-8', newline='\n') as f:
            f.write(t)
    print(len(fs), 'files')
