# build のあとに、公開されるページの言葉が「言葉の表」（claude/言葉の表.md）どおりかを確かめる（2026-12-06）。
# 使い方: site のフォルダで python3 tools/kotoba_lint.py   （見つかったら一覧を出し、終了コード 1）
# 見るのは、本文の段（section・article）の外の文字と、層の見出し（.lab）。開発ログ（log.html）は歴史の記録なので見ない。
import re, glob, html, os, sys, collections

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
BAN = {  # 使わない言い方 → 使う言い方
    '試作': '（札なし）', '編者通読済み': '（札なし）', '校閲中': '（札なし。2026-12-12 から。確かめ終えた段に✓）', '検証段階0': '（言わない）', '読み下し': '書き下し', 'このサイト': 'このノート', '本サイト': 'このノート',
    '当サイト': 'このノート', '現代仮名遣い（': '現代仮名', '現代仮名づかい': '現代仮名遣い', '作者不明': '撰者不明',
    '本文の出典': '出典と状態', '現代語訳': '（作らない。現代仮名は訳ではない）',
}
SKIP = {'log.html', 'edit.html'}


def text(s):
    s = re.sub(r'<(script|style)[^>]*>.*?</\1>', '', s, flags=re.S)
    return html.unescape(re.sub(r'<[^>]+>', ' ', s))


def main():
    os.chdir(ROOT)
    files = sorted(glob.glob('*.html') + glob.glob('gobunsho/*.html') + glob.glob('notes/*.html'))
    hit = collections.defaultdict(list)
    for f in files:
        if f in SKIP or f.endswith('_check.html'):
            continue
        s = open(f, encoding='utf-8').read()
        m = re.search(r'<section|<article', s)
        head = s[:m.start()] if m else s
        i = s.rfind('</section>')
        tail = s[i:] if i > 0 else ''
        labs = ' '.join(re.findall(r'class="lab"[^>]*>(.*?)</div>', s, flags=re.S)[:50])
        t = text(head + tail) + ' ' + text(labs)
        for a in BAN:
            if a == '現代語訳' and '現代語訳は' in t:  # 「現代語訳は作りません」の説明は可
                continue
            if a in t:
                hit[a].append(f)
        tt = re.search(r'<title>(.*?)</title>', s, re.S)
        if not tt or '浄土真宗聖教ノート' not in tt.group(1):
            hit['題にサイト名がない'].append(f)
    for a, fs in hit.items():
        print('×', a, '→', BAN.get(a, ''), '｜', len(fs), 'ページ：', ' '.join(fs[:6]) + (' …' if len(fs) > 6 else ''))
    print('見たページ', len(files), '／ 問題', sum(len(v) for v in hit.values()))
    sys.exit(1 if hit else 0)


if __name__ == '__main__':
    main()
