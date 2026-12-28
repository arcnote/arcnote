"""顕浄土真実教行証文類のページ（2026-12-05 公開。元は books\\shinran\\kyogyo\\tools\\build_preview.py）。
data/kyogyo/<巻>-NN.json（一段一ファイル）と data/kyogyo/kans.json（巻の並び）から、
巻ごとのページ kyogyo-<巻>.html（ひな形 templates/kyogyo.tpl）と、書全体の一覧 kyogyo.html を作る。
本文・訓点・書き下しは高田山専修寺刊の活字本（明治45年）の版面から起こしたもの（作業は books\\shinran\\kyogyo\\takada）。
data の正本は books\\shinran\\kyogyo\\data\\kyogyo（直したらここへ写す）。build.py の main から呼ぶ。"""
import json, os, re, html

FOOT_SRC = '本文は高田山専修寺刊『教行信証』（明治45年。国立国会図書館デジタルコレクション）の版面によります。'
# 2026-12-08 書名は「顕浄土真実教行証文類」。検索・AI に「教行信証」と同じ書だと伝えるため、説明文と JSON-LD に別名を書く
SITE_URL = 'https://arcnote.org'
INDEX_DESC = '親鸞聖人の顕浄土真実教行証文類（教行信証）。総序・教・行・信・証・真仏土・化身土の全6巻の本文・訓点・書き下し・本文の異同。段の一覧から各巻へ。'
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


def index_page(b, kans, recs_of, has_inmon=False):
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
    lead = ('親鸞聖人の主著。この書は ' + str(len(kans)) + ' ページに分けて載せています（全' + str(total) + '段）。巻の名を押すと、その巻のページが開きます。段の題から探すときは、下の「段から探す」を開いてください。'
            '本文・訓点・書き下しは、高田山専修寺刊の活字本（明治45年、国立国会図書館デジタルコレクション）の版面から AI（Claude）が起こした下書きで、照合前です。'
            '句点・改行は大正蔵（SAT大蔵経テキストデータベース）のものを写し、大正蔵との字の違いと大正蔵の校異を本文の異同に記しています。段の題は編者側で付けたものです。')
    badge = ''
    return ('<!doctype html>\n<html lang="ja"><head><meta charset="utf-8"><meta name="viewport" content="width=device-width,initial-scale=1"><meta name="robots" content="noindex,nofollow">\n'
            '<title>顕浄土真実教行証文類</title>\n'
            '<meta name="description" content="' + e(INDEX_DESC) + '">\n'
            '<script type="application/ld+json">' + json.dumps(BOOK, ensure_ascii=False) + '</script>\n'
            '<link href="https://fonts.googleapis.com/css2?family=Zen+Kaku+Gothic+New:wght@400;500;700&family=Zen+Old+Mincho:wght@400;700&display=swap" rel="stylesheet">\n'
            '<style>\n' + b.SERIES_STYLE + '</style>\n</head><body><div class="wrap">\n'
            '<div class="site"><b><a href="/" style="color:inherit;text-decoration:none">浄土真宗聖教ノート</a></b></div>\n'
            '<h1>顕浄土真実教行証文類' + badge + '</h1><p class="by">' + e('親鸞聖人　／　総序・教・行・信・証・真仏土・化身土') + '</p>\n'
            '<p class="lead">' + e(lead) + '</p>\n'
            + ('<p class="vgo"><a href="kyogyo-inmon.html">引文の一覧（聖人が引かれている書と、その所在）›</a></p>\n' if has_inmon else '')
            + b.VOL_TOOLS + secs + '\n'
            '<footer>' + e('底本：『教行信証』（高田山専修寺、明治45年刊。4冊）') + '</footer>\n'
            '<!--SITEFOOT--><!--/SITEFOOT--></div>\n' + b.VOL_JS + '</body></html>\n')


# ---- 引文の一覧と出典のリンク（2026-12-09 試作。表は data/kyogyo/inmon.tsv、外の書の名は data/kyogyo/inmon_src.json） ----
INMON_PAGE = 'kyogyo-inmon.html'
_SUT = {}


def _site_dan(root, did):
    """arcnote 内の段ID → (書の名, 段の札, 住所)。search_index.py と同じ決まり"""
    import vols
    w = next((x for x in sorted(os.listdir(os.path.join(root, 'data')), key=len, reverse=True) if did.startswith(x + '-')), None)
    if w not in _SUT:
        _SUT[w] = json.load(open(os.path.join(root, 'data', w, 'sutra.json'), encoding='utf-8'))
    s = _SUT[w]
    x = json.load(open(os.path.join(root, 'data', w, did[len(w) + 1:] + '.json'), encoding='utf-8'))
    anchor = ('dan%02d' % int(x['n'])) if w in ('daikyo', 'kangyo', 'amida') else x['id']
    page = '/' + (w + '-' + vols.vol_slug(w, did) if w in vols.SPLIT else s['page'].replace('.html', ''))
    name = (s.get('title') or w).replace('　', ' ')
    vol = ''
    if w in vols.SPLIT:  # 巻ごとのページの書は、段の札に巻の名を添える
        slug = vols.vol_slug(w, did)
        vol = ((s.get('juans') or {}).get(str(x.get('juan')), {}).get('title') or vols.VOLNAME.get(slug, slug)) + ' '
    return name, vol + '段' + str(x.get('no') or x.get('n')), page + '#' + anchor, '/' + s['page'].replace('.html', '')


def _ext(src, work, loc):
    """外の書の番地 → (文字, 住所)。このノートの史料に抜き出しがあればその段へ（2026-12-10）、なければ大正蔵は SAT、続蔵は CBETA Online"""
    m = src[work]; a = loc.split('–')[0]
    show = '–'.join(re.sub(r'^0+', '', x) for x in loc.split('–'))
    for f, t, did in m.get('segs', []):
        if f <= a <= t:
            return show, '/' + m['page'] + '#' + did
    if m['canon'] == 'T':
        return show, 'https://21dzk.l.u-tokyo.ac.jp/SAT2018/T' + m['no'] + '_.' + m['vol'] + '.' + a + '.html'
    return show, 'https://cbetaonline.dila.edu.tw/zh/' + work + '_p' + a


def load_inmon(root):
    """表を読み、行ごとに出典の名とリンクを作る。表がなければ空"""
    f = os.path.join(root, 'data', 'kyogyo', 'inmon.tsv')
    if not os.path.exists(f):
        return []
    src = json.load(open(os.path.join(root, 'data', 'kyogyo', 'inmon_src.json'), encoding='utf-8'))
    L = open(f, encoding='utf-8').read().split('\n'); cols = L[0].split('\t'); out = []
    for ln in L[1:]:
        if not ln: continue
        r = dict(zip(cols, ln.split('\t'))); w = r['所在の書']; r['links'] = []; r['ext'] = False; r['wname'] = ''; r['whref'] = ''
        if w and w in src:
            m = src[w]; r['ext'] = True
            r['wname'] = m['title']; r['wsub'] = ('大正蔵' if m['canon'] == 'T' else '続蔵') + ' 第' + str(int(m['vol'])) + '巻'
            for loc in r['所在'].split('、'):
                r['links'].append(_ext(src, w, loc))
        elif w:
            for loc in r['所在'].split('、'):
                a, _, z = loc.partition('–')
                name, lab, url, wurl = _site_dan(root, a)
                if z: lab += '–' + _site_dan(root, z)[1].split('段')[-1]
                r['wname'] = name; r['whref'] = wurl; r['links'].append((lab, url))
        out.append(r)
    return out


def inmon_of(rows):
    """段ID → ページに渡す出典の並び（nm 書名、x 外の書か、h [文字, 住所] の並び、s 確かさ、k 備考、q 聖人の書名）"""
    by = {}
    for r in rows:
        by.setdefault(r['段ID'], []).append({'nm': r['wname'] + ('（' + r['wsub'] + '）' if r['ext'] else ''), 'x': 1 if any(u.startswith('http') for _, u in r['links']) else 0,
                                             'h': [list(x) for x in r['links']], 's': r['確かさ'], 'k': r['備考'], 'q': r['聖人の書名']})
    return by


INMON_STYLE = ('.ib-sec h2{font-family:var(--f-ui);font-size:15px;margin:34px 0 6px;padding-bottom:6px;border-bottom:1px solid var(--rule)}'
               '.ib-w{margin:18px 0 0}.ib-w h3{font-size:17px;margin:0 0 4px}.ib-w h3 a{color:inherit}.ib-w h3 small{font-family:var(--f-ui);font-size:12px;color:var(--muted);font-weight:400;margin-left:8px}'
               '.ib-w ul{list-style:none;margin:0;padding:0}.ib-w li{padding:7px 0;border-bottom:1px solid var(--rule);font-family:var(--f-ui);font-size:14px;line-height:1.7}'
               '.ib-w li a{display:inline;padding:0;border:0}.ib-w li .to{color:var(--muted);font-size:13px}.ib-w li .to a{color:var(--accent)}.ib-w li .sure{font-size:12px;color:var(--muted);border:1px solid var(--rule);border-radius:3px;padding:0 5px;margin-left:6px;white-space:nowrap}'
               '.ib-w li .k{display:block;color:var(--muted);font-size:12.5px}\n')


def inmon_page(b, kans, recs_of, rows):
    e = html.escape
    pg = {}; rec = {}
    for k in kans:
        for r in recs_of[k['id']]:
            pg[r['id']] = '/' + page_of(k).replace('.html', '') + '#dan' + str(r['n']).zfill(2); rec[r['id']] = r
    groups = {'in': {}, 'ex': {}, 'no': {}}
    for r in rows:
        g = 'no' if not r['所在の書'] else ('ex' if r['ext'] else 'in')
        key = r['wname'] if g != 'no' else re.sub(r'〔[^〕]*〕', '', r['聖人の書名'])
        if g == 'no' and re.search('光明|善導|宗師', key): key = '善導大師'   # 「光明寺和尚」「光明師」「光明」は善導大師
        elif g == 'no': key = re.sub(r'^又（(.*)）$', r'\1', key)
        groups[g].setdefault(key, []).append(r)

    def item(r):
        d = rec[r['段ID']]
        to = '、'.join('<a href="' + e(u) + '"' + (' target="_blank" rel="noopener"' if u.startswith('http') else '') + '>' + e(t) + '</a>' for t, u in r['links'])
        return ('<li><a href="' + pg[r['段ID']] + '">' + e(d['lab']) + '　' + e(d['title']) + '</a>'
                + ('<span class="sure">確かさ：' + e(r['確かさ']) + '</span>' if r['確かさ'] != '高' else '')
                + '<br><span class="to">聖人の挙げられる名「' + e(r['聖人の書名']) + '」' + ('　→　' + to if to else '') + '</span>'
                + ('<span class="k">' + e(r['備考']) + '</span>' if r['備考'] else '') + '</li>')

    def sec(title, g, note):
        if not groups[g]: return ''
        s = '<section class="ib-sec"><h2>' + e(title) + '</h2><p class="lead">' + e(note) + '</p>'
        for name, rs in groups[g].items():
            r0 = rs[0]
            h = ('<a href="' + r0['whref'] + '">' + e(name) + '</a>') if g == 'in' else e(name)
            sub = ('<small>' + e(r0['wsub']) + '</small>') if g == 'ex' else ''
            s += '<div class="ib-w"><h3>' + h + sub + '<small>' + str(len(rs)) + '文</small></h3><ul>' + ''.join(item(r) for r in rs) + '</ul></div>'
        return s + '</section>'

    n_all = len(rows); n_hi = sum(1 for r in rows if r['確かさ'] == '高')
    lead = ('顕浄土真実教行証文類の中で親鸞聖人が引かれている文を、もとの書ごとに並べた一覧です。段の頭に書の名を挙げて引かれている文と、御自釈の途中に引かれている文のうち、このノートにある書に字で当たったものを拾っています（' + str(n_all) + '文）。御自釈の途中の文は、備考に「御自釈の中」と添えています（拾い残しがあります）。「（名を挙げずに）」は、聖人が書の名を挙げずに用いられている文です。「又（…）」は、「又言」「又云」と続けて引かれている文で、かっこの中は前の引文に挙げられた名です。'
            'この一覧は、聖人の引文ともとの書の本文とを AI（Claude）が字で突き合わせて作った下書きで、編者の確認前です。'
            '聖人は文を略し、意を取り、字を改めて引かれることがあるので、もとの書と字が合わない所があります。合い方は「確かさ」（高・中・低）で示し、高（' + str(n_hi) + '文）は印を省いています。'
            '三部経・七祖のほかの書は、関係典籍の「顕浄土真実教行証文類に引かれる書」に、引かれている所と前後を CBETA 版から抜き出して載せており、そこへつなぎます。')
    body = (sec('三部経・七祖の書', 'in', '書の名を押すとその書へ、段を押すと引かれている所へ移ります。')
            + sec('三部経・七祖のほかの書', 'ex', '番地は大正蔵・続蔵の巻の中の頁・段・行です（例 25c03 は 25頁下段3行）。リンクは関係典籍の抜き出しへ移ります（抜き出しの各段から SAT・CBETA Online へも行けます）。')
            + sec('所在のわからないもの', 'no', 'もとの書が伝わらないか、手元の本文では当たらなかったものです。'))
    badge = ''
    return ('<!doctype html>\n<html lang="ja"><head><meta charset="utf-8"><meta name="viewport" content="width=device-width,initial-scale=1"><meta name="robots" content="noindex,nofollow">\n'
            '<title>顕浄土真実教行証文類　引文の一覧</title>\n'
            '<meta name="description" content="' + e('親鸞聖人が顕浄土真実教行証文類（教行信証）に引かれている経・論・釈の一覧。もとの書ごとに、引かれている段と、もとの書の該当箇所へのリンクを示す。') + '">\n'
            '<link href="https://fonts.googleapis.com/css2?family=Zen+Kaku+Gothic+New:wght@400;500;700&family=Zen+Old+Mincho:wght@400;700&display=swap" rel="stylesheet">\n'
            '<style>\n' + b.SERIES_STYLE + INMON_STYLE + '</style>\n</head><body><div class="wrap">\n'
            '<div class="site"><b><a href="/" style="color:inherit;text-decoration:none">浄土真宗聖教ノート</a></b></div>\n'
            '<h1>引文の一覧' + badge + '</h1><p class="by">' + e('顕浄土真実教行証文類') + '</p>\n'
            '<p class="lead">' + e(lead) + '</p>\n' + body + '\n'
            '<footer>' + e('もとの書の本文：このノートの公開データと、CBETA 版『大正新脩大藏經』『卍新纂續藏經』（CC BY-NC-SA 4.0）') + '</footer>\n'
            '<!--SITEFOOT--><!--/SITEFOOT--></div>\n</body></html>\n')


# ---- 原典との比較（2026-12-09 試作。data/kyogyo/inmon_hikaku.json。聖人の引文と原典の字を並べる） ----
_PUN = re.compile(r'[\s　。、，,．.･・「」『』（）()：；？！—…/［］\[\]〔〕《》〈〉]')


def _yomi_plain(y):
    return re.sub(r'《[^》]*》|｜', '', y or '')


def render_cmp(root, r, h):
    """一つの引文の比較を HTML にする。r は表の行、h は比較のデータ（parts）"""
    e = html.escape
    n = lambda t: len(_PUN.sub('', t))
    sei, gen, notes, ryaku, yomi_ids = [], [], [], 0, []
    for p in h['parts']:
        if 'only' in p:
            sei.append(e(p['only'])); continue
        s_row, g_row = '', ''
        for t, s, g in p['ops']:
            if t == '=':
                s_row += e(s); g_row += e(g)
            elif t == '+':
                if n(g) > 40:
                    ryaku += 1
                    g_row += '<details class="hr"><summary>聖人の引かれない所 ' + str(n(g)) + '字</summary>' + e(g) + '</details>'
                elif n(g):
                    g_row += '<span class="hg">' + e(g) + '</span>'; notes.append('原典にだけある：「' + e(_PUN.sub('', g)) + '」')
                else:
                    g_row += e(g)
            elif t == '-':
                s_row += ('<span class="hs">' + e(s) + '</span>') if n(s) else e(s)
                if n(s): notes.append('聖人の引文にだけある：「' + e(_PUN.sub('', s)) + '」')
            else:
                a, b = _PUN.sub('', s), _PUN.sub('', g)
                if a == b:
                    s_row += e(s); g_row += e(g)
                elif n(g) > 40:
                    ryaku += 1
                    s_row += '<span class="hs">' + e(s) + '</span>'; notes.append('聖人の引文にだけある：「' + e(a) + '」')
                    g_row += '<details class="hr"><summary>聖人の引かれない所 ' + str(n(g)) + '字</summary>' + e(g) + '</details>'
                else:
                    s_row += '<span class="hd">' + e(s) + '</span>'; g_row += '<span class="hd">' + e(g) + '</span>'
                    notes.append('聖人「' + e(a) + '」／原典「' + e(b) + '」')
        sei.append(s_row)
        if h['site']:
            lab, url = _site_dan(root, p['from'])[1:3]
            where = '<a href="' + e(url) + '">' + e(lab) + '</a>'
            for i in (p['from'], p['to']):
                if i not in yomi_ids: yomi_ids.append(i)
        else:
            src = json.load(open(os.path.join(root, 'data', 'kyogyo', 'inmon_src.json'), encoding='utf-8'))
            lab, url = _ext(src, h['work'], p['from'] + ('–' + p['to'] if p['to'] != p['from'] else ''))
            where = '<a href="' + e(url) + '"' + (' target="_blank" rel="noopener"' if url.startswith('http') else '') + '>' + e(lab) + '</a>'
        gen.append('<p class="hgen"><span class="hw">' + where + '</span>' + ('<span class="hc">' + e(p['pre']) + '</span>' if p['pre'] else '')
                   + g_row + ('<span class="hc">' + e(p['post']) + '</span>' if p['post'] else '') + '</p>')
    out = ('<div class="hik1"><div class="hh">聖人の引文<span class="hq">「' + e(r['聖人の書名']) + '」</span></div><p class="hsei">' + '<span class="hn">〔乃至〕</span>'.join(sei) + '</p>'
           '<div class="hh">原典<span class="hq">' + e(r['wname']) + ('（' + e(r['wsub']) + '・CBETA 版の本文）' if r['ext'] else '（このノートの本文）') + '</span></div>' + ''.join(gen))
    if notes:
        out += '<div class="hh">字の違い<span class="hq">' + str(len(notes)) + 'か所（字体だけの違いは除く）</span></div><ul class="hl">' + ''.join('<li>' + x + '</li>' for x in notes) + '</ul>'
    else:
        out += '<p class="hok">引かれている範囲では、字の違いは見つかっていません（字体だけの違いは除く）。</p>'
    if h['site'] and yomi_ids:
        ys = ''
        for i in yomi_ids[:4]:
            name, lab, url, _ = _site_dan(root, i)
            x = json.load(open(os.path.join(root, 'data', h['work'], i[len(h['work']) + 1:] + '.json'), encoding='utf-8'))
            if x.get('yomi'):
                ys += '<p class="hy"><a href="' + e(url) + '">' + e(lab) + '</a>　' + e(_yomi_plain(x['yomi'])).replace('\n', '<br>') + '</p>'
        if ys:
            out += '<details class="hyd"><summary>原典の書き下し（このノートの読み）</summary>' + ys + '</details>'
    return out + '</div>'


def cmp_of(root, rows):
    """段ID → 比較の HTML（その段の引文ぶんをつないだもの）"""
    f = os.path.join(root, 'data', 'kyogyo', 'inmon_hikaku.json')
    if not os.path.exists(f):
        return {}
    H = json.load(open(f, encoding='utf-8')); by = {}
    for r in rows:
        h = H.get(r['段ID'] + '#' + r['番'])
        if h: by[r['段ID']] = by.get(r['段ID'], '') + render_cmp(root, r, h)
    return by


def build(b, gl, upd, check, results):
    root = b.ROOT
    if not os.path.exists(os.path.join(root, 'data', 'kyogyo', 'kans.json')):
        return
    load = lambda p: json.load(open(os.path.join(root, p), encoding='utf-8'))
    kans = load('data/kyogyo/kans.json')
    tpl = open(os.path.join(root, 'tools', 'templates', 'kyogyo.tpl'), encoding='utf-8').read()
    foot = lambda dt: b.footer_html(dt).replace('本文は CBETA 版『大正新脩大藏經』によります。', FOOT_SRC)
    recs_of = {}
    ib_rows = load_inmon(root); ib_by = inmon_of(ib_rows); cm_by = cmp_of(root, ib_rows)
    for k in kans:
        D, R = [], []
        for did in k['dan_ids']:
            r = load('data/kyogyo/' + did.split('-', 1)[1] + '.json'); R.append(r)
            d = b.to_page_data(r, gl)
            d['lab'] = r['lab']; d['kn'] = r['kunten']
            place_notes(b, d, r)
            if r['id'] in ib_by: d['ib'] = ib_by[r['id']]
            if r['id'] == 'kyogyo-gyo-102': d['rel'] = ['龍樹菩薩の出世を予言する偈：', '楞伽経（十巻本）段4', '/ryogakyo-jikkan#ryogakyo-jikkan-04']  # 2026-12-29
            if r['id'] in cm_by: d['cm'] = cm_by[r['id']]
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
        if any(d.get('rel') for d in D):  # 2026-12-29 関係する典籍へのリンク。ある巻のページにだけ差し込む
            a = "'（確かさ：'+x.s+'）':'')).join('　／　')+'</span>':'')"
            assert page.count(a) == 1
            page = page.replace(a, a + "+(d.rel?'<span class=\"kamon ib\">'+esc(d.rel[0])+'<a href=\"'+d.rel[2]+'\">'+esc(d.rel[1])+'</a></span>':'')")
        p = page_of(k)
        b.write(p, b.apply_footer(p, page, upd, foot), check, results)
    page = index_page(b, kans, recs_of, bool(ib_rows))
    b.write('kyogyo.html', b.apply_footer('kyogyo.html', page, upd, foot), check, results)
    if ib_rows:
        page = inmon_page(b, kans, recs_of, ib_rows)
        b.write(INMON_PAGE, b.apply_footer(INMON_PAGE, page, upd, foot), check, results)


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
