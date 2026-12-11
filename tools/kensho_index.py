#!/usr/bin/env python3
"""校閲の索引 data/kensho_index.json を作る（build.py から呼ばれる。2026-12-12）。
編者モードの色（赤・黄・緑・青）と、読む人のページの✓のための材料。決まりは claude/検証段階.md。
材料は検索の索引（search_index.build）と同じ道で data/ を読む（段階公開で出していない作品は入らない）。

形：{"p": {ページID: {"t": 題, "u": 道, "d": [[段の目印, 指紋, 赤の数, 照合, 赤のうち[?]・〔？〕の数, 赤のうち報告確認中の数], …]}}}
  指紋：段の本文・書き下し（現代仮名）・訓点・左訓の sha256 の頭12字。直すと変わり、通読・校閲済みの記録が効かなくなる。
  赤の数：報告をいただき確認中（段の kakunin。2026-12-12）と、要確認の注（dq。ページでは赤字）と、[?]（教行信証の訓点。ページでは赤い字）・〔？〕（現代仮名・書き下しの読みの不確か。ページでは赤字）の数。報告の「確認中」はまだ数えていない。
  照合：青✓の条件1・2（本文の照合と書き下しの比較の判定）の記録が data の verification.shogo にそろっていれば 1。

通読・校閲済みの記録は、編者モードの KV（v:<ページID>）にあり、公開のときに林が data/kensho.json へ写す
（tools/kensho_sync.py）。読む人の✓は data/kensho.json の校閲済みのうち、指紋がいまの段と合うものだけ（build.py の kensho_meta）。"""
import hashlib, json, os, sys
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import search_index

ROOT = search_index.ROOT
RED_MARK = ''
RP_MARK = ''  # 報告をいただき確認中（data の段の kakunin。2026-12-12）


def _wrap(load):
    def f(p):
        x = load(p)
        if isinstance(x, dict) and ('text' in x or 'yomi' in x):
            x = dict(x)
            red = sum(1 for n in (x.get('notes') or []) if isinstance(n, dict) and n.get('dq'))
            shogo = (x.get('verification') or {}).get('shogo') or {}
            ok = bool(shogo.get('honbun') and shogo.get('yomi'))
            x['text'] = (x.get('text') or '') + ('\x1e' + json.dumps(x['kunten'], ensure_ascii=False, sort_keys=True) if x.get('kunten') else '') \
                + ('\x1e' + json.dumps(x['sakun'], ensure_ascii=False, sort_keys=True) if x.get('sakun') else '') + RP_MARK * len(x.get('kakunin') or []) \
                + RED_MARK * red + ('' if ok else '')
        return x
    return f


def build():
    old_clean, old_load = search_index.clean, search_index.load
    search_index.clean = lambda s: s or ''
    search_index.load = _wrap(old_load)
    try:
        data = json.loads(search_index.build())
    finally:
        search_index.clean, search_index.load = old_clean, old_load
    import share_index
    pages = {}
    for r in data['recs']:
        u, a = r['u'].split('#', 1)
        pid = u.strip('/').replace('/', '-')
        h, y = r.get('h', ''), r.get('y', '')
        ok = 1 if '' in h else 0
        red, rp = h.count(RED_MARK), h.count(RP_MARK)
        h = h.replace(RED_MARK, '').replace(RP_MARK, '').replace('', '')
        q = sum(s.count('[?]') + s.count('〔？〕') + s.count('〔?〕') for s in (h, y))
        red += q + rp
        fp = hashlib.sha256((h + '\x1f' + y).encode('utf-8')).hexdigest()[:12]
        p = pages.setdefault(pid, {'t': share_index.page_title(u) or data['works'][r['w']], 'u': u, 'd': []})
        p['d'].append([a, fp, red, ok, q, rp])
    return pages


def build_file():
    return json.dumps({'p': build()}, ensure_ascii=False, separators=(',', ':')) + '\n'


if __name__ == '__main__':
    t = build_file()
    with open(os.path.join(ROOT, 'data', 'kensho_index.json'), 'w', encoding='utf-8', newline='\n') as f:
        f.write(t)
    print('kensho_index.json', len(t), 'bytes')
