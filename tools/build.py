#!/usr/bin/env python3
"""浄土真宗聖教ノート：段データ（data/）からページ（HTML）を作る。

使い方（サイトのいちばん上のフォルダで）:
    python3 tools/build.py          ページを作り直す
    python3 tools/build.py --check  作り直した結果が今のページと同じかだけを確かめる（書き込まない）

正本は data/ の JSON。HTML は正本から作る「見た目」なので、HTML を直接直さない。
  data/<経>/sutra.json   経ごとの情報（経名・大正蔵番号・分の切れ目・段IDの並び）
  data/<経>/NN.json      一段一ファイル（段ID・番地・本文・書き下し・異同・大正蔵の脚注の梵語と明本の註・書き下しの比較・メモ・検証段階・作成記録）
  data/glossary.json     用語集（語・読み・別表記・説明・確認の状態）
  data/updated.json      ページごとの最終更新日（フッターを除いた中身が変わったときだけ日付を改める）
  tools/templates/*.tpl  ページのひな形（__DATA__ / __GLOSSARY__ などの所に中身を入れる）
  共通のフッターは、どのページにも <!--SITEFOOT--><!--/SITEFOOT--> を置いておけば、ここで入れる
"""
import json, os, sys, re, html
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))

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


def honbun_ids(kinds=('honbun',)):
    """本文だけの作品（2026-10-25）。data/ の中で sutra.json の kind が honbun のもの（並びは HONBUN_ORDER）。
    2026-10-27：本文先行の作品に書き下しなどを足したものは kind が full（ひな形 full.tpl）。"""
    ids = []
    for d in sorted(os.listdir(os.path.join(ROOT, 'data'))):
        p = os.path.join(ROOT, 'data', d, 'sutra.json')
        if os.path.exists(p) and load(f'data/{d}/sutra.json').get('kind') in kinds:
            ids.append(d)
    return sorted(ids, key=lambda x: HONBUN_ORDER.index(x) if x in HONBUN_ORDER else 999)


IYAKU = ['daiamidakyo', 'byodogakukyo', 'nyoraie', 'shogongyo', 'shosankyo']


WABUN_GROUPS = [
    ('源信僧都（第六祖）', ['ojoyoshu1','ojoyoshu2','ojoyoshu3','ojoyoshu4','ojoyoshu5','ojoyoshu6','ojoyoshu7','ojoyoshu8','ojoyoshu9','ojoyoshu10']),
    ('法然聖人（第七祖）：選択集', ['senchakushu']),
    ('法然聖人（第七祖）：起請文・法語・問答（『法然上人全集』による）', ['ichimaikishomon','shichikajo','junimondo','nenbutsuojogi','nenbutsudai','etchukomyobo','kurodashonin']),
    ('法然聖人（第七祖）：和語灯録（『黒谷上人語燈録』護法館本）', ['wagotoroku1','wagotoroku2','wagotoroku3','wagotoroku4','wagotoroku5','shuiwagotoroku6','shuiwagotoroku7']),
    ('法然聖人（第七祖）：教旨・法語・制誡（『法然上人全集』による、2026-11-01 追加）', ['jodoshuryakuyomon','shogakusho','genkyuhogo','gyakushuseppo','soosanmonkishomon','ichinengichojikishomon','nenbutsugyojakunjo','nikajogimonkanpu','motsugoyuikaimon']),
]

# 宗祖以降の祖師方（2026-11-01）
SOSHI_GROUPS = [
    ('宗祖ゆかりの書（『真宗法要』による）', ['tannisho','yuishinsho','goseimonogatari','ichinentanenfunbetsuji']),
    ('覚如上人（『真宗法要』による）', ['kudensho','shujisho','gangansho','saiyosho','hongansho','kyogyoshinshotaii','shussegani','gaijasho']),
    ('存覚上人（『真宗法要』による）', ['jimyosho','nyoninojokikigaki']),
    ('蓮如上人の頃（『真宗法要』による）', ['anjinketsujosho']),
]


def publish_set():
    """環境変数 ARC_PUBLISH（カンマ区切りの作品ID）があれば、日本の祖師方の作品はその分だけを一覧・検索に出す（段階公開用）"""
    v = os.environ.get('ARC_PUBLISH')
    return set(x for x in v.split(',') if x) if v else None


def wabun_section(groups=None, soshi=False):
    ps = publish_set()
    out = ''
    for title, group in (groups or WABUN_GROUPS):
        items = ''
        for sid in group:
            if ps is not None and sid not in ps:
                continue
            f = f'data/{sid}/sutra.json'
            if not os.path.exists(os.path.join(ROOT, f)):
                continue
            sut = load(f)
            items += ('      <li><a href="' + sut['page'] + '">\n'
                      '        <span class="name">' + html.escape(sut['title']) + '</span>\n'
                      '        <span class="count">全' + str(sut['dan_count']) + '段（試作）</span>\n'
                      '        <span class="meta">' + html.escape(sut.get('author', '')) + '</span>\n'
                      '        <span class="go">読む</span>\n      </a></li>\n')
        if items:
            out += '    <h3 style="margin-top:28px">' + title + '</h3>\n    <ol class="sutras">\n' + items + '    </ol>\n'
    if out and soshi:
        return ('\n    <h2 id="h-soshi" style="margin-top:40px">真宗の祖師方の書（試作）</h2>\n'
                '    <p class="note" style="margin-top:0">国会図書館で公開されている刊本（保護期間満了）の版面から AI（Claude）が起こした試作で、照合前です。</p>\n' + out)
    if out:
        out = ('\n    <h2 id="h-nihon" style="margin-top:40px">七高僧のうち日本の二祖（試作）</h2>\n'
               '    <p class="note" style="margin-top:0">源信僧都・法然聖人の著作です。国会図書館で公開されている刊本の版面から AI（Claude）が起こした試作で、照合前です。漢文の書き下しも AI の試作（歴史的仮名遣い）です。</p>\n' + out)
    return out


def honbun_index_html():
    """トップの「七高僧・お経の異訳」の一覧（2026-10-27 から自動で作る）"""
    def li(sid):
        sut = load(f'data/{sid}/sutra.json')
        jn = len(sut['juans'])
        st = '書き下し試作' if sut.get('kind') == 'full' else '本文のみ'
        return ('      <li><a href="' + sut['page'] + '">\n'
                '        <span class="name">' + html.escape(sut['title']) + '<small>' + html.escape(sut['full_title']) + '</small></span>\n'
                '        <span class="count">' + (f'{jn}巻　' if jn > 1 else '') + f'全{sut["dan_count"]}段（{st}）</span>\n'
                '        <span class="meta">' + html.escape(sut['translator']) + '　／　大正蔵 第' + str(int(sut['taisho']['vol'])) + '巻 No.' + str(int(sut['taisho']['no'])) + '</span>\n'
                '        <span class="go">読む</span>\n      </a></li>\n')
    ids = honbun_ids(('honbun', 'full'))
    # 2026-10-30：七高僧（論・釈）とお経の異訳（経）を別の大項目にした
    def sec(hid, title, group, intro):
        names = [load(f'data/{x}/sutra.json') for x in group]
        fulls = [n['short'] for n in names if n.get('kind') == 'full']
        now = ('いまは' + '・'.join(fulls) + 'に書き下し（試作）があり、ほかは本文だけです。') if fulls else 'いまは本文だけです。'
        return ('\n    <h2 id="' + hid + '" style="margin-top:40px">' + title + '（準備中）</h2>\n'
                '    <p class="note" style="margin-top:0">' + intro + now + '</p>\n'
                '    <ol class="sutras">\n' + ''.join(li(x) for x in group) + '    </ol>\n')
    out = (sec('h-shichiso', '七高僧の論・釈', [x for x in ids if x not in IYAKU],
               'インド・中国の七高僧の論・釈です。原典の本文（CBETA 版『大正新脩大藏經』）を先に載せ、書き下し・本文の異同・書き下しの比較を一本ずつ加えています。')
           + wabun_section()
           + wabun_section(SOSHI_GROUPS, True)
           + sec('h-iyaku', 'お経の異訳', [x for x in ids if x in IYAKU],
                 '浄土三部経の異訳などのお経です。原典の本文（CBETA 版『大正新脩大藏經』）を先に載せ、書き下しを一本ずつ加えます。')
           + '    ')
    return out


def full_page(sid, gl, tpl):
    """本文先行の作品に書き下しなどを足したもの（kind: full）のページ（2026-10-27）"""
    sut, recs = dan_records3(sid)
    D = []
    for r in recs:
        d = to_page_data(r, gl)
        d['id'] = r['id']; d['no'] = r['no']
        if r.get('dn'): d['dn'] = r['dn']
        D.append(d)
    bun, last = {}, None
    for r in recs:
        if len(sut['juans']) > 1 and r['juan'] != last:
            bun[r['id']] = sut['juans'][str(r['juan'])]['title']
        last = r['juan']
    k = None
    for r in recs:  # 科文（偈頌・長行など）の切れ目も目次の見出しにする
        if r.get('kamon') != k:
            bun[r['id']] = ((bun.get(r['id']) + '・') if r['id'] in bun else '') + r['kamon']
            k = r.get('kamon')
    meta = {'id': sid, 'title': sut['title'], 'taisho': sut['taisho'], 'bun': bun, 'k_tag': 'CBETA版',
            'v_empty': '大正蔵の校勘記に異同なし。', 'v_tag': '校勘記・各派の本文', 'y_tag': sut.get('state', '試作'), 'w_empty': '目立った分かれ目なし。', 'hk_book': '註釈版七祖篇'}
    e = html.escape
    header = ('<nav class="crumb" aria-label="パンくずリスト"><a href="index.html">トップ</a><span class="sep">›</span><a href="index.html#' + ('h-iyaku">お経の異訳' if sut['id'] in IYAKU else 'h-shichiso">七高僧の論・釈') + '</a><span class="sep">›</span><span aria-current="page">' + e(sut['title']) + '</span></nav>\n'
              '    <h1>' + e(sut['title']) + '</h1>\n    <p class="full">' + e(sut['full_title']) + '</p>\n    <p class="by">' + e(sut['translator']) + '</p>\n'
              '    <details class="about">\n      <summary>この聖教について</summary>\n      <p class="lead">' + e(sut.get('about', '')) + '</p>\n'
              '      <p class="lead-note">説明：AI（Claude）による生成　／　本文・書き下し・段の分け方などは<a href="hanrei.html#h-honbun">凡例</a>へ</p>\n    </details>\n'
              '    <div class="only" role="note"><p><b>' + e(sut.get('state', '試作')) + '</b></p><ul>' + ''.join('<li>' + e(x) + '</li>' for x in sut.get('notices', [])) + '</ul></div>')
    colo = ''.join('<p>' + e(c['note']) + '（大正蔵 ' + e(c['ref']) + '）</p><p>' + e(c['text']).replace('\n', '<br>') + '</p>' for c in sut.get('colophon', []))
    if colo:
        colo = '<section class="colo"><h3>底本の奥書・刊記など（本文には入れていないもの）</h3>' + colo + '</section>'
    src = ('<p>本文：『大正新脩大藏經』第' + str(int(sut['taisho']['vol'])) + '巻 No.' + str(int(sut['taisho']['no'])) + ' ' + e(sut['full_title']) + '（CBETA 版、CC BY-NC-SA 4.0）。句読点は CBETA 版により、新式の記号（？！：；——《》など）は除いて句点・読点に改めた。段は『浄土真宗聖典（註釈版）七祖篇』の段を参考にした。</p>\n'
           '    <p>書き下し：AI（Claude）による下書き（試作）。各派の書き下しを見る前に起こし、比較のあとで直した所は原稿に記録した。</p>\n'
           '    <p>本文の異同：大正蔵の校勘記（宋・元・明本など）による違いと、『浄土真宗聖典全書』（本願寺出版社）の本文との違い（巻-頁を付けて短く示す）。</p>\n'
           '    <p>書き下しの比較：音にして読みが変わる所だけを短く引用。本願寺派『浄土真宗聖典（註釈版）七祖篇』（本願寺出版社）、大谷派『真宗聖典 第二版』（東本願寺出版）。頁は刊本による。</p>\n'
           '    <p>ご指摘があれば速やかに対応します。各段の「この段の誤りを報告」からお知らせください。</p>')
    page = (tpl.replace('__TITLE__', e(sut['title'])).replace('__HEADER__', header).replace('__REL__', colo).replace('__SRC__', src)
            .replace('__STATE__', e(sut.get('state', '試作'))).replace('__META__', json.dumps(meta, ensure_ascii=False))
            .replace('__DATA__', json.dumps(D, ensure_ascii=False)))
    page = page.replace('__GLOSSARY__', json.dumps(card_data(gl), ensure_ascii=False) if gl is not None else '{}')
    return sut, page


HONBUN_ORDER = ['daiamidakyo', 'byodogakukyo', 'nyoraie', 'shogongyo', 'shosankyo', 'igyobon', 'junirai', 'joron', 'ronchu',
                'sanamidabutsuge', 'ryakuron', 'anrakushu', 'kangyosho', 'hojisan', 'kannenbomon', 'ojoraisan', 'hanjusan']


def dan_records3(sid):
    sut = load(f'data/{sid}/sutra.json')
    recs = []
    for did in sut['dan_ids']:
        r = load(f'data/{sid}/{did[len(sid) + 1:]}.json')  # 2026-10-27 段IDから作品IDを除いたもの（巻のある作品は jo-001 など）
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
    # 2026-10-22 本文の異同の番号を本文の該当箇所に置く（ページ側で双方向のリンクにする）
    vp = r.get('variant_pos')
    if vp is None:
        vp, st = [], 0
        for v in r['variants']:
            p, st2 = locate_variant(r['text'], v, st)
            if p is None: p, st2 = locate_variant2(r['text'], v, st)
            vp.append(p)
            if p is not None:
                st = st2
    marks = [(p, NOTE_A + str(i + 1) + NOTE_Z) for i, p in enumerate(vp) if p is not None]
    if marks:
        d['kd'] = insert_marks(d.get('kt', r['text']), marks)
        d['vr'] = [i + 1 for i, p in enumerate(vp) if p is not None]
    return d


# ---------------- 本文の異同の番号（2026-10-22） ----------------
# 本文の中の印：  + 番号 (+ q) +   赤字の範囲：  …  。ページ側（nr）でリンクと赤字に置き換える。
NOTE_A, NOTE_Z, RED_A, RED_Z = '\ue010', '\ue011', '\ue012', '\ue013'
_SKIP = set('、。，「」『』〈〉\n\u3000 ')


def _norm(s):
    chars, idx = [], []
    for i, ch in enumerate(s):
        if ch not in _SKIP:
            chars.append(ch); idx.append(i)
    return ''.join(chars), idx


_KJ = str.maketrans('仏来尽寿国弥説発経楽帰声実宝体処応当円竜観歓縁衆真浄恵徳戯悪覚礼万与参伝転軽満猶総証辺両亀聴龍', '佛來盡壽國彌說發經樂歸聲實寶體處應當圓龍觀歡緣眾眞淨惠德戲惡覺禮萬與參傳轉輕滿猶總證邊兩龜聽龍')
_KJ2 = str.maketrans({'雑': '雜', '鉢': '盋', '蔵': '藏', '痴': '癡', '仮': '假', '碍': '礙', '汚': '污', '余': '餘', '双': '雙', '鉄': '鐵', '図': '圖', '画': '畫', '花': '華', '真': '眞', '衆': '眾', '説': '說', '碼': '瑪', '碯': '瑙', '硨': '車', '磲': '𤦲', '迴': '廻', '回': '廻'})


def _kn(s):
    """字体の違い（新字・旧字・異体字）を寄せて比べるための形。"""
    return s.translate(_KJ).translate(_KJ2)


_VAR_AT = {'訳者表記：': '', '凡生西方有九品人': '佛告阿難及韋提希、', '想見西方一切皆是大水': '次作水想。'}


def locate_variant2(text, v, start=0):
    """locate_variant で見つからない注の位置（2026-10-22）。前後の文脈を短くして探し、
    それでもなければ注の中の「…」を本文から探す。最後は段の末尾。必ず位置を返す。"""
    nt, idx = _norm(text); kt = _kn(nt)
    end = lambda e: (idx[e - 1] + 1 if e > 0 else 0)
    for key, at in _VAR_AT.items():  # 本文にない句で、置き場所を決めてあるもの
        if key in v:
            k = text.find(at)
            if k >= 0: return k + len(at), start
    m = re.match(r'(.*?)「(.+?)」(.*?)（', v)
    if m:
        pre, word, post = (_kn(_norm(x)[0]) for x in m.groups())
        alts = [word] + [_kn(_norm(a)[0]) for a in re.findall(r'「(.*?)」', v[m.end():])]
        for c in range(max(len(pre), len(post)), -1, -1):
            pr, po = pre[max(0, len(pre) - c):], post[:c]
            for a in alts:
                a = '' if a == 'なし' else a
                if len(pr + a + po) < 2: continue
                k = kt.find(pr + a + po, start)
                if k < 0 and kt.count(pr + a + po) == 1: k = kt.find(pr + a + po)
                if k >= 0: return end(k + len(pr) + len(a)), k
        for pat, e in [(pre, len(pre)), (post, 0)]:  # 前だけ・後ろだけ
            if len(pat) < 2: continue
            k = kt.find(pat, start)
            if k < 0 and kt.count(pat) == 1: k = kt.find(pat)
            if k >= 0: return end(k + e), k
    for q in re.findall(r'「([^」]+)」', v):
        for part in re.split(r'[…＊（）()]', q):
            a = _kn(_norm(part)[0])
            if not a or a == 'なし' or (len(a) < 2 and kt.count(a) != 1): continue
            k = kt.find(a, start)
            if k < 0: k = kt.find(a)
            if k >= 0: return end(k + len(a)), k
    return len(text), start


def locate_variant(text, v, start=0):
    """三部経の異同「前「語」後（大正蔵）／…」から、本文の中の語の終わりの位置を探す。
    異同は本文の順に並んでいるので、前の異同の後ろから探す。見つからなければ (None, start)。"""
    m = re.match(r'(.*?)「(.+?)」(.*?)（', v)
    if not m:
        return None, start
    pre, word, post = (_norm(x)[0] for x in m.groups())
    if not (pre or post):
        return None, start
    nt, idx = _norm(text)
    alts = [word] + [_norm(a)[0] for a in re.findall(r'「(.*?)」', v[m.end():])]
    for a in alts:
        a = '' if a == 'なし' else a
        pat = pre + a + post
        k = nt.find(pat, start)
        if k < 0 and nt.count(pat) == 1:
            k = nt.find(pat)
        if k >= 0:
            e = k + len(pre) + len(a)
            return (idx[e - 1] + 1 if e > 0 else 0), k
    return None, start


def insert_marks(s, marks):
    """本文（用語の印を含んでもよい）の、印を除いた文字の位置に、marks [(位置, 文字列)] を差し込む。
    用語の印の中に入る所は、用語の終わりの後ろへずらす（ボタンの中にリンクを入れない）。"""
    marks = sorted(marks, key=lambda x: x[0])
    out, plain, inside, pend, j = [], 0, False, [], 0
    i = 0
    while i < len(s):
        while j < len(marks) and marks[j][0] == plain:
            pend.append(marks[j][1]); j += 1
        if pend and not inside:
            out.extend(pend); pend = []
        ch = s[i]
        if ch == OPEN:
            k = s.index(MID, i)
            out.append(s[i:k + 1]); i = k + 1; inside = True; continue
        if ch == CLOSE:
            out.append(ch); i += 1; inside = False
            if pend:
                out.extend(pend); pend = []
            continue
        out.append(ch); i += 1; plain += 1
    while j < len(marks):
        pend.append(marks[j][1]); j += 1
    out.extend(pend)
    return ''.join(out)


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


# ---------------- 共通のフッター ----------------
# どのページにも <!--SITEFOOT--><!--/SITEFOOT--> の差し込み口を置き、ここで同じフッターを入れる。
# 最終更新日は、フッターを除いた中身が前回と変わったページだけ、その日の日付にする（data/updated.json に記録）。
STATIC_PAGES = ['index.html', 'search.html', 'hanrei.html', 'log.html', 'about.html', '404.html']  # 学習ノート notes/negai.html は 2026-10-22 取り下げ（見直し中）
# 御文章のページ（gobunsho/、books/rennyo/gobunsho/tools/teihon_page.py --site で作る）は、フッターの本文の出典だけ替える
GOBUNSHO_SRC = '本文は稲葉昌丸編『諸版対校 五帖御文定本』（国立国会図書館デジタルコレクション）によります。'
FOOT_RE = re.compile(r'<!--SITEFOOT-->.*?<!--/SITEFOOT-->', re.S)
FORM = 'https://docs.google.com/forms/d/e/1FAIpQLSc5RfL1Fe6LmxCJ-X9FJDtBvTU20oiEQHAJYy-350Z-IsOZQQ/viewform'

# 各ページのヘッダー（.site）に小さな検索窓を足す。ページごとのひな形は直さず、フッターの小さなスクリプトで差し込む。
HEAD_SEARCH = (
    '<style>.site{gap:12px}.site .hsf{margin:0 0 0 auto;flex:0 1 11em;min-width:0;transition:flex-basis .2s}.site .hsf:focus-within{flex-basis:16em}'
    '.site .hsf input{width:100%;box-sizing:border-box;font:inherit;font-size:13px;line-height:1.4;padding:3px 12px;border:1px solid var(--rule,#e7e7e7);'
    'border-radius:999px;background:var(--paper,#fff);color:var(--ink,#1c1c1c)}'
    '.site .hsf input:focus-visible{outline:2px solid var(--accent,#284a8a);outline-offset:1px}'
    '@media (max-width:520px){.site .hsf{flex-basis:7.5em}.site .hsf:focus-within{flex-basis:11em}}</style>'
    '<script>(function(){var s=document.querySelector(".site");if(!s||/\\/search(\\.html)?$/.test(location.pathname))return;'
    'var f=document.createElement("form");f.className="hsf";f.action="/search";f.setAttribute("role","search");'
    'f.innerHTML=\'<input type="search" name="q" placeholder="検索" aria-label="このノートを検索" autocomplete="off">\';'
    's.insertBefore(f,s.children[1]||null)})()</script>')


def footer_html(date):
    return ('<style>'
            '.sitefoot{margin-top:56px;padding-top:20px;border-top:1px solid var(--rule,#e7e7e7);font-family:var(--f-ui,system-ui,sans-serif);'
            'font-size:12.5px;line-height:1.75;color:var(--muted,#6f6f6f);display:grid;gap:6px;font-feature-settings:"palt"}'
            '.sitefoot p{margin:0}'
            '.sitefoot nav{display:flex;flex-wrap:wrap;justify-content:center;gap:8px;font-size:13px;margin-bottom:10px}'
            '.sitefoot a{color:inherit;text-underline-offset:3px}'
            '.sitefoot nav a{text-decoration:none;color:var(--ink,#1c1c1c);border:1px solid var(--rule,#e7e7e7);border-radius:999px;padding:4px 14px;line-height:1.5;background:var(--paper,#fff);transition:border-color .15s,color .15s}'
            '.sitefoot nav a:hover,.sitefoot nav a:focus-visible{color:var(--accent,#284a8a);border-color:var(--accent,#284a8a)}'
            '.sitefoot nav a:focus-visible{outline:2px solid var(--accent,#284a8a);outline-offset:2px}'
            '.sitefoot .fbox{border:1px solid var(--rule,#e7e7e7);border-radius:6px;padding:12px 16px;display:grid;gap:4px}'
            '.sitefoot .copy{text-align:center;margin-top:8px}.sitefoot .copy span{display:inline-block;white-space:nowrap}.sitefoot .copy .sep{margin:0 .9em;opacity:.6}'
            '@media (max-width:520px){.sitefoot nav{gap:6px}.sitefoot nav a{padding:4px 12px}.sitefoot .copy .sep{display:none}.sitefoot .copy span{display:block}}'
            '@media print{.sitefoot nav{display:none}}'
            '</style>'
            '<footer class="sitefoot">'
            '<nav aria-label="サイトの案内"><a href="/">トップ</a><a href="/search">検索</a><a href="/hanrei">凡例</a><a href="/glossary">用語集</a>'
            '<a href="/log">開発ログ</a><a href="/about">このノートについて</a>'
            '<a href="' + FORM + '" target="_blank" rel="noopener">ご指摘・ご意見</a></nav>'
            '<div class="fbox"><p>書き下しとその比較・用語の説明は、AI（Claude）を用いて作り、編者が確かめています。</p>'
            '<p>本文は CBETA 版『大正新脩大藏經』によります。このサイトの内容は '
            '<a href="https://creativecommons.org/licenses/by-nc-sa/4.0/deed.ja">CC BY-NC-SA 4.0</a> で公開しています。'
            '　<a href="/hanrei#h-data" style="white-space:nowrap">データ（JSON）</a></p></div>'
            '<p class="copy"><span>© 2026 浄土真宗聖教ノート</span><span class="sep">／</span><span>このページの最終更新 ' + date + '</span></p>'
            '</footer>' + HEAD_SEARCH)


def today():
    from datetime import datetime, timezone, timedelta
    return datetime.now(timezone(timedelta(hours=9))).strftime('%Y-%m-%d')


def apply_footer(path, page, upd, foot=None):
    import hashlib
    assert FOOT_RE.search(page), path + ' にフッターの差し込み口がない'
    bare = FOOT_RE.sub('<!--SITEFOOT--><!--/SITEFOOT-->', page)
    h = hashlib.sha256(bare.encode('utf-8')).hexdigest()
    rec = upd.get(path)
    if not rec or rec['sha256'] != h:
        rec = {'sha256': h, 'date': today()}
        upd[path] = rec
    return FOOT_RE.sub(lambda m: '<!--SITEFOOT-->' + (foot or footer_html)(rec['date']) + '<!--/SITEFOOT-->', page)


def main():
    check = '--check' in sys.argv
    plain = '--no-glossary' in sys.argv  # 用語の印を付けずに作る（移し替えの確認用）
    gpath = os.path.join(ROOT, 'data', 'glossary.json')
    gl = Glossary(load('data/glossary.json')) if (os.path.exists(gpath) and not plain) else None
    results = []
    sutras = {}
    upath = os.path.join(ROOT, 'data', 'updated.json')
    upd = json.load(open(upath, encoding='utf-8')) if os.path.exists(upath) else {}
    upd_before = json.dumps(upd, sort_keys=True)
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
        write(sut['page'], apply_footer(sut['page'], page, upd), check, results)
    # 本文先行（2026-10-25）：本文だけの作品。data/<ID>/sutra.json の kind が honbun のもの。ひな形は honbun.tpl
    htpl = open(os.path.join(ROOT, 'tools', 'templates', 'honbun.tpl'), encoding='utf-8').read()
    for sid in honbun_ids():
        sut, recs = dan_records3(sid)
        D = []
        for r in recs:
            x = {'id': r['id'], 'n': r['n'], 'no': r.get('no', r['n']), 'title': r['title'], 'heading': r.get('heading', False), 'juan': r['juan'],
                 'verse': r.get('verse', False), 'taisho': {'ref': r['taisho']['ref']}, 'text': r['text']}
            if r.get('pages', {}).get('chushakuban_shichiso'):
                x['hp'] = r['pages']['chushakuban_shichiso']
            if r.get('dn'):
                x['dn'] = r['dn']
            D.append(x)
        meta = {k: sut[k] for k in ('id', 'title', 'full_title', 'translator', 'taisho', 'juans')}
        for k in ('juans_label', 'about', 'notices', 'colophon'):
            if sut.get(k):
                meta[k] = sut[k]
        page = htpl.replace('__CRUMB__', ('<a href="index.html#h-iyaku">お経の異訳</a>' if sut['id'] in IYAKU else '<a href="index.html#h-shichiso">七高僧の論・釈</a>')).replace('__TITLE__', html.escape(sut['title'])).replace('__META__', json.dumps(meta, ensure_ascii=False)).replace('__DATA__', json.dumps(D, ensure_ascii=False))
        write(sut['page'], apply_footer(sut['page'], page, upd), check, results)
    # 2026-10-27：本文先行の作品に書き下しなどを足したもの（kind: full）。ひな形は full.tpl
    ftpl = open(os.path.join(ROOT, 'tools', 'templates', 'full.tpl'), encoding='utf-8').read()
    for sid in honbun_ids(('full',)):
        sut, page = full_page(sid, gl, ftpl)
        write(sut['page'], apply_footer(sut['page'], page, upd), check, results)
    # 2026-10-31：和文の作品（刊本の版面から起こしたもの。sutra.json の kind が wabun）。tools/wabun_page.py で作る
    import wabun_page
    for sid in wabun_page.ids(ROOT):
        sut, recs = dan_records(sid)
        page = wabun_page.render(sut, recs)
        wfoot = lambda d, s=sut: footer_html(d).replace('本文は CBETA 版『大正新脩大藏經』によります。', s['source_foot'])
        write(sut['page'], apply_footer(sut['page'], page, upd, wfoot), check, results)
    if gl is not None:
        tpl = open(os.path.join(ROOT, 'tools', 'templates', 'glossary.tpl'), encoding='utf-8').read()
        page = tpl.replace('__TERMS__', json.dumps(glossary_page_data(gl, sutras), ensure_ascii=False))
        write('glossary.html', apply_footer('glossary.html', page, upd), check, results)
    for p in STATIC_PAGES:
        page = open(os.path.join(ROOT, p), encoding='utf-8').read()
        if p == 'index.html':  # 2026-10-27 七高僧・お経の異訳の一覧は sutra.json から作る
            page = re.sub(r'<!--HONBUN-->.*?<!--/HONBUN-->', lambda m: '<!--HONBUN-->' + honbun_index_html() + '<!--/HONBUN-->', page, flags=re.S)
        write(p, apply_footer(p, page, upd), check, results)
    import glob
    gfoot = lambda d: footer_html(d).replace('本文は CBETA 版『大正新脩大藏經』によります。', GOBUNSHO_SRC)
    for f in sorted(glob.glob(os.path.join(ROOT, 'gobunsho', '*.html'))):
        p = 'gobunsho/' + os.path.basename(f)
        page = open(f, encoding='utf-8').read()
        write(p, apply_footer(p, page, upd, gfoot), check, results)
    upd.pop('notes/negai.html', None)
    utext = json.dumps(dict(sorted(upd.items())), ensure_ascii=False, indent=2) + '\n'
    write('data/updated.json', utext, check, results)
    import search_index  # 検索用の索引 data/search.json（data/ から作る）
    write('data/search.json', search_index.build(), check, results)
    bad = [p for p, same in results if not same]
    for p, same in results:
        print(('同じ　' if same else ('違う　' if check else '更新　')) + p)
    if check and bad:
        sys.exit(1)


if __name__ == '__main__':
    main()
