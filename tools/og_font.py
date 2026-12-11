#!/usr/bin/env python3
"""共有の画像（functions/og）に使うフォントを、使う字だけに絞って lib/og/ に置く（2026-12-11）。
  python3 tools/og_font.py            … 絞り直す（Noto Serif CJK JP の Regular・Bold が要る）
  python3 tools/og_font.py --check    … data/share の字がフォントにそろっているかだけ見る（build.py からも呼ぶ）
字は data/share/*.json（段の名・書き下し・ページの題）、学習ノートの題と副題（notes/*.html）、画像の決まった文字。Bold は題の字だけ。
フォントは Noto Serif CJK JP（SIL Open Font License 1.1）。"""
import glob, json, os, re, subprocess, sys

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
OUT_R = os.path.join(ROOT, 'lib', 'og', 'serif-r.otf')
OUT_B = os.path.join(ROOT, 'lib', 'og', 'serif-b.otf')
LACK = os.path.join(ROOT, 'lib', 'og', 'serif-lack.txt')  # 元のフォントにも無い字（絞り直したときに書く。画像では空白になる）
SRC = os.environ.get('NOTO_SERIF_DIR', '/usr/share/fonts/opentype/noto')
FIXED = '浄土真宗聖教ノート「」『』（）〔〕…・、。　第段首通' + ''.join(chr(c) for c in range(0x20, 0x7f))


def chars():
    body, title = set(FIXED), set(FIXED)
    for f in glob.glob(os.path.join(ROOT, 'data', 'share', '*.json')):
        d = json.load(open(f, encoding='utf-8'))
        title |= set(d['t'])
        for l, y in d['d'].values():
            body |= set(l) | set(y)
        body |= set(d['t'])
    for f in glob.glob(os.path.join(ROOT, 'notes', '*.html')):  # 学習ノートの題（太字）と副題
        t = open(f, encoding='utf-8').read()
        for rx, bold in ((r'<h1>(.*?)</h1>', True), (r'<p class="sub">(.*?)</p>', False)):
            m = re.search(rx, t, re.S)
            if m:
                cs = set(re.sub(r'<[^>]+>', '', m.group(1)))
                body |= cs
                if bold:
                    title |= cs
    body |= set('学習ノート'); title |= set('学習ノート')
    body.discard('\n'); title.discard('\n')
    return body, title


def missing():
    from fontTools.ttLib import TTFont
    body, title = chars()
    known = set(open(LACK, encoding='utf-8').read()) if os.path.exists(LACK) else set()
    out = []
    for path, cs in ((OUT_R, body), (OUT_B, title)):
        if not os.path.exists(path):
            out.append((os.path.basename(path), 'ファイルがない'))
            continue
        cmap = TTFont(path).getBestCmap()
        lack = ''.join(sorted(c for c in cs if ord(c) not in cmap and not c.isspace() and c not in known))
        if lack:
            out.append((os.path.basename(path), lack))
    return out


def subset():
    from fontTools.ttLib import TTCollection
    body, title = chars()
    tmp = os.path.join(ROOT, 'lib', 'og')
    for w, cs, out in (('Regular', body, OUT_R), ('Bold', title, OUT_B)):
        ttc = os.path.join(SRC, 'NotoSerifCJK-%s.ttc' % w)
        jp = os.path.join(tmp, '_jp.otf')
        TTCollection(ttc).fonts[0].save(jp)  # 0 番が JP
        txt = os.path.join(tmp, '_chars.txt')
        open(txt, 'w', encoding='utf-8').write(''.join(sorted(cs)))
        subprocess.run(['pyftsubset', jp, '--text-file=' + txt, '--output-file=' + out, '--no-hinting', '--layout-features=*'], check=True)
        os.remove(jp); os.remove(txt)
        if w == 'Regular':
            from fontTools.ttLib import TTFont
            cmap = TTFont(out).getBestCmap()
            open(LACK, 'w', encoding='utf-8').write(''.join(sorted(c for c in cs if ord(c) not in cmap and not c.isspace())))
        print(os.path.basename(out), len(cs), 'chars', os.path.getsize(out), 'bytes')


if __name__ == '__main__':
    if '--check' in sys.argv:
        m = missing()
        for name, lack in m:
            print('共有の画像のフォントに無い字（tools/og_font.py で絞り直す）', name, lack)
        sys.exit(1 if m else 0)
    subset()
