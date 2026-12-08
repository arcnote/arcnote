"""顕浄土真実教行証文類のページ（2026-12-05 公開。元は books\\shinran\\kyogyo\\tools\\build_preview.py）。
data/kyogyo/<巻>-NN.json（一段一ファイル）と data/kyogyo/kans.json（巻の並び）から、
巻ごとのページ kyogyo-<巻>.html（ひな形 templates/kyogyo.tpl）と、書全体の一覧 kyogyo.html を作る。
本文・訓点・書き下しは高田山専修寺刊の活字本（明治45年）の版面から起こしたもの（作業は books\\shinran\\kyogyo\\takada）。
data の正本は books\\shinran\\kyogyo\\data\\kyogyo（直したらここへ写す）。build.py の main から呼ぶ。"""
import json, os, re, html

FOOT_SRC = '本文は高田山専修寺刊『教行信証』（明治45年。国立国会図書館デジタルコレクション）の版面によります。'
# 2026-12-08 書名は「顕浄土真実教行証文類」。検索・AI に「教行信証」と同じ書だと伝えるため、説明文と JSON-LD に別名を書く
SITE_URL = 'https://arcnote.org'
INDEX_DESC = '親鸞聖人の顕浄土真実教行証文類（教行信証）。総序・教・行・信・証・真仏土・化身土の全6巻の本文・訓点・書き下し・本文の異同（校閲中）。段の一覧から各巻へ。'
BOOK = {'@context': 'https://schema.org', '@type': 'Book', 'name': '顕浄土真実教行証文類', 'alternateName': ['教行信証'],
        'author': {'@type': 'Person', 'name': '親鸞', 'alternateName': ['親鸞聖人']}, 'url': SITE_URL + '/kyogyo',
        'isPartOf': {'@type': 'WebSite', 'name': '浄土真宗聖教ノート', 'url': SITE_URL + '/'}}


def page_ld(k):
    """巻のページの JSON-LD（この巻のページと、書全体）"""
    book = {x: v for x, v in BOOK.items() if x not in ('@context', 'isPartOf')}
    return json.dumps({'@context': 'https://schema.org', '@type': 'WebPage', 'name': '顕浄土真実教行証文類　' + k['short'],
                       'url': SITE_URL + '/' + page_of(k).replace('.html', ''), 'about': book,
                       'isPartOf': {'@type': 'WebSite', 'name': '浄土真宗聖教ノート', 'url': SITE_URL + '/'}}, ensure_ascii=False)


KM = re.compile(r'‹[^›]*›|｛[^｝]*｝|《[^》]*》|〖[^〗]*〗|\[\?\]')


def page_of(k):
    return 'kyogyo-' + k['page']


def insert_kun(s, marks):
    """訓点つきの本文の、印を除いた字の位置に marks を差し込む（字の印の後ろに置く）"""
    marks = sorted(marks, key=lambda x: x[0])
    out, plain, j, i = [], 0, 0, 0
    while i < len(s):
        m = KM.match(s, i)
        if m:
            out.append(m.group(0)); i = m.end(); continue
        while j < len(marks) and marks[j][0] == plain:
            out.append(marks[j][1]); j += 1
        out.append(s[i]); i += 1; plain += 1
    out.extend(x[1] for x in marks[j:])
    return ''.join(out)


def place_notes(b, d, r):
    """本文の異同の番号を本文（訓点なし・訓点つきの両方）に置く"""
    text = r['text']
    vp = list(r.get('variant_pos') or [None] * len(r['variants']))
    flat0 = text.replace('\n', ''); idx0 = [q for q, ch in enumerate(text) if ch != '\n']
    for i, p in enumerate(vp):
        if p is not None: continue
        p = len(text)
        for q in re.findall(r'「([^」]+)」', r['variants'][i]):
            q = re.sub(r'[＊…‹›｛｝]', '', q); k = flat0.find(q) if len(q) else -1
            if k >= 0: p = idx0[k + len(q) - 1] + 1; break
        vp[i] = p
    marks = [(p, b.NOTE_A + str(i + 1) + b.NOTE_Z) for i, p in enumerate(vp) if p is not None]
    if marks:
        d['kd'] = b.insert_marks(d.get('kt', text), marks)
        d['kn'] = insert_kun(r['kunten'], marks)
        d['vr'] = [i + 1 for i, p in enumerate(vp) if p is not None]
    else:
        d.pop('kd', None); d.pop('vr', None)


def _first(r):
    y = re.sub(r'《[^》]*》|｜', '', r.get('yomi') or '').replace('\n', ' ')
    return (y[:28] + '…') if len(y) > 28 else y


def index_page(b, kans, recs_of):
    e = html.escape
    secs, total = '', 0
    for k in kans:
        R = recs_of[k['id']]; total += len(R)
        lis = ''
        for r in R:
            anc = 'dan' + str(r['n']).zfill(2)
            lis += ('<li><a href="' + page_of(k) + '#' + anc + '"><span class="hd"><span class="n">' + e(r['lab']) + '</span>'
                    '<span class="ts">' + e(r['title']) + '</span></span><span class="f">' + e(_first(r)) + '</span></a></li>')
        secs += ('<details class="vol"><summary><span class="vt">' + e(k['short']) + '</span><span class="vc">全' + str(len(R)) + '段</span></summary>'
                 '<p class="vgo"><a href="' + page_of(k) + '">この巻を読む ›</a></p><ol>' + lis + '</ol></details>')
    lead = ('親鸞聖人の主著。この書は ' + str(len(kans)) + ' ページに分けて載せています（全' + str(total) + '段）。巻の名を押すと段の一覧が開きます。'
            '本文・訓点・書き下しは、高田山専修寺刊の活字本（明治45年、国立国会図書館デジタルコレクション）の版面から AI（Claude）が起こした下書きで、照合前です。'
            '句点・改行は大正蔵（SAT大蔵経テキストデータベース）のものを写し、大正蔵との字の違いと大正蔵の校異を本文の異同に記しています。段の題は編者側で付けたものです。')
    badge = '<span class="badge b-shisaku">校閲中</span>'
    return ('<!doctype html>\n<html lang="ja"><head><meta charset="utf-8"><meta name="viewport" content="width=device-width,initial-scale=1"><meta name="robots" content="noindex,nofollow">\n'
            '<title>顕浄土真実教行証文類</title>\n'
            '<meta name="description" content="' + e(INDEX_DESC) + '">\n'
            '<script type="application/ld+json">' + json.dumps(BOOK, ensure_ascii=False) + '</script>\n'
            '<link href="https://fonts.googleapis.com/css2?family=Zen+Kaku+Gothic+New:wght@400;500;700&family=Zen+Old+Mincho:wght@400;700&display=swap" rel="stylesheet">\n'
            '<style>\n' + b.SERIES_STYLE + '</style>\n</head><body><div class="wrap">\n'
            '<div class="site"><b><a href="/" style="color:inherit;text-decoration:none">浄土真宗聖教ノート</a></b></div>\n'
            '<h1>顕浄土真実教行証文類' + badge + '</h1><p class="by">' + e('親鸞聖人　／　総序・教・行・信・証・真仏土・化身土') + '</p>\n'
            '<p class="lead">' + e(lead) + '</p>\n' + b.VOL_TOOLS + secs + '\n'
            '<footer>' + e('底本：『教行信証』（高田山専修寺、明治45年刊。4冊）') + '</footer>\n'
            '<!--SITEFOOT--><!--/SITEFOOT--></div>\n' + b.VOL_JS + '</body></html>\n')


def build(b, gl, upd, check, results):
    root = b.ROOT
    if not os.path.exists(os.path.join(root, 'data', 'kyogyo', 'kans.json')):
        return
    load = lambda p: json.load(open(os.path.join(root, p), encoding='utf-8'))
    kans = load('data/kyogyo/kans.json')
    tpl = open(os.path.join(root, 'tools', 'templates', 'kyogyo.tpl'), encoding='utf-8').read()
    foot = lambda dt: b.footer_html(dt).replace('本文は CBETA 版『大正新脩大藏經』によります。', FOOT_SRC)
    recs_of = {}
    for k in kans:
        D, R = [], []
        for did in k['dan_ids']:
            r = load('data/kyogyo/' + did.split('-', 1)[1] + '.json'); R.append(r)
            d = b.to_page_data(r, gl)
            d['lab'] = r['lab']; d['kn'] = r['kunten']
            place_notes(b, d, r)
            D.append(d)
        recs_of[k['id']] = R
        bun = {}
        for did, name in k.get('bun', {}).items():
            if did in k['dan_ids']:
                bun[str(load('data/kyogyo/' + did.split('-', 1)[1] + '.json')['n'])] = name  # 2026-12-05 ページは段の n で引く（別序 0・標挙 h があるので並びの番号ではずれる）
        rel = '<section class="rel" aria-labelledby="h-rel"><h3 id="h-rel">顕浄土真実教行証文類の巻</h3><ul>' + ''.join(
            ('<li><a href="' + page_of(x) + '">' + html.escape(x['short']) + '</a></li>') if x['id'] != k['id'] else ('<li><b>' + html.escape(x['short']) + '</b></li>')
            for x in kans) + '</ul></section>'
        page = (tpl.replace('__DATA__', json.dumps(D, ensure_ascii=False))
                   .replace('__GLOSSARY__', json.dumps(b.card_data(gl), ensure_ascii=False) if gl is not None else '{}')
                   .replace('__KSHORT__', html.escape(k['short'])).replace('__KBY__', html.escape(k['by']))
                   .replace('__KLEAD__', html.escape(k['lead'])).replace('__KID__', k['id'])
                   .replace('__BUN__', json.dumps(bun, ensure_ascii=False)).replace('__REL__', rel)
                   .replace('__LDJSON__', page_ld(k)))
        p = page_of(k)
        b.write(p, b.apply_footer(p, page, upd, foot), check, results)
    page = index_page(b, kans, recs_of)
    b.write('kyogyo.html', b.apply_footer('kyogyo.html', page, upd, foot), check, results)


def search_recs(root, wi, load, clean):
    """検索の索引の段（search_index.py から）"""
    kans = load('data/kyogyo/kans.json'); out = []
    for k in kans:
        for did in k['dan_ids']:
            x = load('data/kyogyo/' + did.split('-', 1)[1] + '.json')
            rec = {'w': wi, 'u': '/' + page_of(k).replace('.html', '') + '#dan' + str(x['n']).zfill(2), 'l': x['lab'] + ' ' + (x.get('title') or '')}
            for kk, v in (('h', clean(x.get('text'))), ('y', clean(x.get('yomi'))), ('m', clean(x.get('memo'))), ('r', '')):
                if v: rec[kk] = v
            out.append(rec)
    return out
