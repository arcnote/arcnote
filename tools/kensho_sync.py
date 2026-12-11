#!/usr/bin/env python3
"""編者モードの「通読した」「校閲済みにする」の記録を data/kensho.json へ写す（2026-12-12。決まりは claude/検証段階.md）。
使い方：公開の前に、林が受け口から記録を受け取って（サービストークンで GET /api/edit/kensho?all=1）ファイルに置き、
  python3 tools/kensho_sync.py <受け取ったJSON>
  → data/kensho.json を書き直し、build し直す（build.py の kensho_meta が、指紋の合う校閲済みの段に✓を出す）。
data/kensho.json の形：{"p": {ページID: {段の目印: {"t": 通読の日付, "th": 指紋, "k": 校閲済みの日付, "kh": 指紋}}}}
正本は KV。ここは GitHub に素のテキストで残すための写し（読む人の✓はこれから作る）。"""
import json, os, sys

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))


def convert(src):
    out = {}
    for pid, v in sorted((src.get('pages') or {}).items()):
        for dan, r in sorted((v.get('dans') or {}).items()):
            x = {}
            if r.get('t'): x['t'], x['th'] = r['t']['at'], r['t']['h']
            if r.get('k'): x['k'], x['kh'] = r['k']['at'], r['k']['h']
            if x: out.setdefault(pid, {})[dan] = x
    return {'p': out}


if __name__ == '__main__':
    src = json.load(open(sys.argv[1], encoding='utf-8'))
    if not src.get('ok'):
        sys.exit('受け取った JSON が ok ではない')
    d = convert(src)
    with open(os.path.join(ROOT, 'data', 'kensho.json'), 'w', encoding='utf-8', newline='\n') as f:
        f.write(json.dumps(d, ensure_ascii=False, indent=1, sort_keys=True) + '\n')
    n = sum(len(v) for v in d['p'].values())
    k = sum(1 for v in d['p'].values() for x in v.values() if 'k' in x)
    print('data/kensho.json：', n, '段（うち校閲済み', k, '）')
