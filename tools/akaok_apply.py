#!/usr/bin/env python3
"""編者の「このままでOK」を data に当てて、ページの赤字を外す（2026-12-12。決まりは claude/検証段階.md「赤字」）。
使い方：公開の前に、林が受け口から印を受け取って（サービストークンで GET /api/edit/akaok?all=1）ファイルに置き、
  python3 tools/akaok_apply.py <受け取ったJSON>         … 当てる（--dry で当てずに一覧だけ）
  → build し直す。注には何も残さない（慈海さん）。
印の種類：
  dq：注の赤字。その段の notes の k 番目（1から）の dq を false に。
  q ：教行信証の訓点の [?]。その段の kunten の [?] が印を付けたときの数（cnt）と同じときだけ、n 番目（0から）を外す。
      同じ段の印はまとめて当てる。数が違えば（すでに当てた・直した）当てない。
  rp：報告確認中。その段の kakunin を、印の時刻までのものだけ外す。
何度かけても同じ（当て終わったものは「済み」と出る）。正本が books 側にある作品（教行信証・和讃・帖内御文章）は、
最後に出る一覧のファイルを books の正本にも写す。"""
import json, os, re, sys, collections
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import search_index

ROOT = search_index.ROOT
MARK = ''
BOOKS = {'kyogyo': r'books\shinran\kyogyo\data\kyogyo', 'jodowasan': r'books\shinran\wasan\data\jodowasan',
         'kosowasan': r'books\shinran\wasan\data\kosowasan', 'shozomatsuwasan': r'books\shinran\wasan\data\shozomatsuwasan',
         'gobunsho': r'books\rennyo\gobunsho\data\gobunsho'}


def dan_files():
    """(ページID, 段の目印) → data のファイルの道"""
    old_clean, old_load = search_index.clean, search_index.load

    def load(p):
        x = old_load(p)
        if isinstance(x, dict) and ('text' in x or 'yomi' in x):
            x = dict(x); x['memo'] = MARK + p + MARK + (x.get('memo') or '')
        return x
    search_index.clean = lambda s: s or ''
    search_index.load = load
    try:
        data = json.loads(search_index.build())
    finally:
        search_index.clean, search_index.load = old_clean, old_load
    out = {}
    for r in data['recs']:
        u, a = r['u'].split('#', 1)
        m = re.match(MARK + '(.*?)' + MARK, r.get('m', ''))
        if m:
            out[(u.strip('/').replace('/', '-'), a)] = m.group(1)
    return out


def dump_like(orig, d):
    for ind in (1, 2, None):
        t = json.dumps(json.loads(orig), ensure_ascii=False, indent=ind)
        if t == orig or t + '\n' == orig:
            return json.dumps(d, ensure_ascii=False, indent=ind) + ('\n' if orig.endswith('\n') else '')
    return None


def main(src, dry):
    pages = src.get('pages') or {}
    files = dan_files()
    group = collections.defaultdict(list)
    log = []
    for pid, items in sorted(pages.items()):
        for it in items:
            p = files.get((pid, it['dan']))
            if not p:
                log.append(('見つからない', pid, it)); continue
            group[p].append((pid, it))
    changed = []
    for p, its in sorted(group.items()):
        full = os.path.join(ROOT, p)
        orig = open(full, encoding='utf-8').read()
        d = json.loads(orig)
        did = False
        qs = [it for _, it in its if it['kind'] == 'q']
        for pid, it in its:
            if it['kind'] == 'dq':
                ns = d.get('notes') or []
                k = it.get('k') or 0
                if not (1 <= k <= len(ns)):
                    log.append(('注がない', pid, it)); continue
                if not ns[k - 1].get('dq'):
                    log.append(('済み', pid, it)); continue
                ns[k - 1]['dq'] = False; did = True; log.append(('当てた', pid, it))
            elif it['kind'] == 'rp':
                kk = d.get('kakunin') or []
                keep = [x for x in kk if str(x.get('d', '')) > it['at'][:10]]
                if len(keep) == len(kk):
                    log.append(('済み', pid, it)); continue
                if keep: d['kakunin'] = keep
                else: d.pop('kakunin', None)
                did = True; log.append(('当てた', pid, it))
        if qs:
            kt = d.get('kunten') or ''
            pos = [m.start() for m in re.finditer(r'\[\?\]', kt)]
            cnts = {it['cnt'] for it in qs}
            if len(cnts) != 1 or len(pos) not in cnts:
                for it in qs: log.append(('済み・数が違う', qs and p, it))
            else:
                drop = sorted({it['n'] for it in qs if it['n'] < len(pos)}, reverse=True)
                for n in drop:
                    kt = kt[:pos[n]] + kt[pos[n] + 3:]
                d['kunten'] = kt; did = True
                for it in qs: log.append(('当てた', p, it))
        if did:
            t = dump_like(orig, d)
            if t is None:
                log.append(('字下げが合わず書かない（手で）', p, {})); continue
            changed.append(p)
            if not dry:
                open(full, 'w', encoding='utf-8', newline='\n').write(t)
    for st, pid, it in log:
        print(st, pid, it.get('dan', ''), it.get('kind', ''), it.get('k', it.get('n', '')))
    print('変えたファイル', len(changed), '（--dry なので書いていない）' if dry else '')
    for p in changed:
        w = p.split('/')[1]
        if w in BOOKS:
            print('books の正本にも写す：', p, '→', BOOKS[w] + '\\' + os.path.basename(p))


if __name__ == '__main__':
    a = [x for x in sys.argv[1:] if not x.startswith('--')]
    src = json.load(open(a[0], encoding='utf-8'))
    if not src.get('ok'):
        sys.exit('受け取った JSON が ok ではない')
    main(src, '--dry' in sys.argv)
