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
import hashlib
import vols  # 2026-11-02 巻ごとのページ
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
SUTRAS = ['daikyo', 'kangyo', 'amida']


def load(path):
    with open(os.path.join(ROOT, path), encoding='utf-8') as f:
        return json.load(f)


def sut_of(sid):
    """作品（巻のページを含む）の sutra.json（2026-11-02）"""
    return dan_records3(sid)[0] if vols.split_of(sid) else load(f'data/{sid}/sutra.json')


def write(path, text, check, results):
    p = os.path.join(ROOT, path)
    old = open(p, encoding='utf-8').read() if os.path.exists(p) else None
    same = old == text
    results.append((path, same))
    if not check and not same:
        with open(p, 'w', encoding='utf-8', newline='\n') as f:
            f.write(text)


def dan_records(sid):
    if vols.split_of(sid):  # 2026-11-02 巻ごとのページ
        return vols.vol_records(sid, dan_records3)
    sut = load(f'data/{sid}/sutra.json')
    recs = []
    for did in sut['dan_ids']:
        n = did[len(sid) + 1:]  # 2026-11-02 作品IDにハイフンがある異本（sangyoojomonrui-ryaku など）に合わせた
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


def publish_set():
    """環境変数 ARC_PUBLISH（カンマ区切りの作品ID）があれば、日本の祖師方の作品はその分だけを一覧・検索に出す（段階公開用）"""
    v = os.environ.get('ARC_PUBLISH')
    return set(x for x in v.split(',') if x) if v else None



# ---------------- トップの目次（2026-11-01 編者：聖典全書の流れで並べる） ----------------
# 大項目（経典／七高僧／宗祖 親鸞聖人／本願寺の相承／蓮如上人／関係典籍。2026-12-11 史料から改めた）→ 人・まとまり → 分類 → 書。
# 表示は 大項目 h3.shelf ＞ 人・まとまり h4.grp ＞ 分類 h5.kind ＞ 書名（スタイルは index.html の「目次の階層」）。
# 書は作品ID、または ('series', 書名, 添え書き, [作品ID…]) で巻ものを一行にまとめる。
# 三部経・御文章は data/ からページを作らないので、一覧の行を STATIC_ITEMS に持つ。
# 作品のパンくずの行き先もこの表から決める（crumb_of）。id は一度公開したら変えない。legacy は前に使っていた id（古いリンクのため残す）。
# aka：書の撰者名がこれと同じなら、一覧の行に撰者を出さない（見出しで分かるため）。
STATIC_ITEMS = {  # 2026-11-02 一冊一行（書名・撰者／訳者・段数）
    'daikyo': ('      <li><a href="daikyo.html"><span class="name">仏説無量寿経<small>大経</small></span>'
               '<span class="by">曹魏 康僧鎧 訳</span><span class="count">2巻　48段</span></a></li>\n'),
    'kangyo': ('      <li><a href="kangyo.html"><span class="name">仏説観無量寿経<small>観経</small></span>'
               '<span class="by">宋 畺良耶舎 訳</span><span class="count">33段</span></a></li>\n'),
    'amida': ('      <li><a href="amida.html"><span class="name">仏説阿弥陀経<small>小経</small></span>'
              '<span class="by">姚秦 鳩摩羅什 訳</span><span class="count">14段</span></a></li>\n'),
    'kyogyo': ('      <li><a href="kyogyo.html"><span class="name">顕浄土真実教行証文類</span>'
               '<span class="by">親鸞聖人</span><span class="count">6巻（8ページ）　418段</span></a></li>\n'),  # 2026-12-05 高田本
    'gobunsho': ('      <li><a href="gobunsho/"><span class="name">帖内御文章<small>五帖八十通</small></span>'
                 '<span class="by">蓮如上人</span><span class="count">5帖　80通</span></a></li>\n'),
}

TOC = [
    {'id': 'h-kyo', 'title': '経典', 'legacy': ['h-iyaku'],
     'note': '浄土三部経は、CBETA 版『大正新脩大藏經』に同書の校勘記の流布本の読みを当てた本文に、書き下し・本文の異同・書き下しの比較・メモを重ねています。異訳は本文を先に載せ、書き下しを一本ずつ加えています。',
     'groups': [
         {'id': 'h-sanbukyo', 'title': '浄土三部経', 'kinds': [(None, [('series', '仏説無量寿経', '巻上・巻下', ['daikyo-jo', 'daikyo-ge'], 'daikyo'), 'kangyo', 'amida'])]},
         {'id': 'h-iyakukyo', 'title': '異訳', 'sub': '無量寿経・阿弥陀経の異訳',
          'kinds': [(None, [('series', '大阿弥陀経', '巻上・巻下', ['daiamidakyo-jo', 'daiamidakyo-ge'], 'daiamidakyo'), ('series', '平等覚経', '巻一・巻二・巻三・巻四', ['byodogakukyo-1', 'byodogakukyo-2', 'byodogakukyo-3', 'byodogakukyo-4'], 'byodogakukyo'), ('series', '無量寿如来会', '巻上・巻下', ['nyoraie-jo', 'nyoraie-ge'], 'nyoraie'), ('series', '荘厳経', '巻上・巻中・巻下', ['shogongyo-jo', 'shogongyo-chu', 'shogongyo-ge'], 'shogongyo'), 'shosankyo'])]},
     ]},
    {'id': 'h-shichiso', 'title': '七高僧',
     'note': 'インド・中国の五祖の論・釈は、CBETA 版『大正新脩大藏經』の本文に書き下しを加えています。源信和尚・源空聖人の書は、国会図書館で公開されている刊本の版面から AI（Claude）が起こした下書きで、照合前です。漢文の書き下しも AI（Claude）の下書き（歴史的仮名遣い）です。',
     'groups': [
         {'id': 'h-ryuju', 'title': '龍樹菩薩', 'sub': '第一祖', 'kinds': [(None, ['igyobon'])]},
         {'id': 'h-tenjin', 'title': '天親菩薩', 'sub': '第二祖', 'kinds': [(None, ['joron'])]},
         {'id': 'h-donran', 'title': '曇鸞大師', 'sub': '第三祖', 'kinds': [(None, [('series', '往生論註', '巻上・巻下', ['ronchu-jo', 'ronchu-ge'], 'ronchu'), 'sanamidabutsuge', 'ryakuron'])]},
         {'id': 'h-doshaku', 'title': '道綽禅師', 'sub': '第四祖', 'kinds': [(None, [('series', '安楽集', '巻上・巻下', ['anrakushu-jo', 'anrakushu-ge'], 'anrakushu')])]},
         {'id': 'h-zendo', 'title': '善導大師', 'sub': '第五祖', 'kinds': [(None, [('series', '観経疏', '玄義分・序分義・定善義・散善義', ['kangyosho-gengi', 'kangyosho-jobun', 'kangyosho-jozen', 'kangyosho-sanzen'], 'kangyosho'), ('series', '法事讃', '巻上・巻下', ['hojisan-jo', 'hojisan-ge'], 'hojisan'), 'kannenbomon', 'ojoraisan', 'hanjusan'])]},
         {'id': 'h-genshin', 'title': '源信和尚', 'sub': '第六祖', 'legacy': ['h-nihon'], 'aka': ['源信僧都', '源信和尚'],
          'kinds': [(None, [('series', '往生要集', '巻上・巻中・巻下（各本・末）', ['ojoyoshu-jo-hon', 'ojoyoshu-jo-matsu', 'ojoyoshu-chu-hon', 'ojoyoshu-chu-matsu', 'ojoyoshu-ge-hon', 'ojoyoshu-ge-matsu'], 'ojoyoshu')])]},
         {'id': 'h-genku', 'title': '源空聖人', 'sub': '第七祖・法然聖人', 'aka': ['法然聖人', '源空聖人'],
          'kinds': [
              ('著述', ['senchakushu', 'jodoshuryakuyomon', 'shogakusho']),
              ('起請文・制誡', ['ichimaikishomon', 'shichikajo', 'soosanmonkishomon', 'ichinengichojikishomon', 'nenbutsugyojakunjo', 'motsugoyuikaimon']),
              ('法語・問答', ['junimondo', 'nenbutsuojogi', 'nenbutsudai', 'genkyuhogo', 'gyakushuseppo', 'nikajogimonkanpu']),
              ('御消息', ['etchukomyobo', 'kurodashonin']),
              ('和語灯録', [('series', '和語灯録', '護法館本　巻第一〜第五', ['wagotoroku-%d' % i for i in range(1, 6)], 'wagotoroku'),
                          ('series', '拾遺和語灯録', '護法館本　巻第六・第七', ['shuiwagotoroku-6', 'shuiwagotoroku-7'], 'shuiwagotoroku')]),
          ]},
     ]},
    {'id': 'h-shuso', 'title': '宗祖 親鸞聖人', 'legacy': ['h-soshi'],
     'note': '顕浄土真実教行証文類は高田山専修寺刊の活字本（明治45年）の版面から、本文・訓点・書き下しを AI（Claude）が起こした下書きです。三帖和讃は文明本の系統の勤行本（明治26年）の版面から AI（Claude）が起こした下書きです。宗祖の和文の聖教、宗祖が書き写して門弟に勧められた書、宗祖の周辺の書を載せています。国会図書館で公開されている刊本（保護期間満了）の版面から AI（Claude）が起こした下書きで、照合前です。',
     'groups': [
         {'id': 'h-shuso-kyogyo', 'title': '顕浄土真実教行証文類', 'kinds': [(None, ['kyogyo'])]},  # 2026-12-05
         {'id': 'h-shuso-wasan', 'title': '三帖和讃', 'kinds': [(None, ['jodowasan', 'kosowasan', 'shozomatsuwasan'])]},  # 2026-12-06 文明本系（哲学書院本）
         {'id': 'h-shuso-wabun', 'title': '宗祖の和文の聖教', 'kinds': [(None, ['sangyoojomonrui-ryaku', 'sangyoojomonrui-ko', 'songoshinzomeimon', 'ichinentanenmoni', 'yuishinshomoni', 'mattosho', 'goshosokushu'])]},  # 2026-11-02 真宗法要 第1冊
         {'id': 'h-shuso-eyo', 'title': '宗祖が書写・依用された書', 'kinds': [(None, ['yuishinsho', 'jirikitarikiji', 'ichinentanenfunbetsuji', 'goseimonogatari'])]},
         {'id': 'h-shuso-shuhen', 'title': '宗祖の周辺', 'kinds': [(None, ['tannisho'])]},
     ]},
    {'id': 'h-sojo', 'title': '本願寺の相承',
     'note': '国会図書館で公開されている刊本（保護期間満了）の版面から AI（Claude）が起こした下書きで、照合前です。',
     'groups': [
         {'id': 'h-kakunyo', 'title': '覚如上人', 'sub': '本願寺第三代', 'aka': ['覚如上人'],
          'kinds': [(None, [('series', '御伝鈔', '巻上・巻下', ['godensho-jo', 'godensho-ge'], 'godensho'), 'shujisho', ('series', '口伝鈔', '巻上・巻中・巻下', ['kudensho-jo', 'kudensho-chu', 'kudensho-ge'], 'kudensho'), 'hongansho', 'gaijasho', 'gangansho', 'saiyosho', 'shussegani', 'kyogyoshinshotaii'])]},
         {'id': 'h-zonkaku', 'title': '存覚上人', 'aka': ['存覚上人'], 'kinds': [(None, ['jimyosho', 'nyoninojokikigaki', ('series', '浄土真要鈔', '本・末', ['jodoshinyosho-hon', 'jodoshinyosho-matsu'], 'jodoshinyosho'), 'shojinhongaishu', ('series', '破邪顕正鈔', '巻上・巻中・巻下', ['hajakenshosho-jo', 'hajakenshosho-chu', 'hajakenshosho-ge'], 'hajakenshosho'), 'ketchisho', 'busensho', 'hoonki', 'hokkemondo', 'kenmyosho', 'zonkakuhogo', 'jodokenmonshu'])]},
     ]},
    {'id': 'h-rennyo', 'title': '蓮如上人', 'sub': '本願寺第八代', 'aka': ['蓮如上人'],
     'note': '御文章は帖内の八十通と、帖外の御文章（『蓮如上人遺文』による）を載せています。',
     'groups': [
         {'id': 'h-gobunsho', 'title': '御文章', 'kinds': [(None, ['gobunsho', ('series', '帖外御文章', '年紀・年紀未詳・消息など・真偽未定', ['chogaigobunsho-nenki', 'chogaigobunsho-minen', 'chogaigobunsho-shosoku', 'chogaigobunsho-gi'], 'chogaigobunsho')])]},  # 2026-11-15 帖外
         {'id': 'h-rennyo-sho', 'title': '蓮如上人の著述', 'kinds': [(None, ['shoshingetaii', 'rennyowakashu'])]},
         {'id': 'h-rennyo-kikigaki', 'title': '聞書・言行録', 'kinds': [(None, [('series', '蓮如上人御一代記聞書', '本・末', ['rennyogoichidaikikigaki-hon', 'rennyogoichidaikikigaki-matsu'], 'rennyogoichidaikikigaki'), ('series', '空善聞書', '本体・附', ['kuzenkikigaki-hon', 'kuzenkikigaki-fu'], 'kuzenkikigaki'), 'renjunki', 'jitsugokyuki', 'jitsugoki', 'honganjisahonoshidai', 'mukashimonogatariki', 'eigenkikigaki', 'itokuki', 'hogouragaki'])]},  # 2026-11-14 蓮如上人行実
         {'id': 'h-rennyo-eyo', 'title': '蓮如上人が依用された書', 'kinds': [(None, [('series', '安心決定鈔', '本・末', ['anjinketsujosho-hon', 'anjinketsujosho-matsu'], 'anjinketsujosho')])]},
     ]},
    {'id': 'h-kankei', 'title': '関係典籍', 'legacy': ['h-shiryo'], 'fold': True, 'note': '聖教と並べて読むための典籍を載せています。顕浄土真実教行証文類に引かれている書の該当の箇所と、改邪鈔・御文章の「牛盗人」と並べて読む経の縁は、CBETA 版の本文から必要な所と前後だけを抜き出したものです（牛盗人の関係資料には AI（Claude）の書き下しの下書きを添えています）。臨終の作法（臨終行儀）の関係資料と、親鸞聖人の伝記は、国会図書館で公開されている刊本（保護期間満了）の版面から AI（Claude）が起こした下書きで、照合前です。聖典全書の史料（法然聖人の伝記と念仏の停止、大谷廟堂と門侶、本福寺の記録、葬送の記録、系図・目録など）は、別に「史料」の棚を作って載せる予定です。',
     'groups': [
         {'id': 'h-inmon-genten', 'title': '顕浄土真実教行証文類に引かれる書', 'sub': '引かれている所と前後だけ', 'kinds': [('経', ['higekyo', 'nehangyo', 'kegongyo-rokujukan', 'kegongyo-hachijukan', 'fukukenjakukyo', 'hanjuzanmaikyo', 'daijikkyo', 'shuryogongyo', 'kanjokyo', 'jirinkyo', 'shuissaifukutokuzanmaikyo', 'yakushikyo', 'bonmokyo', 'butsuhongyojikkyo']), ('論', ['jujubibasharon', 'daichidoron', 'kishinron']), ('釈', ['jutsumonsan', 'goehojisan', 'rakuhomonrui', 'kangyogisho-ganjo', 'amidakyogisho-ganjo', 'shokanki', 'kangyogisho-kajo', 'nenbutsuzanmaihooron', 'shushokyoraisangi', 'monjiki', 'makashikan', 'ryujojodobun', 'amidakyosho-kozan', 'benshoron', 'hokkaishidaishomon', 'tendaishikyogi', 'shikyogishuge'])]},  # 2026-12-10 CBETA 版から抜き出し
         {'id': 'h-rinju', 'title': '臨終行儀の関係資料', 'sub': '真宗の聖教ではない書も含む', 'kinds': [(None, ['nijugozanmaikisho', 'rinjugyogi', 'ichigotaiyohimitsushu'])]},  # 2026-12-07
         {'id': 'h-shuso-denki', 'title': '親鸞聖人の伝記', 'sub': '参考。作者も内容も確かでない書を含む', 'kinds': [(None, [('series', '親鸞聖人正明伝', '巻一〜巻四', ['shomyoden-1', 'shomyoden-2', 'shomyoden-3', 'shomyoden-4'], 'shomyoden')])]},  # 2026-12-27 親鸞伝叢書
         {'id': 'h-ushinusubito', 'title': '牛盗人の関係資料', 'sub': '改邪鈔・御文章の「牛盗人」と並べて読む', 'kinds': [(None, ['zohozokyo', 'hoonjurin'])]},  # 2026-12-11 CBETA 版から抜き出し、書き下しを添えた
     ]},
    {'id': 'h-shoshu', 'title': '諸宗の典籍', 'note': '浄土真宗の聖教ではありません。ほかの宗派で大切にされている経と祖師方の書、阿含経と律の抜き出しを、参考に読むために載せています。本文の出どころは書ごとに記しました。書き下しは AI（Claude）の下書きです。',  # 2026-12-27 編者
     'groups': [
         {'id': 'h-hokekyo', 'title': 'お経', 'sub': '', 'kinds': [(None, [('series', '法華経', '方便品・如来寿量品', ['hokekyo-hoben', 'hokekyo-juryo'], 'hokekyo'), 'kongokyo', 'ryogakyo-shikan', 'ryogakyo-jikkan', 'zoagongyo', 'zoitsuagongyo'])]},
         {'id': 'h-ritsu', 'title': '律', 'sub': '', 'kinds': [(None, ['shibunritsu'])]},  # 2026-12-29 編者
         {'id': 'h-tendai', 'title': '天台宗', 'sub': '', 'kinds': [(None, ['mappotomyoki'])]},
         {'id': 'h-nichiren', 'title': '日蓮聖人', 'sub': '', 'kinds': [(None, ['risshoankokuron'])]},
         {'id': 'h-dogen', 'title': '道元禅師', 'sub': '', 'kinds': [(None, ['bendowa', 'shobogenzo'])]},
         {'id': 'h-ippen', 'title': '一遍上人', 'sub': '', 'kinds': [(None, ['ippengoroku'])]},
         {'id': 'h-hekigan', 'title': '禅の語録', 'sub': '', 'kinds': [(None, [('series', '碧巌録', '巻第一〜巻第十', ['hekiganroku-%d' % i for i in range(1, 11)], 'hekiganroku')])]},
         {'id': 'h-myoe', 'title': '明恵上人', 'sub': '', 'kinds': [(None, [('series', '摧邪輪', '巻上・巻中・巻下', ['zaijarin-jo', 'zaijarin-chu', 'zaijarin-ge'], 'zaijarin')])]},
     ]},
]


def _toc_ids(x):
    return x[3] if isinstance(x, tuple) else [x]


def series_list():
    """何ページかに分かれる書（巻もの）の一覧：[(slug, 書名, 添え書き, [作品ID…], 大項目, 人・まとまり)]。
    2026-11-01 夜 編者：何ページかに分かれる書は、書全体の一覧ページ（<slug>.html）を一つ持つ（編集方針 4）"""
    out = []
    for sh in TOC:
        for g in sh['groups']:
            for _, items in g['kinds']:
                for x in items:
                    if isinstance(x, tuple) and len(x) > 4:
                        out.append((x[4], x[1], x[2], x[3], sh, g))
    return out


def series_of(sid):
    """巻（作品ID）が属する巻ものの slug と書名。巻ものでなければ None"""
    for slug, name, _, ids, _, _ in series_list():
        if sid in ids:
            return slug, name
    return None


def crumb_of(sid):
    """作品のパンくず（トップの大項目への行き先と名前）"""
    for sh in TOC:
        for g in sh['groups']:
            for _, items in g['kinds']:
                if any(sid in _toc_ids(x) for x in items):
                    return sh['id'], sh['title']
    return 'h-sutras', '収録'


def _shown(sid, ps):
    """いま一覧に出す作品か（段階公開：ARC_PUBLISH があれば和文の作品はその分だけ）"""
    if sid in STATIC_ITEMS:
        return True
    if vols.split_of(sid):  # 巻のページは書で決める
        sid = vols.split_of(sid)[0]
    f = os.path.join(ROOT, 'data', sid, 'sutra.json')
    if not os.path.exists(f):
        return False
    if ps is not None and load(f'data/{sid}/sutra.json').get('kind') == 'wabun' and sid not in ps:
        return False
    return True


def _src_label(sut):
    s = sut.get('source')
    if isinstance(s, dict) and s.get('short'):
        t = s['short']
        return '底本：『' + t.split('（')[0] + '』' + (('（' + t.split('（', 1)[1]) if '（' in t else '')
    return ''


def _item_html(sid, aka):
    """目次の一行（2026-11-02 編者：一冊一行、撰者は残す）"""
    if sid in STATIC_ITEMS:
        return STATIC_ITEMS[sid]
    sut = sut_of(sid)
    e = html.escape
    if sut.get('kind') == 'wabun':
        by = sut.get('author') or ''  # 2026-11-02 撰者はいつも出す（編者）
        cnt = str(sut['dan_count']) + '段'
        name = e(sut['title'])
    else:
        jn = len(sut['juans'])
        by = re.sub(r'\s+', ' ', sut.get('translator', '')).strip()
        cnt = (f'{jn}巻　' if jn > 1 else '') + f'{sut["dan_count"]}段'
        if sut.get('cat'):  # 2026-12-10 引文の原典（抄）は全文でないので巻数を出さない
            cnt = f'抜き出し {sut["dan_count"]}段'
        name = e(sut['title']) + '<small>' + e(sut['full_title']) + '</small>'
    return ('      <li><a href="' + sut['page'] + '"><span class="name">' + name + '</span>'
            + (('<span class="by">' + e(by) + '</span>') if by else '') + '<span class="count">' + cnt + '</span></a></li>\n')


def _series_html(name, sub, ids, slug=None, aka=()):
    """目次の巻ものの行（2026-11-02 編者：書のリンクだけにし、巻は書全体の一覧ページで選ぶ）"""
    e = html.escape
    total, by = 0, ''
    for sid in ids:
        sut = sut_of(sid)
        total += sut['dan_count']
        by = by or sut.get('author') or re.sub(r'\s+', ' ', sut.get('translator', '')).strip()
    href = (slug + '.html') if slug else sut_of(ids[0])['page']
    return ('      <li><a href="' + href + '"><span class="name">' + e(name) + '<small>' + e(sub) + '</small></span>'
            + (('<span class="by">' + e(by) + '</span>') if by else '')
            + '<span class="count">' + _vols_label(ids) + '　' + str(total) + '段</span></a></li>\n')


def _vols_label(ids):
    """巻の数。巻の本・末を分けた書（往生要集）は「3巻（6ページ）」"""
    if ids[0].startswith('hokekyo-'):  # 法華経は巻でなく品ごとのページ
        return str(len(ids)) + '品'
    n = len({re.sub(r'-(hon|matsu)$', '', i) for i in ids})
    if n == 1:
        n = len(ids)
    return str(n) + '巻' + ('（' + str(len(ids)) + 'ページ）' if n != len(ids) else '')


GRP_CSS = ('    <style>details.grp{margin:14px 0 0}details.grp>summary{list-style:none;cursor:pointer;display:flex;align-items:baseline;gap:10px;padding:4px 4px 4px 0}'
           'details.grp>summary::-webkit-details-marker{display:none}details.grp>summary h4.grp{margin:0;flex:1}'
           'details.grp>summary::after{content:"";flex:none;align-self:center;width:.4em;height:.4em;border-right:2px solid var(--muted);border-bottom:2px solid var(--muted);transform:rotate(45deg);transition:transform .15s;margin:0 6px 4px 0}'
           'details.grp[open]>summary::after{transform:rotate(-135deg);margin-bottom:0}details.grp>summary .n{font-size:12.5px;color:var(--muted);white-space:nowrap}'
           'details.grp>summary:hover h4.grp{color:var(--accent)}details.grp>summary:focus-visible{outline:2px solid var(--accent);outline-offset:2px;border-radius:4px}'
           'details.grp>ol.sutras,details.grp>h5.kind{margin-left:2px}</style>\n')
TOC_JS = (  # 2026-11-02 目次の折りたたみ：飛び先を開く・書名で絞り込む（スクロールの見張りは置かない）
    '    <script>(function(){var toc=document.querySelector(".toc");if(!toc)return;'
    'var S=[].slice.call(toc.querySelectorAll("details.shelf")),G=[].slice.call(toc.querySelectorAll("details.grp")),gsaved=null;'
    'function op(id){var el=id&&document.getElementById(id);if(!el)return;var d=el.matches("details.shelf")?el:(el.dataset.shelf?document.getElementById(el.dataset.shelf):el.closest("details.shelf"));'
    'if(d){d.open=true;if(el.matches("details.grp"))el.open=true;(el.matches("span[data-shelf]")?d:el).scrollIntoView();}}'
    'function fromHash(){op(decodeURIComponent(location.hash.slice(1)))}'
    'addEventListener("hashchange",fromHash);fromHash();'
    '[].forEach.call(document.querySelectorAll(".toc-jump a"),function(a){a.addEventListener("click",function(ev){var id=a.getAttribute("href").slice(1);if(location.hash==="#"+id){ev.preventDefault();op(id)}})});'
    'var q=document.getElementById("tocq"),none=document.getElementById("toc-none"),saved=null;if(!q)return;'
    'q.addEventListener("input",function(){var v=q.value.trim();'
    'if(v&&!saved){saved=S.map(function(d){return d.open});gsaved=G.map(function(g){return g.open})}'
    'var any=false;S.forEach(function(d,i){var hit=false;'
    '[].forEach.call(d.querySelectorAll("ol.sutras"),function(ol){var k=false;[].forEach.call(ol.children,function(li){var m=!v||li.textContent.indexOf(v)>=0;li.hidden=!m;if(m)k=true});ol.hidden=v&&!k;'
    'var h=ol.previousElementSibling;if(h&&h.matches("h5.kind"))h.hidden=v&&!k;if(k)hit=true});'
    '[].forEach.call(d.querySelectorAll("details.grp"),function(g){var k=[].some.call(g.querySelectorAll("ol.sutras"),function(ol){return !ol.hidden});g.hidden=v&&!k;if(v)g.open=k});'
    '[].forEach.call(d.querySelectorAll("h4.grp"),function(h){if(h.parentNode.matches("summary"))return;var n=h.nextElementSibling,k=false;while(n&&!n.matches("h4.grp")){if(n.matches("ol.sutras")&&!n.hidden)k=true;n=n.nextElementSibling}h.hidden=v&&!k});'
    'd.hidden=v&&!hit;if(v){d.open=hit;}if(hit)any=true});'
    'if(!v&&saved){S.forEach(function(d,i){d.open=saved[i]});G.forEach(function(g,i){g.open=gsaved[i]});saved=null}'
    'none.hidden=!v||any})})()</script>\n')


def toc_html():
    """トップの「収録」の目次（2026-11-01 から TOC の表で作る）"""
    ps = publish_set()
    e = html.escape
    body, jump = '', ''
    for sh in TOC:
        n_works, gout = 0, ''
        for g in sh['groups']:
            aka = sh.get('aka', []) + g.get('aka', [])
            kout = ''
            for kind, items in g['kinds']:
                lis = ''
                for x in items:
                    if isinstance(x, tuple):
                        ids = [s for s in x[3] if _shown(s, ps)]
                        if ids:
                            lis += _series_html(x[1], x[2], ids, x[4] if len(x) > 4 else None, aka)
                            n_works += 1
                    elif _shown(x, ps):
                        lis += _item_html(x, aka)
                        n_works += 1
                if lis:
                    kout += (('    <h5 class="kind">' + e(kind) + '</h5>\n') if kind else '') + '    <ol class="sutras">\n' + lis + '    </ol>\n'
            if kout and sh.get('fold'):  # 2026-12-11 関係典籍は組ごとに開け閉めする（はじめは閉じる）
                gn = kout.count('<li><a ')
                gout += (''.join('    <span id="' + l + '"></span>\n' for l in g.get('legacy', []))
                         + '    <details class="grp" id="' + g['id'] + '"><summary><h4 class="grp">' + e(g['title'])
                         + (('<small>' + e(g['sub']) + '</small>') if g.get('sub') else '') + '</h4><span class="n">' + str(gn) + '本</span></summary>\n' + kout + '    </details>\n')
            elif kout:
                gout += (''.join('    <span id="' + l + '"></span>\n' for l in g.get('legacy', []))
                         + '    <h4 class="grp" id="' + g['id'] + '">' + e(g['title'])
                         + (('<small>' + e(g['sub']) + '</small>') if g.get('sub') else '') + '</h4>\n' + kout)
        body += ('\n' + ''.join('    <span id="' + l + '" data-shelf="' + sh['id'] + '"></span>\n' for l in sh.get('legacy', []))
                 + '    <details class="shelf" id="' + sh['id'] + '"><summary><h3 class="shelf">' + e(sh['title'])
                 + (('<small>' + e(sh['sub']) + '</small>') if sh.get('sub') else '') + '</h3>'
                 + '<span class="n">' + (str(n_works) + '本' if n_works else '準備中') + '</span></summary>\n'
                 + (('    <p class="note shelf-note">' + e(sh['note']) + '</p>\n') if sh.get('note') else '')
                 + gout + '    </details>\n')
        jump += ('      <a href="#' + sh['id'] + '"' + ('' if n_works else ' class="empty"') + '>' + e(sh['title'])
                 + '<span>' + (str(n_works) if n_works else '準備中') + '</span></a>\n')
    # 2026-12-10 巻ものの行に巻の札を出す（一覧ページを通らずに巻へ）。探す窓は棚の札より上に
    for g in vol_groups():
        a = '<li><a href="' + g['list'].lstrip('/') + '">'
        i = body.find(a)
        if i == -1 or len(g['vols']) < 2:
            continue
        j = body.find('</a></li>', i) + len('</a>')
        body = (body[:j] + '<ul class="vols" aria-label="' + e(g['name']) + 'の巻">'
                + ''.join('<li><a href="' + e(h.lstrip('/')) + '">' + e(l) + '</a></li>' for l, h in g['vols']) + '</ul>' + body[j:])
    return ('\n    <p class="tocq"><input type="search" id="tocq" placeholder="書名・巻・撰者で探す" aria-label="書名・巻・撰者で探す（候補から直接開けます）" autocomplete="off"></p>\n'
            + SUG_CSS + '    <ul class="tocsug" id="tocsug" aria-label="書名・巻の候補" hidden></ul>\n'
            '    <nav class="toc-jump" aria-label="収録の目次">\n' + jump + '    </nav>\n'
            '    <script type="application/json" id="tocdata">' + json.dumps(toc_entries(), ensure_ascii=False).replace('</', '<\\/') + '</script>\n'
            + GRP_CSS + '    <div class="toc">' + body + '    </div>\n'
            '    <p class="note toc-none" id="toc-none" hidden>当てはまる書はありません。</p>\n' + TOC_JS + SUG_JS + '    ')


# 2026-12-29 段の rel（並べて読む段へのリンク）と、書き下しの〔？〕（読みの確かでない所。赤字）。
# ある書のページにだけ差し込む（ひな形を変えると、中身の変わらないページの更新日まで動くため）
# 2026-12-31 書き下しを添えた抜き出しの書（honbun.tpl）。書き下しのある書のページにだけ差し込む（ひな形を直すと、ほかの書の更新日まで動くため）
_HB_Y = [('.kan.empty{', '.yomi{font-family:var(--f-text);font-size:17px;line-height:2.4;margin:0}.yomi p{margin:0 0 .6em}.yomi .wn{font-size:.82em;color:var(--muted)}.hatena{color:#c0282d}.ylab{font-size:11.5px;color:var(--muted);letter-spacing:.08em;margin:6px 0 -6px}ul.yn{margin:0;padding-left:1.1em;font-size:13px;color:var(--muted);display:grid;gap:4px}ruby{position:relative;display:inline-block;line-height:1;text-indent:0}rt{font-family:var(--f-ui);font-size:.5em;color:var(--muted);letter-spacing:0}[data-mode="all"] .all .yomi{display:block}@media (max-width:520px){.yomi{font-size:16px}}\n.kan.empty{'),
         ("const J=Object.keys(S.juans)", "const yh=s=>esc(s).replace(/(?:｜([^《｜]+)|([一-鿿㐀-䶿\\u{20000}-\\u{2a6df}々]+))《([^》]+)》/gu,(m,a,b,r)=>'<ruby>'+(a||b)+'<rt>'+r+'</rt></ruby>').replace(/｜/g,'').replace(/〔？〕/g,'<span class=\"hatena\">〔？〕</span>').replace(/〔([^〔〕？\\n]+)〕/g,'<span class=\"wn\">〔$1〕</span>').split('\\n').map(p=>'<p>'+p+'</p>').join('');\nconst J=Object.keys(S.juans)"),
         ("""（大正蔵の本文にこの段に当たる文はありません）</p>')""", """（大正蔵の本文にこの段に当たる文はありません）</p>')
    +(d.y?'<div class="ylab">書き下し（AI の下書き）</div><div class="yomi">'+yh(d.y)+'</div>'+(d.yn&&d.yn.length?'<div class="ylab">読みの注</div><ul class="yn">'+d.yn.map(x=>'<li>'+yh(x).replace(/<\\/?p>/g,'')+'</li>').join('')+'</ul>':''):'')"""),
         ('<span class="st">本文のみ</span>', '<span class="st">本文・書き下し（下書き）</span>'),
         ("+mk(d.text,d.hl)+'</p>';\n}", "+mk(d.text,d.hl)+'</p>'+(d.y?'<div class=\"yomi\">'+yh(d.y)+'</div>':'');\n}"),
         ('状態：本文は CBETA 版のままで、編者による原典との照合はこれからです。', '状態：本文は CBETA 版のままで、編者による原典との照合はこれからです。書き下しは AI（Claude）の下書きで、ほかの書き下しとの突き合わせはしていません。')]


_FULL_REL = [("(d.dn?'<p class=\"dnote\">'+esc(d.dn)+'</p>':'')+",
              "(d.dn?'<p class=\"dnote\">'+esc(d.dn)+'</p>':'')+(d.rel?'<p class=\"dnote drel\">並べて読む：'+d.rel.map(x=>'<a href=\"'+esc(x[1])+'\">'+esc(x[0])+'</a>').join('・')+'</p>':'')+")]
_FULL_Q = [("const wn=s=>s.replace(/〔([^〔〕\\n]*)〕/g,'<span class=\"wn\">〔$1〕</span>');",
            "const wq=s=>s.replace(/〔？〕/g,'<span class=\"wn q\" title=\"読みが確かでない\">〔？〕</span>');\nconst wn=s=>s.replace(/〔([^〔〕\\n]*)〕/g,(m,t)=>t==='？'?wq(m):'<span class=\"wn\">〔'+t+'〕</span>');"),
           ("'</sup>':'')+tm(ruby(p))+'</p>').join('')).join('');", "'</sup>':'')+tm(wq(ruby(p)))+'</p>').join('')).join('');")]


def full_page(sid, gl, tpl):
    """本文先行の作品に書き下しなどを足したもの（kind: full）のページ（2026-10-27）"""
    sut, recs = dan_records3(sid)
    D = []
    for r in recs:
        d = to_page_data(r, gl)
        d['id'] = r['id']; d['no'] = r['no']
        if r.get('dn'): d['dn'] = r['dn']
        if r.get('rel'): d['rel'] = r['rel']  # 2026-12-29 並べて読む段へのリンク [[文字, 住所], …]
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
    for a, z in (_FULL_REL if any(r.get('rel') for r in recs) else []) + (_FULL_Q if any('〔？〕' in (r.get('yomi') or '') for r in recs) else []):
        assert tpl.count(a) == 1, a
        tpl = tpl.replace(a, z)
    if sut.get('y_empty') and not all(r.get('yomi') for r in recs):  # 2026-12-29 書き下しがまだない段のある書（碧巌録）
        for a, z in [('<p class="com empty">—</p>', '<p class="com empty">' + html.escape(sut['y_empty']) + '</p>'), ("getElementById('all-y').innerHTML=D.map(", "getElementById('all-y').innerHTML=D.filter(d=>d.y).map(")]:
            assert tpl.count(a) == 1, a
            tpl = tpl.replace(a, z)
    meta = {'id': sid, 'title': sut['title'], 'taisho': sut['taisho'], 'bun': bun, 'k_tag': 'CBETA版',
            'v_empty': '大正蔵の校勘記に異同なし。', 'v_tag': '校勘記・各派の本文', 'y_tag': st_name(sut.get('state', '')), 'w_empty': '目立った分かれ目なし。', 'hk_book': '註釈版七祖篇'}
    e = html.escape
    header = ('<nav class="crumb" aria-label="パンくずリスト"><a href="index.html">トップ</a><span class="sep">›</span><a href="index.html#' + (crumb_of(sut['id'])[0] + '">' + crumb_of(sut['id'])[1]) + '</a><span class="sep">›</span><span aria-current="page">' + e(sut['title']) + '</span></nav>\n'
              '    <h1>' + ((e(sut['title'].split('\u3000')[0]) + '<span class="sub">' + e(sut['vol']) + '</span>') if sut.get('vol') else e(sut['title'])) + '</h1>\n    <p class="full">' + e(sut['full_title']) + '</p>\n    <p class="by">' + e(sut['translator']) + '</p>\n'
              '    <div class="about">\n      <p class="lead">' + e(sut.get('about', '')) + '</p>\n'
              '      <p class="lead-note">説明：AI（Claude）による生成　／　本文・書き下し・段の分け方などは<a href="hanrei.html#h-honbun">凡例</a>へ</p>\n    </div>\n'
              '    <div class="only" role="note">' + (('<p><b>' + e(st_name(sut.get('state', ''))) + '</b></p>') if st_name(sut.get('state', '')) else '') + '<ul>' + ''.join('<li>' + e(x) + '</li>' for x in sut.get('notices', [])) + '</ul></div>')
    colo = ''.join('<p>' + e(c['note']) + '（大正蔵 ' + e(c['ref']) + '）</p><p>' + e(c['text']).replace('\n', '<br>') + '</p>' for c in sut.get('colophon', []))
    if colo:
        colo = '<section class="colo"><h3>底本の奥書・刊記など（本文には入れていないもの）</h3>' + colo + '</section>'
    if sut.get('src'):  # 2026-12-11 抜き出しの書（雑宝蔵経・法苑珠林）は出典の文を作品ごとに
        src = ('<p>' + e(sut['src']) + '</p>\n'
               '    <p>書き下し：AI（Claude）による下書き。他の書き下しとの突き合わせはしていない。</p>\n'
               '    <p>本文の異同：大正蔵の校勘記（宋・元・明本など。CBETA 版）による違い。</p>\n'
               '    <p>ご指摘があれば速やかに対応します。各段の「この段の誤りを報告」からお知らせください。</p>')
    else:
      src = ('<p>本文：『大正新脩大藏經』第' + str(int(sut['taisho']['vol'])) + '巻 No.' + str(int(sut['taisho']['no'])) + ' ' + e(sut['full_title']) + '（CBETA 版、CC BY-NC-SA 4.0）。句読点は CBETA 版により、新式の記号（？！：；——《》など）は除いて句点・読点に改めた。段は『浄土真宗聖典（註釈版）七祖篇』の段を参考にした。</p>\n'
           '    <p>書き下し：AI（Claude）による下書き。各派の書き下しを見る前に起こし、比較のあとで直した所は原稿に記録した。</p>\n'
           '    <p>本文の異同：大正蔵の校勘記（宋・元・明本など）による違いと、『浄土真宗聖典全書』（本願寺出版社）の本文との違い（巻-頁を付けて短く示す）。</p>\n'
           '    <p>書き下しの比較：音にして読みが変わる所だけを短く引用。本願寺派『浄土真宗聖典（註釈版）七祖篇』（本願寺出版社）、大谷派『真宗聖典 第二版』（東本願寺出版）。頁は刊本による。</p>\n'
           '    <p>ご指摘があれば速やかに対応します。各段の「この段の誤りを報告」からお知らせください。</p>')
    page = (tpl.replace('__TITLE__', e(sut['title'])).replace('__HEADER__', header).replace('__REL__', colo).replace('__SRC__', src)
            .replace('__STATE__', e(st_name(sut.get('state', '')))).replace('__META__', json.dumps(meta, ensure_ascii=False))
            .replace('__DATA__', json.dumps(D, ensure_ascii=False)))
    page = page.replace('__GLOSSARY__', json.dumps(card_data(gl), ensure_ascii=False) if gl is not None else '{}')
    return sut, page


HONBUN_ORDER = ['daiamidakyo', 'byodogakukyo', 'nyoraie', 'shogongyo', 'shosankyo', 'igyobon', 'junirai', 'joron', 'ronchu',
                'sanamidabutsuge', 'ryakuron', 'anrakushu', 'kangyosho', 'hojisan', 'kannenbomon', 'ojoraisan', 'hanjusan']


def dan_records3(sid):
    if vols.split_of(sid):  # 2026-11-02 巻ごとのページ
        return vols.vol_records(sid, dan_records3)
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
        kt = gl.mark(r['text'], kanbun=True, dan=r.get('id'))
        yt = gl.mark(r['yomi'], kanbun=False, dan=r.get('id'))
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
                    forms.append((f, t['id'], tuple(t.get('only') or ())))  # 2026-12-07 only：その段だけで拾う語（即得往生）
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

    def mark(self, s, kanbun, dan=None):
        plain, pos, units = self._plain(s)
        taken = [False] * len(plain)
        found = []
        seen = set()
        for f, tid, only in self.forms:
            if only and dan not in only:
                continue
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
STATIC_PAGES = ['index.html', 'search.html', 'hanrei.html', 'log.html', 'about.html', 'kenri.html', '404.html', 'notes/index.html', 'notes/rinjugyogi.html', 'notes/gojunogi.html', 'notes/seikakuhoin.html', 'notes/nenbutsu-shinjin-hoon-1.html', 'notes/nenbutsu-shinjin-hoon-2.html', 'notes/nenbutsu-shinjin-hoon-3.html', 'notes/myogo.html', 'notes/okite.html']  # 学習ノート notes/negai.html は 2026-10-22 取り下げ（見直し中）。notes/index.html は 2026-11-02 学習ノートの入口（トップから分けた）
# 御文章のページ（gobunsho/、books/rennyo/gobunsho/tools/teihon_page.py --site で作る）は、フッターの本文の出典だけ替える
STATIC_SRC = '本文は CBETA 版『大正新脩大藏經』と、国立国会図書館デジタルコレクションの刊本によります（どの本によるかは各ページに記しています）。'  # 2026-11-02 トップ・凡例など
GOBUNSHO_SRC = '本文は稲葉昌丸編『諸版対校 五帖御文定本』（国立国会図書館デジタルコレクション）によります。'
FOOT_RE = re.compile(r'<!--SITEFOOT-->.*?<!--/SITEFOOT-->', re.S)
FORM = 'https://docs.google.com/forms/d/e/1FAIpQLSc5RfL1Fe6LmxCJ-X9FJDtBvTU20oiEQHAJYy-350Z-IsOZQQ/viewform'

# 各ページのヘッダー（.site）に小さな検索窓を足す。ページごとのひな形は直さず、フッターの小さなスクリプトで差し込む。
HEAD_SEARCH = (
    '<style>.site{gap:12px}.site b a::before{content:"";display:inline-block;width:46px;height:28px;margin-right:9px;vertical-align:-7px;background:url(/logo-mark.png) center/contain no-repeat}@media (prefers-color-scheme:dark){:root:not([data-theme="light"]) .site b a::before{background-image:url(/logo-mark-dark.png)}}:root[data-theme="dark"] .site b a::before{background-image:url(/logo-mark-dark.png)}@media print{.site b a::before{display:none}}.site .hsf{margin:0 0 0 auto;flex:0 1 11em;min-width:0;transition:flex-basis .2s}.site .hsf:focus-within{flex-basis:16em}'
    '.site .hsf input{width:100%;box-sizing:border-box;font:inherit;font-size:16px;line-height:1.4;padding:3px 12px;border:1px solid var(--line-ui,#767676);'
    'border-radius:999px;background:var(--paper,#fff);color:var(--ink,#1c1c1c)}'
    '.site .hsf input:focus-visible{outline:2px solid var(--accent,#284a8a);outline-offset:1px}'
    '@media (max-width:520px){.site .hsf{flex-basis:7.5em}.site .hsf:focus-within{flex-basis:11em}}</style>'
    '<script>(function(){var s=document.querySelector(".site");if(!s||/\\/search(\\.html)?$/.test(location.pathname))return;'
    'var f=document.createElement("form");f.className="hsf";f.action="/search";f.setAttribute("role","search");'
    'f.innerHTML=\'<input type="search" name="q" placeholder="検索" aria-label="このノートを検索" autocomplete="off">\';'
    's.insertBefore(f,s.children[1]||null)})()</script>')


# 2026-12-06 全ページ共通の見やすさ（デジタル庁デザインシステムを参考）：操作する部品の枠は背景と 3:1 以上、入力欄は 16px、読んだリンクは色を変える
SITE_A11Y = (':root{--line-ui:#767676;--visited:#5b3a8c}'
             '@media (prefers-color-scheme:dark){:root:not([data-theme="light"]){--line-ui:#8f8f8b;--visited:#c3a6ee}}'
             ':root[data-theme="dark"]{--line-ui:#8f8f8b;--visited:#c3a6ee}'
             'input[type="search"],select{border-color:var(--line-ui)!important}'
             '.tocq input{font-size:16px!important}'
             '.toc ol.sutras a:visited .name,.toc a.sname:visited .name{color:var(--visited)}'
             '.toc ol.sutras a .count::after{content:" ›"}'
             '.sitefoot,.sitefoot nav{font-size:14px!important}')


def fix_title(page):
    """題を「書名｜浄土真宗聖教ノート」にそろえる（2026-12-06）。状態は題に入れない"""
    def f(m):
        t = m.group(1).replace('（試作）', '').replace('（下書き）', '').replace('（校閲中）', '').strip()
        if '浄土真宗聖教ノート' not in t:
            t += '｜浄土真宗聖教ノート'
        return '<title>' + t + '</title>'
    return re.sub(r'<title>(.*?)</title>', f, page, count=1, flags=re.S)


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
            + SITE_A11Y +
            '</style>'
            '<footer class="sitefoot">'
            '<nav aria-label="サイトの案内"><a href="/">トップ</a><a href="/search">検索</a><a href="/hanrei">凡例</a><a href="/glossary">用語集</a>'
            '<a href="/notes/">学習ノート</a><a href="/log">開発ログ</a><a href="/about">このノートについて</a>'
            '<a href="' + FORM + '" target="_blank" rel="noopener">ご指摘・ご意見</a></nav>'
            '<div class="fbox"><p>書き下し・現代仮名・用語の説明と、刊本から読み取った本文は、AI（Claude）を用いて作っています。このノートの文はすべて校閲を続けています。✓は編者が確かめ終えた段です（条件は凡例「<a href="/hanrei#h-kousetsu">校閲と✓</a>」）。</p>'
            '<p>本文は CBETA 版『大正新脩大藏經』によります。このノートの内容は '
            '<a href="https://creativecommons.org/licenses/by-nc-sa/4.0/deed.ja">CC BY-NC-SA 4.0</a> で公開しています。'
            '　<a href="/hanrei#h-data" style="white-space:nowrap">データ（JSON）</a></p></div>'
            '<p class="copy"><span>© 2026 浄土真宗聖教ノート</span><span class="sep">／</span><span>このページの最終更新 ' + date + '</span></p>'
            '</footer>' + HEAD_SEARCH)


def today():
    from datetime import datetime, timezone, timedelta
    return datetime.now(timezone(timedelta(hours=9))).strftime('%Y-%m-%d')


READER = ('<link rel="stylesheet" href="/reader.css">', '<script src="/reader.js"></script>')


KANSUJI = '〇一二三四五六七八九'


def _kan(n):
    return KANSUJI[n] if n < 10 else ('十' if n == 10 else ('十' + KANSUJI[n - 10] if n < 20 else KANSUJI[n // 10] + '十' + (KANSUJI[n % 10] if n % 10 else '')))


def crumb_items(path):
    """パンくずの並び（トップ › 大項目 › 人・まとまり › 書名）。TOC から決める（2026-11-01）"""
    sid = path.split('.html')[0]
    if path.startswith('gobunsho/'):
        base = [('/#h-rennyo', '蓮如上人'), ('/#h-gobunsho', '御文章')]
        n = path[len('gobunsho/'):].split('.html')[0]
        if n in ('', 'index'):
            return base + [(None, '帖内御文章')]
        if '-' not in n:  # 2026-11-01 一帖一ページ
            return base + [('/gobunsho/', '帖内御文章'), (None, '第' + _kan(int(n)) + '帖')]
        jo, tsu = n.split('-')
        return base + [('/gobunsho/', '帖内御文章'), (None, '第' + _kan(int(jo)) + '帖　第' + _kan(int(tsu)) + '通')]
    if sid == 'kyogyo':  # 2026-12-05 教行信証の書全体の一覧
        return [('/#h-shuso', '宗祖 親鸞聖人'), (None, '顕浄土真実教行証文類')]
    if sid == 'kyogyo-inmon':  # 2026-12-09 引文の一覧
        return [('/#h-shuso', '宗祖 親鸞聖人'), ('/kyogyo', '顕浄土真実教行証文類'), (None, '引文の一覧')]
    if sid.startswith('kyogyo-'):  # 2026-12-05 教行信証の巻のページ
        try:
            k = next(x for x in json.load(open(os.path.join(ROOT, 'data', 'kyogyo', 'kans.json'), encoding='utf-8')) if 'kyogyo-' + x['page'] == path)
            return [('/#h-shuso', '宗祖 親鸞聖人'), ('/kyogyo', '顕浄土真実教行証文類'), (None, k['short'])]
        except StopIteration:
            pass
    for slug, name, _, _, sh, g in series_list():  # 2026-11-01 夜 書全体の一覧ページ
        if sid == slug:
            return [('/#' + sh['id'], sh['title']), ('/#' + g['id'], g['title']), (None, name)]
    for sh in TOC:
        for g in sh['groups']:
            for _, items in g['kinds']:
                if any(sid in _toc_ids(x) for x in items):
                    f = os.path.join(ROOT, 'data', sid, 'sutra.json')
                    lab = sid
                    if os.path.exists(f) or vols.split_of(sid):
                        sut = sut_of(sid)
                        t = sut.get('title') or sid
                        lab = (sut.get('short') or t) if '\u3000' in t else t  # 巻・副題のある書は略称（和語灯録 巻一など）
                    so = series_of(sid)
                    if so:  # 巻ものの巻は、書名（一覧ページ）を挟む
                        lab = lab.replace(so[1], '').strip() or lab
                        return [('/#' + sh['id'], sh['title']), ('/#' + g['id'], g['title']), ('/' + so[0], so[1]), (None, lab)]
                    return [('/#' + sh['id'], sh['title']), ('/#' + g['id'], g['title']), (None, lab)]
    return None


def crumb_nav(path):
    items = crumb_items(path)
    if not items:
        return None
    e = html.escape
    out = '<nav class="crumb" aria-label="パンくずリスト"><a href="/">トップ</a>'
    for href, lab in items:
        out += '<span class="sep">›</span>' + ('<a href="' + href + '">' + e(lab) + '</a>' if href else '<span aria-current="page">' + e(lab) + '</span>')
    return out + '</nav>'


# 2026-12-12 編者「資料はずっと校閲中」：題の横の札をやめた（claude/検証段階.md）。確かめ終えた段にだけ✓を付ける。
# data に残る前の状態の名前（試作・下書き・校閲中・編者通読済み）は、すべて札なし（名前は空）に読み替える。
BADGE = {}
STATE_NAME = {'試作': '', '下書き': '', '校閲中': '', '編者通読済み': ''}


def st_name(s):
    s = (s or '').strip()
    return STATE_NAME.get(s, s)


def st_badge(s):
    s = st_name(s)
    return ('<span class="badge ' + BADGE.get(s, 'b-shisaku') + '">' + html.escape(s) + '</span>') if s else ''


LAYER_STATE = re.compile(r'((?:class="lab">|<h[23]>)(?:書き下し|現代仮名))（(?:下書き|試作|校閲中)）')
SITE_STATUS = re.compile(r'(<div class="site"><b>.*?</b>)<span>([^<]+)</span>(</div>)')


_VG = None


def vol_groups():
    """巻ものの巻の並び（2026-12-07）：[{name, list（一覧ページ）, vols:[(巻の名, '/ページ')]}]。巻の切り替え・トップの候補に使う"""
    global _VG
    if _VG is not None:
        return _VG
    ps = publish_set(); out = []
    for slug, name, sub, ids, _, _ in series_list():
        ids = [x for x in ids if _shown(x, ps)]
        if not ids:
            continue
        vs = []
        for x in ids:
            t = sut_of(x)['title']
            vs.append((t.split('\u3000', 1)[1] if '\u3000' in t else t, '/' + sut_of(x)['page']))
        out.append({'name': name, 'list': '/' + slug + '.html', 'vols': vs})
    kf = os.path.join(ROOT, 'data', 'kyogyo', 'kans.json')
    if os.path.exists(kf):
        out.append({'name': '顕浄土真実教行証文類', 'list': '/kyogyo.html', 'vols': [(k['short'], '/kyogyo-' + k['page']) for k in json.load(open(kf, encoding='utf-8'))]})
    out.append({'name': '帖内御文章', 'list': '/gobunsho/', 'vols': [('第' + _kan(i) + '帖', '/gobunsho/%d.html' % i) for i in range(1, 6)]})
    _VG = out
    return out


def toc_entries():
    """トップの絞り込みの候補（2026-12-07）：[表示, 行き先, 撰者, 添え書き]。巻ものは一覧ページと各巻"""
    ps = publish_set(); out = []; u = html.unescape
    vg = {g['list']: g for g in vol_groups()}
    for sh in TOC:
        for g in sh['groups']:
            for _, items in g['kinds']:
                for x in items:
                    if isinstance(x, tuple):
                        ids = [i for i in x[3] if _shown(i, ps)]
                        if not ids:
                            continue
                        by = ''
                        for i in ids:
                            sut = sut_of(i); by = by or sut.get('author') or re.sub(r'\s+', ' ', sut.get('translator', '')).strip()
                        if len(x) > 4:
                            out.append([x[1] + '（全巻の一覧）', x[4] + '.html', by, x[2]])
                        for i in ids:
                            t = sut_of(i)['title']
                            out.append([x[1] + '\u3000' + (t.split('\u3000', 1)[1] if '\u3000' in t else t), sut_of(i)['page'], by, x[2]])
                    elif _shown(x, ps):
                        if x in STATIC_ITEMS:
                            h = STATIC_ITEMS[x]
                            href = re.search(r'href="([^"]+)"', h).group(1)
                            nm = re.search(r'<span class="name">(.*?)(?:<small>(.*?)</small>)?</span>', h)
                            by = re.search(r'<span class="by">(.*?)</span>', h)
                            name, small, by = u(nm.group(1)), u(nm.group(2) or ''), (u(by.group(1)) if by else '')
                            g2 = vg.get('/' + href)
                            out.append([name + (('（全帖の一覧）' if x == 'gobunsho' else '（全巻の一覧）') if g2 else ''), href, by, small])
                            for l, hh in (g2['vols'] if g2 else []):
                                out.append([name + '\u3000' + l, hh.lstrip('/'), by, small])
                        else:
                            sut = sut_of(x)
                            by = sut.get('author') or re.sub(r'\s+', ' ', sut.get('translator', '')).strip()
                            out.append([sut['title'], sut['page'], by, sut.get('full_title') or sut.get('short') or ''])
    return out


# トップの一番上の「続きから読む」（2026-12-07）：このブラウザで最後に開いた書（reader.js が localStorage の arcRecent に覚える）
RECENT_HTML = ('<style>.recent{display:flex;flex-wrap:wrap;align-items:baseline;gap:4px 18px;margin:18px 0 0;padding:12px 16px;border:1px solid var(--line-ui,#767676);border-radius:8px}'
               '.recent[hidden]{display:none}.recent .rl{width:100%;font-size:14px;color:var(--muted)}'
               '.recent a{font-family:var(--f-text);font-size:17px;color:var(--accent);text-underline-offset:3px;padding:4px 0}.recent a small{font-family:var(--f-ui);font-size:13px;color:var(--muted);margin-left:.5em}</style>\n'
               '<nav class="recent" id="recent" aria-label="続きから読む" hidden><span class="rl">続きから読む（このブラウザで最近開いた書）</span></nav>\n'
               '<script>(function(){var n=document.getElementById("recent");if(!n)return;var L=[];try{L=JSON.parse(localStorage.getItem("arcRecent")||"[]")||[]}catch(e){}'
               'L=L.filter(function(x){return x&&typeof x.u==="string"&&x.u.charAt(0)==="/"&&x.t}).slice(0,3);if(!L.length)return;'
               'L.forEach(function(x){var a=document.createElement("a");a.href=x.u+(/^#[\\w-]+$/.test(x.h||"")?x.h:"");a.textContent=x.t;if(x.d&&x.h){var s=document.createElement("small");s.textContent=String(x.d).slice(0,12);a.appendChild(s)}n.appendChild(a)});n.hidden=false})()</script>\n')

# トップの絞り込みの窓に、書名・巻の候補を出す（2026-12-07）。選ぶとそのページへ。Enter で一つ目へ
SUG_CSS = ('<style>.tocsug{list-style:none;margin:6px 0 0;padding:4px 0;border:1px solid var(--line-ui,#767676);border-radius:8px;max-width:28em;background:var(--paper)}'
           '.tocsug[hidden]{display:none}.tocsug a{display:flex;flex-wrap:wrap;gap:0 .7em;align-items:baseline;padding:10px 14px;text-decoration:none;color:var(--ink);font-family:var(--f-text);font-size:16px}'
           '.tocsug a:hover,.tocsug a:focus-visible{background:var(--soft,#f6f6f4);color:var(--accent)}.tocsug small{font-family:var(--f-ui);font-size:13px;color:var(--muted)}</style>\n')
SUG_JS = ('<script>(function(){var q=document.getElementById("tocq"),ul=document.getElementById("tocsug"),d=document.getElementById("tocdata");if(!q||!ul||!d)return;var D=JSON.parse(d.textContent);'
          'function show(){var v=q.value.trim();ul.innerHTML="";if(!v){ul.hidden=true;return}var n=0;'
          'D.some(function(x){if((x[0]+" "+x[2]+" "+x[3]).indexOf(v)<0)return false;var li=document.createElement("li"),a=document.createElement("a");a.href=x[1];a.textContent=x[0];'
          'if(x[2]){var s=document.createElement("small");s.textContent=x[2];a.appendChild(s)}li.appendChild(a);ul.appendChild(li);return ++n>=10});ul.hidden=!n}'
          'q.addEventListener("input",show);q.addEventListener("keydown",function(ev){if(ev.key==="Enter"&&!ul.hidden){var a=ul.querySelector("a");if(a){ev.preventDefault();location.href=a.href}}});show()})()</script>\n')



# 2026-12-11 ルビのぶつかり：reader.css はルビの箱の幅を0にして親字の上にはみ出させる（親字の間を空けない）。
# 親字より長いルビが続くと、隣のルビと重なる（御文章「当流親鸞聖人」など）。重なる所だけ直す：
# まずルビを前後のあいている側へずらし（--rs。ルビの端が親字の端をこえない範囲で）、それでも足りない分だけ
# 前のルビの後ろにすき間を空ける（--rg）。単位は親字の em。ルビの字は親字の半分（rt font-size:.5em）として数える。
# 欄番号（a.ban）と注の番号（sup）の字は、はじめ隠れているか小さいので数えない。何度かけても同じ結果。
_RG_TOK = re.compile(r'<ruby(?: style="[^"]*--r[gs]:[^"]*")?>(.*?)<rt>(.*?)</rt></ruby>|<(/?)(\w+)[^>]*>|([^<]+|<)', re.S)
_RG_BLOCK = {'p', 'div', 'li', 'br', 'td', 'th', 'h1', 'h2', 'h3', 'h4', 'section', 'blockquote', 'dd', 'dt', 'summary'}
def _rg_w(s):
    s = re.sub(r'<[^>]+>', '', s); s = re.sub(r'&[a-z#0-9]+;', 'x', s)
    return sum(0.5 if (ord(c) < 0x2000 or 0xff61 <= ord(c) <= 0xff9f) else 1.0 for c in s if c != '\n')
def _rg_fix(rs):
    """rs：一つの段落のルビ [親字, ルビ, 前のすき間の幅, ov, s, m]。ov は片側のはみ出し、s はずらし（右が正）、m は後ろのすき間"""
    for k, r in enumerate(rs):
        if k == 0:
            continue
        a = rs[k - 1]
        c = (a[3] + a[4]) + (r[3] - r[4]) - r[2] - a[5]
        if c <= 0.01:
            continue
        # 前のルビを左へ（前のルビとのあいだのあき、はみ出しの幅まで）
        before = a[2] - ((rs[k - 2][3] + rs[k - 2][4] + rs[k - 2][5]) if k >= 2 else 0)
        room = min(before - (a[3] - a[4]), abs(a[3]) - max(0.0, -a[4]))
        d = min(c, max(0.0, room)); a[4] -= d; c -= d
        # このルビを右へ（次のルビとのあいだのあき、はみ出しの幅まで）
        after = (rs[k + 1][2] - rs[k + 1][3]) if k + 1 < len(rs) else r[6]
        room = min(after - (r[3] + r[4]), abs(r[3]) - max(0.0, r[4]))
        d = min(c, max(0.0, room)); r[4] += d; c -= d
        if c > 0.01:
            a[5] = round(c + 0.05, 2)
def ruby_gap(page):
    if '<ruby' not in page:
        return page
    out = []; para = []; gap = 0.0; hide = 0
    def close():
        if para:
            para[-1][6] = gap
            _rg_fix(para)
        para.clear()
    for m in _RG_TOK.finditer(page):
        if m.group(1) is not None:
            ov = (_rg_w(m.group(2)) * 0.5 - _rg_w(m.group(1))) / 2
            r = [m.group(1), m.group(2), gap, ov, 0.0, 0.0, 0.0]
            para.append(r); out.append(r); gap = 0.0
        elif m.group(4) is not None:
            out.append(m.group(0)); t = m.group(4).lower()
            if t in _RG_BLOCK:
                close(); gap = 0.0
            elif t in ('a', 'sup'):
                if m.group(3):
                    hide = max(0, hide - 1)
                elif t == 'sup' or 'class="ban"' in m.group(0):
                    hide += 1
        else:
            out.append(m.group(0))
            if not hide:
                gap += _rg_w(m.group(0))
    close()
    res = []
    for x in out:
        if isinstance(x, list):
            st = []
            if abs(x[4]) > 0.005:
                st.append('--rs:%g' % round(x[4], 2))
            if x[5]:
                st.append('--rg:%gem' % x[5])
            res.append('<ruby%s>%s<rt>%s</rt></ruby>' % ((' style="%s"' % ';'.join(st)) if st else '', x[0], x[1]))
        else:
            res.append(x)
    return ''.join(res)

def inject_reader(page, path=''):
    """読み物ページ（表示の切り替え欄 .controls のあるページ）をそろえる（2026-11-01）：
    共通の reader.css・reader.js を差し込み、パンくずを TOC から作り直し、状態の札を外す（2026-12-12 から札はない）"""
    if 'class="controls"' not in page and path not in ('gobunsho/index.html', 'kyogyo.html', 'kyogyo-inmon.html') and path.split('.html')[0] not in [x[0] for x in series_list()]:
        return page
    page = ruby_gap(page)
    # 2026-11-01 夕：ブラウザが古い reader.* を4時間覚えるので（Cloudflare の設定）、中身の md5 を ?v= に付けて、直したらすぐ届くようにする
    page = re.sub(r'<link rel="stylesheet" href="/reader\.css[^"]*">\n?', '', page)
    page = re.sub(r'<script src="/reader\.js[^"]*"></script>\n?', '', page)
    import hashlib
    ver = lambda f: hashlib.md5(open(os.path.join(ROOT, f), 'rb').read()).hexdigest()[:8]
    css = '<link rel="stylesheet" href="/reader.css?v=' + ver('reader.css') + '">'
    js = '<script src="/reader.js?v=' + ver('reader.js') + '"></script>'
    i = page.rfind('</head>'); page = page[:i] + css + '\n' + page[i:]
    i = page.rfind('</body>'); page = page[:i] + js + '\n' + page[i:]
    nav = crumb_nav(path)
    if nav:
        if re.search(r'<nav class="crumb"[^>]*>.*?</nav>', page, re.S):
            page = re.sub(r'<nav class="crumb"[^>]*>.*?</nav>', lambda m: nav, page, count=1, flags=re.S)
        else:  # 御文章の一覧など、パンくずのないページ
            page = re.sub(r'(<div class="site">.*?</div>\n?)', lambda m: m.group(1) + '<header class="sutra" style="padding-block:24px 0">' + nav + '</header>\n', page, count=1, flags=re.S)
    # 2026-12-06 状態の語を検証段階の名前にそろえる（すでに札になっているページも）。「本文へ移動」を足す
    page = re.sub(r'<span class="badge [^"]*">([^<]*)</span>', lambda m: st_badge(m.group(1)), page)
    page = LAYER_STATE.sub(lambda m: m.group(1), page)  # 2026-12-12 層の見出しは「書き下し」「現代仮名」だけ（できているページも）
    page = re.sub(r'<span class="tag">(?:校閲中|下書き|試作)</span>', '', page)
    page = page.replace('（検証段階0）', '')  # 2026-12-12 段階の番号はやめた。data の notices に残る分
    if 'class="skip"' not in page and 'id="root"' in page:
        page = page.replace('<body>', '<body>\n<a class="skip" href="#root">本文へ移動</a>', 1)
    m = SITE_STATUS.search(page)
    if m and 'class="badge' not in page:
        st = m.group(2)
        page = page[:m.start()] + m.group(1) + m.group(3) + page[m.end():]
        badge = st_badge(st)
        i = page.find('<h1')
        j = page.find('</h1>', i)
        k = page.find('<span class="sub">', i, j)
        at = k if k != -1 else j
        page = page[:at] + badge + page[at:]
    e = html.escape
    # 2026-12-07 一覧ページ：題のすぐ下に巻のリンクを並べる（アコーディオンを開かずに巻へ）
    # 2026-12-10 編者「本文までが遠い」：巻の札を大きくして主役にし（段の数を添える）、段の一覧は「段から探す」に一つにまとめてたたむ
    if 'class="vgo"' in page:
        page = re.sub(r'<nav class="vjump".*?</nav>\n?', '', page, flags=re.S)
        page = re.sub(r'<!--VFIND-->.*?<!--/VFIND-->\n?', '', page, flags=re.S).replace('<!--VFINDEND--></details>', '')
        vs = re.findall(r'<details class="vol"><summary><span class="vt">(.*?)</span><span class="vc">(.*?)</span>.*?<p class="vgo"><a href="([^"]+)"', page, re.S)
        if len(vs) > 1:
            nav = '<nav class="vjump" aria-label="巻を読む">' + ''.join('<a href="' + h + '"><span>' + l + '</span><small>' + n + '</small></a>' for l, n, h in vs) + '</nav>\n'
            m = re.search(r'<p class="by">.*?</p>\n?(?:<!--CAUTION-->.*?<!--/CAUTION-->\n?)?', page, re.S) or re.search(r'</h1>\n?', page)
            page = page[:m.end()] + nav + page[m.end():]
            unit = '通' if vs[0][1].endswith('通') else '段'
            i = page.find('<div class="vtools">')
            j = page.rfind('</details>', 0, page.find('<!--SITEFOOT-->')) + len('</details>')
            if 0 <= i < j:
                page = (page[:i] + '<!--VFIND--><details class="vfind"><summary>' + unit + 'から探す<small>（' + ('帖' if unit == '通' else '巻') + 'ごとの' + unit + 'の一覧）</small></summary><!--/VFIND-->\n'
                        + page[i:j] + '<!--VFINDEND--></details>' + page[j:])
    # 2026-12-10 段の目次は、はじめは閉じておく（広い画面で自動で開いていた仕掛けを、できているページからも外す）
    page = re.sub(r"try\{if\(matchMedia\('\(min-width:721px\)'\)\.matches(?:(?!catch).)*?open=true;?\}*catch\(_\)\{\}", '', page)
    # 2026-12-07 巻のページ：帯に置く巻の切り替え（reader.js が帯へ移す）
    page = re.sub(r'<select class="volsel".*?</select>\n?', '', page, flags=re.S)
    page = re.sub(r'<nav class="volnext".*?</nav>\n?', '', page, flags=re.S)
    me = '/' + path
    for g in vol_groups():
        if me in [h for _, h in g['vols']] and len(g['vols']) > 1:
            sel = ('<select class="volsel" aria-label="巻を選ぶ" hidden>'
                   + ''.join('<option value="' + e(h) + '"' + (' selected' if h == me else '') + '>' + e(l) + '</option>' for l, h in g['vols'])
                   + '<option value="' + e(g['list']) + '">書全体の一覧</option></select>\n')
            i = page.find('<script src="/reader.js')
            page = page[:i] + sel + page[i:]
            # 2026-12-10 巻のページの末尾に、前の巻・次の巻
            vs_ = g['vols']; k = [h for _, h in vs_].index(me)
            nx = ''
            if k > 0:
                nx += '<a class="pv" href="' + e(vs_[k - 1][1]) + '"><small>‹ 前</small>' + e(vs_[k - 1][0]) + '</a>'
            if k < len(vs_) - 1:
                nx += '<a class="nx" href="' + e(vs_[k + 1][1]) + '"><small>次</small>' + e(vs_[k + 1][0]) + ' ›</a>'
            f = page.find('<!--SITEFOOT-->'); i = page.rfind('<footer', 0, f)
            i = i if i != -1 else f
            page = page[:i] + '<nav class="volnext" aria-label="前の巻・次の巻">' + nx + '</nav>\n' + page[i:]
            break
    return page


# 2026-12-07 一般公開：検索よけ（meta robots の noindex）を外し、かわりに canonical（arcnote.org の住所）を入れる。
# ひな形や道具（wabun_page.py・kyogyo_page.py・御文章の道具）が noindex を出していても、ここで置き換わる。
# 404.html は検索に載せないので、そのまま。edit.html は build を通らないので noindex のまま。
SITE_URL = 'https://arcnote.org/'
NOINDEX_PAGES = ('404.html',)
ROBOTS_RE = re.compile(r'<meta name="robots"[^>]*>|<link rel="canonical"[^>]*>')


def canon_url(path):
    p = path[:-5] if path.endswith('.html') else path
    if p == 'index':
        p = ''
    elif p.endswith('/index'):
        p = p[:-5]
    return SITE_URL + p


def set_canonical(page, path):
    if path in NOINDEX_PAGES:
        return page
    tag = '<link rel="canonical" href="' + canon_url(path) + '">'
    if ROBOTS_RE.search(page):
        return ROBOTS_RE.sub(lambda m: tag, page, count=1)
    i = page.find('</head>')
    return page[:i] + tag + '\n' + page[i:]


# 2026-12-10 検索と共有の印：meta description（ないページだけ）・OG の印・favicon を、全ページの </head> の前に入れる。
# 毎回 <!--META-->…<!--/META--> を外してから置き直す。ページに手で書いた description があれば、それを使う。
SITE_NAME = '浄土真宗聖教ノート'
META_RE = re.compile(r'<!--META-->.*?<!--/META-->\n?', re.S)
DESC_RE = re.compile(r'<meta name="description" content="([^"]*)">')
ICON_TAGS = ('<link rel="icon" href="/favicon.ico" sizes="48x48"><link rel="icon" href="/icon-192.png" type="image/png" sizes="192x192">'
             '<link rel="apple-touch-icon" href="/apple-touch-icon.png">')
OG_IMAGE = SITE_URL + 'og.png'
DESC_STATIC = {
    'zaijarin.html': '明恵上人高弁が法然聖人の『選択集』を批判した『摧邪輪』三巻の、巻の一覧と段の一覧。浄土真宗の聖教ではない、参考の典籍。',
    'shomyoden.html': '親鸞聖人の伝記『親鸞聖人正明伝』（伝 存覚上人）の巻の一覧と、段の一覧。作者も内容も確かでない、参考の書。',
    '404.html': '',
    'search.html': 'このノートに載せているすべての聖教の本文・書き下し（和文の書は現代仮名）・メモ・書き下しの比較を、まとめて探せます。',
    'gobunsho/index.html': '帖内御文章（蓮如上人）の帖の一覧と、五帖八十通の一覧。',
}
DESC_LAYERS = (('訓点', '訓点'), ('左訓', '左訓'), ('異同', '本文の異同'), ('書き下し', '書き下し'), ('現代仮名', '現代仮名'), ('書き下しの比較', '書き下しの比較'), ('注', '注'))


def meta_desc(page, path):
    """description のないページの説明を、ページの題・撰者・層の名前から作る"""
    if path in DESC_STATIC:
        return DESC_STATIC[path]
    t = re.search(r'<title>(.*?)</title>', page, re.S).group(1).replace('｜' + SITE_NAME, '').strip()
    by = re.search(r'<p class="by">([^<]*)</p>', page) or re.search(r'"translator": ?"([^"]*)"', page)
    who = by.group(1).split('\u3000／\u3000')[0].strip() if by else ''
    head = t + ('（' + who + '）' if who else '')
    if 'class="vjump"' in page:
        return head + 'の巻の一覧と、段の一覧。'
    labs = set(x.strip() for x in re.findall(r'<label[^>]*>(?:<input[^>]*>)?\s*(?:<span[^>]*>)?([^<]{1,12})', page))
    if '本文' not in labs:
        if '引かれている所' in page:
            return head + 'の本文。顕浄土真実教行証文類に引かれている所と、その前後の抜き出し。'
        return head + 'の本文。'
    layers = ['本文'] + [name for lab, name in DESC_LAYERS if lab in labs]
    return head + 'の' + '・'.join(layers) + '。'


def set_meta(page, path):
    page = META_RE.sub('', page)
    m = DESC_RE.search(page)
    desc = html.unescape(m.group(1)) if m else meta_desc(page, path)
    tags = []
    if not m and desc:
        tags.append('<meta name="description" content="' + html.escape(desc, quote=True) + '">')
    if path not in NOINDEX_PAGES:
        t = re.search(r'<title>(.*?)</title>', page, re.S).group(1)
        name = t.replace('｜' + SITE_NAME, '').strip() or SITE_NAME
        og = [('og:type', 'website'), ('og:site_name', SITE_NAME), ('og:locale', 'ja_JP'), ('og:title', name), ('og:description', desc),
              ('og:url', canon_url(path)), ('og:image', note_og_image(page, path) or OG_IMAGE)]
        tags += ['<meta property="' + k + '" content="' + html.escape(v, quote=True) + '">' for k, v in og if v]
        tags.append('<meta name="twitter:card" content="summary_large_image">')
    tags.append(ICON_TAGS)
    i = page.find('</head>')
    return page[:i] + '<!--META-->' + '\n'.join(tags) + '<!--/META-->\n' + page[i:]


NOTE_H1_RE = re.compile(r'<h1>(.*?)</h1>', re.S)
NOTE_SUB_RE = re.compile(r'<p class="sub">(.*?)</p>', re.S)


def note_og_image(page, path):
    """学習ノートの記事の共有の画像（functions/og が題と副題から描く。2026-12-11）。v は題・副題が変わると変わる"""
    m = re.match(r'notes/([a-z0-9-]+)\.html$', path)
    if not m or m.group(1) == 'index':
        return ''
    h = NOTE_H1_RE.search(page)
    if not h:
        return ''
    sub = NOTE_SUB_RE.search(page)
    key = 'r3\n' + re.sub(r'<[^>]+>', '', h.group(1)) + '\n' + (re.sub(r'<[^>]+>', '', sub.group(1)) if sub else '')
    return SITE_URL + 'og/notes/' + m.group(1) + '.png?v=' + hashlib.sha1(key.encode('utf-8')).hexdigest()[:10]


def note_title(page, path):
    """学習ノートの記事の題に「｜学習ノート」を入れる（史料と同じ題の記事があるため。2026-12-10）"""
    if path.startswith('notes/') and path != 'notes/index.html':
        return re.sub(r'<title>([^<｜]*)｜' + SITE_NAME + '</title>', lambda m: '<title>' + m.group(1) + '｜学習ノート｜' + SITE_NAME + '</title>', page, count=1)
    return page


def sitemap_xml(upd):
    """sitemap.xml（2026-12-07）。data/updated.json に載っているページから作る（404 は除く）"""
    rows = []
    for path, rec in sorted(upd.items()):
        if path in NOINDEX_PAGES or not os.path.exists(os.path.join(ROOT, path)):
            continue
        rows.append('<url><loc>' + canon_url(path) + '</loc><lastmod>' + rec['date'] + '</lastmod></url>')
    return ('<?xml version="1.0" encoding="UTF-8"?>\n<urlset xmlns="http://www.sitemaps.org/schemas/sitemap/0.9">\n'
            + '\n'.join(rows) + '\n</urlset>\n')


# 2026-12-11 編者：学習ノートにも聖教のページと同じ帯（題・学習ノートの選択・目次）と、右下の「ページの先頭へ」を付ける。
# ノートの並びは notes/index.html の一覧（ol.nlist）から取る（一覧に足せば、全ノートの帯に行き渡る）。
# 「〜　第一部」「〜　第二部」のように部が続くノートには、本文の終わり（凡例の前）に前の部・次の部へのリンクを置く。
# 差し込んだ所は <!--NOTENAV-->〜<!--/NOTENAV--> で囲み、build のたびに作り直す。最終更新の日付の判断からは外す（apply_footer）。
NOTENAV_RE = re.compile(r'<!--NOTENAV-->.*?<!--/NOTENAV-->\n?', re.S)
NOTE_KAN = '一二三四五六七八九十'  # 部の番号（build.py の KANSUJI とは別）
NOTENAV_CSS = ('<style>'
    '.rbar{position:sticky;top:0;z-index:6;background:var(--paper);border-bottom:1px solid var(--rule);margin:10px -16px 0;padding:0 16px}'
    '.rbar .in{padding:7px 0;display:flex;align-items:center;gap:6px 14px}'
    '.rbar .t{flex:1 1 auto;min-width:0;padding:0;border:0;background:none;text-align:left;cursor:pointer;color:var(--ink);font-family:var(--f-text);font-size:14px;font-weight:700;letter-spacing:.06em;line-height:1.5;white-space:nowrap;overflow:hidden;text-overflow:ellipsis}'
    '.rbar .t:hover{color:var(--accent)}'
    '.rbar select{flex:0 1 auto;min-width:0;width:13em;max-width:32%;font:inherit;font-family:var(--f-ui);font-size:16px;color:var(--ink);background:var(--paper);border:1px solid var(--line-ui,#767676);border-radius:4px;padding:6px 8px}'
    '@media (max-width:600px){.rbar .in{flex-wrap:wrap;padding:6px 0 8px}.rbar .t{flex:1 0 100%}.rbar select{flex:1 1 0;width:auto;max-width:none}}'
    'article.note h2[id]{scroll-margin-top:var(--nbar,64px)}'
    '.totop{position:fixed;right:max(16px,env(safe-area-inset-right));bottom:max(20px,env(safe-area-inset-bottom));width:44px;height:44px;border-radius:50%;border:1px solid var(--rule);background:var(--paper);color:var(--muted);display:grid;place-items:center;text-decoration:none;font-size:18px;line-height:1;box-shadow:0 2px 8px rgba(0,0,0,.08);z-index:5;transform:translateY(calc(100% + 40px));will-change:transform}'
    '.totop.on{transform:translateY(0)}.totop:hover{color:var(--accent);border-color:var(--accent)}.totop:focus-visible{outline:2px solid var(--accent);outline-offset:2px}'
    'nav.volnext{display:flex;flex-wrap:wrap;justify-content:space-between;gap:10px;margin:8px 0 40px}'
    'nav.volnext a{display:inline-flex;align-items:center;min-height:48px;padding:10px 16px;border:1px solid var(--line-ui,#767676);border-radius:8px;font-family:var(--f-text);font-size:17px;color:var(--ink);text-decoration:none}'
    'nav.volnext a.nx{margin-left:auto;font-weight:700}nav.volnext a small{font-family:var(--f-ui);font-size:13px;font-weight:400;color:var(--muted);margin-right:.7em}'
    'nav.volnext a:hover,nav.volnext a:focus-visible{color:var(--accent);border-color:var(--accent)}'
    '@media print{.rbar,.totop,nav.volnext{display:none}}</style>\n')
# 選ぶとそのページ・その節へ。題を押すとページの頭へ。先頭へボタンは題の下の帯が上端に貼り付いたら出す（scroll の見張りは置かない。reader.js と同じ考え）
NOTENAV_JS = ('<script>(function(){var b=document.querySelector(".rbar");if(!b)return;'
    'var red=function(){return matchMedia("(prefers-reduced-motion: reduce)").matches};var top=function(e){if(e)e.preventDefault();scrollTo({top:0,behavior:red()?"auto":"smooth"})};'
    'b.querySelector(".t").addEventListener("click",function(){top()});'
    'var s=b.querySelector(".nsel");s.addEventListener("change",function(){if(s.value)location.href=s.value});'
    'var j=b.querySelector(".njump");j.addEventListener("change",function(){var v=j.value;j.value="";if(!v)return;var h=document.getElementById(v);if(h){h.scrollIntoView({behavior:red()?"auto":"smooth"});history.replaceState(null,"","#"+v)}});'
    'var t=document.getElementById("totop");t.addEventListener("click",top);'
    'var m=document.querySelector(".rsent");if(m&&"IntersectionObserver" in window){new IntersectionObserver(function(es){t.classList.toggle("on",!es[es.length-1].isIntersecting)}).observe(m)}else t.classList.add("on");'
    'var fit=function(){document.documentElement.style.setProperty("--nbar",Math.round(b.offsetHeight+12)+"px")};fit();if("ResizeObserver" in window)new ResizeObserver(fit).observe(b)'
    '})()</script>\n')


def note_list():
    """notes/index.html の一覧から [(住所, 名前)]。名前は副題（small）を除いたもの"""
    s = open(os.path.join(ROOT, 'notes', 'index.html'), encoding='utf-8').read()
    m = re.search(r'<ol class="nlist">(.*?)</ol>', s, re.S)
    out = []
    for h, n in re.findall(r'<a href="([^"]+)"><span class="name">(.*?)</span>', m.group(1) if m else '', re.S):
        out.append((h, html.unescape(re.sub(r'<small>.*?</small>|<[^>]+>', '', n)).strip()))
    return out


def note_nav(page, path):
    """学習ノートの記事に帯・先頭へボタン・部の前後を差し込む（2026-12-11）"""
    page = NOTENAV_RE.sub('', page)
    if not path.startswith('notes/') or path == 'notes/index.html':
        return page
    e = html.escape
    me = '/' + path[:-len('.html')]
    L = note_list()
    name = dict(L).get(me)
    if not name:
        h1 = re.search(r'<h1[^>]*>(.*?)</h1>', page, re.S)
        name = html.unescape(re.sub(r'<[^>]+>', '', h1.group(1))).strip() if h1 else ''
    # 題は帯の左にあるので、選択のほうは「学習ノート…」と出す（長い題が切れて見えないように）。いま読んでいるノートは選べない形で印を付ける
    opts = '<option value="" selected>学習ノート…</option><option value="/notes/">学習ノートの一覧</option>' + ''.join(
        '<option value="' + e(h) + '"' + (' disabled' if h == me else '') + '>' + e(n) + ('（このノート）' if h == me else '') + '</option>' for h, n in L)
    toc = re.search(r'<nav class="ntoc".*?</nav>', page, re.S)
    secs = re.findall(r'<a href="#([\w-]+)">(.*?)</a>', toc.group(0)) if toc else []
    jump = '<option value="">目次…</option>' + ''.join('<option value="' + e(i) + '">' + t + '</option>' for i, t in secs)
    bar = ('<!--NOTENAV-->' + NOTENAV_CSS + '<div class="rsent" aria-hidden="true"></div>'
           '<div class="rbar" role="navigation" aria-label="学習ノートの中の移動"><div class="in">'
           '<button type="button" class="t" aria-label="ページの頭へ（' + e(name) + '）">' + e(name) + '</button>'
           '<select class="nsel" aria-label="学習ノートを選ぶ">' + opts + '</select>'
           '<select class="njump" aria-label="目次">' + jump + '</select>'
           '</div></div><!--/NOTENAV-->\n')
    i = page.find('</header>', page.find('<header class="top">'))
    assert i > 0, path + ' に header.top がない'
    i += len('</header>\n')
    page = page[:i] + bar + page[i:]
    # 部の前後
    m = re.match('^(.*)　第([' + NOTE_KAN + '])部$', name)
    if m:
        parts = {}
        for h, n in L:
            k = re.match('^(.*)　第([' + NOTE_KAN + '])部$', n)
            if k and k.group(1) == m.group(1):
                parts[NOTE_KAN.index(k.group(2))] = (h, k.group(2))
        me_i = NOTE_KAN.index(m.group(2))
        pv, nx = parts.get(me_i - 1), parts.get(me_i + 1)
        if pv or nx:
            nav = ('<!--NOTENAV--><nav class="volnext" aria-label="前の部・次の部">'
                   + ('<a href="' + e(pv[0]) + '"><small>前</small>‹ 第' + pv[1] + '部</a>' if pv else '')
                   + ('<a class="nx" href="' + e(nx[0]) + '"><small>次</small>第' + nx[1] + '部 ›</a>' if nx else '')
                   + '</nav><!--/NOTENAV-->\n')
            k = re.search(r'<h2 id="[\w-]+">凡例</h2>', page)
            at = page.rfind('<section', 0, k.start()) if k else -1
            if at < 0:
                at = page.find('</article>')
            page = page[:at] + nav + page[at:]
    tt = ('<!--NOTENAV--><a href="#" class="totop" id="totop" aria-label="ページの先頭へ戻る" title="ページの先頭へ">↑</a>\n'
          + NOTENAV_JS + '<!--/NOTENAV-->\n')
    i = page.find('<!--SITEFOOT-->')
    return page[:i] + tt + page[i:]


# 2026-12-11 段の関連資料へのリンク（ページの作り方にかかわらず、段の見出しのすぐ後ろに差し込む。毎回外してから置き直す）
# 2026-12-29 諸宗の典籍の経・律と並べて読む段（典拠として示すものではない）
_NARABE = '並べて読む（諸宗の典籍）：<a href="/kongokyo#kongokyo-32">金剛般若波羅蜜経 段32</a>・<a href="/ryogakyo-shikan#ryogakyo-shikan-02">楞伽経（四巻本）段2</a>・<a href="/ryogakyo-jikkan#ryogakyo-jikkan-02">楞伽経（十巻本）段2</a>・<a href="/zoagongyo#zoagongyo-05">雑阿含経 段5</a>・<a href="/shibunritsu#shibunritsu-05">四分律 段5</a>・<a href="/zoitsuagongyo#zoitsuagongyo-03">増一阿含経 段3</a>'
_RYUJU = '龍樹菩薩の出世を予言する偈：<a href="/ryogakyo-jikkan#ryogakyo-jikkan-04">楞伽経（十巻本）段4</a>'
RELATED = {
    'tannisho.html': {'tannisho-27': _NARABE},
    'mattosho.html': {'mattosho-08': _NARABE},
    'gobunsho/5.html': {'gobunsho-5-16': _NARABE},
    'kosowasan.html': {'kosowasan-002': _RYUJU, 'kosowasan-003': _RYUJU, 'kosowasan-013': _NARABE},
    'shoshingetaii.html': {'shoshingetaii-22': _RYUJU},
    'gaijasho.html': {'gaijasho-05': [('『雑宝蔵経』離越被謗縁', '/zohozokyo#zohozokyo-04'), ('『法苑珠林』の引用', '/hoonjurin#hoonjurin-02')]},
    'risshoankokuron.html': {'risshoankokuron-10': 'ここで引かれている書：<a href="/senchakushu">選択本願念仏集</a>'},
    'mappotomyoki.html': {'mappotomyoki-01': 'この書が引かれている所：<a href="/kyogyo-kesin1#dan80">顕浄土真実教行証文類 化身土巻「末法灯明記」</a>'},
    'gobunsho/3.html': {'gobunsho-3-11': [('『雑宝蔵経』離越被謗縁', '/zohozokyo#zohozokyo-04'), ('『法苑珠林』の引用', '/hoonjurin#hoonjurin-02')]},
}
REL_RE = re.compile(r'<!--DANREL-->.*?<!--/DANREL-->', re.S)


def related(page, path):
    page = REL_RE.sub('', page)
    for sid, links in RELATED.get(path, {}).items():
        m = re.search(r'<section class="[^"]+" id="' + re.escape(sid) + r'">\s*(?:<span id="[^"]*"></span>\s*)?<div class="dh">.*?</div>', page, re.S)
        assert m, (path, sid)
        rel = ('<!--DANREL--><p class="relnote" style="margin:2px 0 10px;font-size:13px;color:var(--muted)">'
               + (links if isinstance(links, str) else '「牛盗人」と並べて読む資料：'
                  + '・'.join('<a href="' + u + '">' + html.escape(t) + '</a>' for t, u in links) + '（関係典籍「牛盗人の関係資料」）') + '</p><!--/DANREL-->')
        page = page[:m.end()] + rel + page[m.end():]
    return page


# 2026-12-12 校閲と✓（claude/検証段階.md）：data/kensho.json の校閲済みのうち、指紋がいまの段と合い、赤が0の段に✓。
# ページの頭に <meta name="arc-ks"> を置き、reader.js が段の見出しの横に✓を描く。✓の段がなければ何も足さない。
KS_RE = re.compile(r'<!--KS-->.*?<!--/KS-->\n?', re.S)
_KS = {}


def kensho_data():
    if not _KS:
        import kensho_index
        _KS['idx'] = kensho_index.build()
        p = os.path.join(ROOT, 'data', 'kensho.json')
        _KS['rec'] = (json.load(open(p, encoding='utf-8')).get('p') or {}) if os.path.exists(p) else {}
    return _KS['idx'], _KS['rec']


AKA_LEGEND_RE = re.compile(r'<p class="legend"><span class="dq">赤字</span>は要確認[^<]*?。このページでは \d+ か所。(小さな数字は注。)?</p>\n?')


def aka_legend(page, pid, idx):
    """2026-12-12 編者「赤字の説明が読む人にもわかるように」：題の下の赤字の一行を、校閲の索引の数でそろえる
    （注の赤字・[?]・〔？〕・報告確認中）。赤字のないページは一行を出さない（「小さな数字は注」は残す）"""
    n = sum(d[2] for d in idx[pid]['d']) if pid in idx else 0
    m = AKA_LEGEND_RE.search(page)
    note = bool(m and m.group(1))
    if m:
        page = page[:m.start()] + page[m.end():]
    line = ''
    if n:
        line = ('<span class="dq">赤字</span>は、まだ確かめが済んでいない所です（読み取りや読みに自信がない字・語と、ご報告をいただいて確認中の段）。'
                'このページでは ' + str(n) + ' か所。<a href="/hanrei#h-aka">赤字について</a>')
    if note:
        line += ('　' if line else '') + '小さな数字は注。'
    if not line:
        return page
    tag = '<p class="legend">' + line + '</p>\n'
    if m:
        return page[:m.start()] + tag + page[m.start():]
    i = page.find('<header class="sutra"')
    j = page.find('</header>', i) if i >= 0 else -1
    return page[:j] + '    ' + tag + '  ' + page[j:] if j >= 0 else page


def kensho_meta(page, path):
    page = KS_RE.sub('', page)
    pid = re.sub(r'(/index)?\.html$', '', path).replace('/', '-')
    idx, rec = kensho_data()
    if 'class="controls"' in page or path.startswith('gobunsho/'):
        page = aka_legend(page, pid, idx)
    rp = {d[0]: d[5] for d in idx.get(pid, {'d': []})['d'] if len(d) > 5 and d[5]}
    if rp:  # 報告をいただき確認中の段（data の段の kakunin）。reader.js が段の見出しの下に一行出す
        i = page.rfind('</head>')
        page = page[:i] + '<!--KS--><meta name="arc-rp" content="' + html.escape(json.dumps(rp, separators=(',', ':'))) + '"><!--/KS-->\n' + page[i:]
    if pid not in idx or pid not in rec:
        return page
    ok = {}
    for a, fp, red, *_ in idx[pid]['d']:
        r = rec[pid].get(a) or {}
        if r.get('k') and r.get('kh') == fp and not red:
            ok[a] = r['k']
    if not ok:
        return page
    tag = ('<!--KS--><meta name="arc-ks" content="' + html.escape(json.dumps(ok, ensure_ascii=False, separators=(',', ':')))
           + '" data-all="' + ('1' if len(ok) == len(idx[pid]['d']) else '0') + '"><!--/KS-->\n')
    i = page.rfind('</head>')
    return page[:i] + tag + page[i:]


def apply_footer(path, page, upd, foot=None):
    import hashlib
    page = related(page, path)
    page = set_meta(set_canonical(note_title(fix_title(inject_reader(page, path)), path), path), path)
    page = kensho_meta(page, path)
    assert FOOT_RE.search(page), path + ' にフッターの差し込み口がない'
    bare = NOTENAV_RE.sub('', FOOT_RE.sub('<!--SITEFOOT--><!--/SITEFOOT-->', page))  # 2026-12-11 学習ノートの帯は日付の判断から外す
    h = hashlib.sha256(bare.encode('utf-8')).hexdigest()
    rec = upd.get(path)
    if not rec or rec['sha256'] != h:
        rec = {'sha256': h, 'date': today()}
        upd[path] = rec
    return FOOT_RE.sub(lambda m: '<!--SITEFOOT-->' + (foot or footer_html)(rec['date']) + '<!--/SITEFOOT-->', page)


# 2026-11-02 編者：書全体の一覧ページは巻ごとのアコーディオン（はじめは閉じる。「すべて開く」）
VOL_CSS = ('details.vol{border-bottom:1px solid var(--rule)}details.vol summary{cursor:pointer;list-style:none;display:flex;align-items:baseline;gap:12px;padding:14px 2px}'
           'details.vol summary::-webkit-details-marker{display:none}details.vol summary::before{content:"";align-self:center;width:0;height:0;border-left:6px solid var(--muted);border-block:5px solid transparent;transition:transform .15s}'
           'details.vol[open] summary::before{transform:rotate(90deg)}.vt{font-family:var(--f-text);font-size:19px;font-weight:700;letter-spacing:.06em}.vc{font-size:13px;color:var(--muted)}'
           'details.vol summary:hover .vt{color:var(--accent)}.vgo{margin:0 0 4px 18px;font-size:14px}.vgo a{color:var(--accent)}details.vol ol{margin-bottom:14px}'
           '.vtools{display:flex;justify-content:flex-end;margin:22px 0 0;border-bottom:1px solid var(--rule);padding-bottom:6px}.vtools button{font:inherit;font-size:13px;color:var(--accent);background:none;border:0;cursor:pointer;padding:4px 2px}\n')
VOL_TOOLS = '<div class="vtools"><button type="button" id="vall">すべて開く</button></div>\n'
VOL_JS = ('<script>(function(){var b=document.getElementById("vall");if(!b)return;var D=[].slice.call(document.querySelectorAll("details.vol"));'
          'function up(){b.textContent=D.every(function(d){return d.open})?"すべて閉じる":"すべて開く"}'
          'b.addEventListener("click",function(){var o=!D.every(function(d){return d.open});D.forEach(function(d){d.open=o});up()});'
          'D.forEach(function(d){d.addEventListener("toggle",up)})})()</script>\n')


SERIES_STYLE = (':root{--paper:#fff;--ink:#1c1c1c;--muted:#6f6f6f;--rule:#e7e7e7;--accent:#284a8a;--doubt:#c8102e;--f-text:"Zen Old Mincho","Hiragino Mincho ProN","Yu Mincho",serif;--f-ui:"Zen Kaku Gothic New","Hiragino Sans","Yu Gothic",system-ui,sans-serif}\n'
    '@media (prefers-color-scheme: dark){:root:not([data-theme="light"]){--paper:#161616;--ink:#e9e9e6;--muted:#a3a39f;--rule:#2e2e2c;--accent:#9db4ea;--doubt:#ff6b7d;color-scheme:dark}}\n'
    ':root[data-theme="dark"]{--paper:#161616;--ink:#e9e9e6;--muted:#a3a39f;--rule:#2e2e2c;--accent:#9db4ea;--doubt:#ff6b7d;color-scheme:dark}\n'
    '*{box-sizing:border-box}body{margin:0;background:var(--paper);color:var(--ink);font-family:var(--f-ui);font-size:16px;line-height:1.8;padding:0 16px 72px}\n'
    '.wrap{max-width:46rem;margin:0 auto}.site{display:flex;justify-content:space-between;padding:20px 0 14px;border-bottom:1px solid var(--rule);font-size:13px}.site b{font-family:var(--f-text);font-size:17px}.site span{color:var(--muted)}\n'
    'h1{font-family:var(--f-text);font-size:clamp(30px,6vw,40px);margin:36px 0 4px;letter-spacing:.08em}.by{font-family:var(--f-text);color:var(--muted);margin:0}.lead{font-size:14px;color:var(--muted);margin:10px 0 0}\n'
    'section{padding-top:26px}h2{font-size:13px;letter-spacing:.12em;color:var(--muted);font-weight:500;margin:0 0 6px;border-bottom:1px solid var(--rule);padding-bottom:4px}h2 a{color:inherit;text-underline-offset:3px}\n'
    'ol{list-style:none;margin:0;padding:0}li a{display:grid;gap:2px;padding:8px 2px;text-decoration:none;color:var(--ink);border-bottom:1px solid var(--rule)}li a:hover{color:var(--accent)}\n'
    '.n{font-size:12.5px;color:var(--accent);min-width:2.6em;font-variant-numeric:tabular-nums}.hd{display:flex;flex-wrap:wrap;align-items:baseline;gap:2px 12px}.f{font-family:var(--f-text);padding-left:44px;color:var(--muted);font-size:15px;line-height:1.7}.ts{font-family:var(--f-text);font-size:16px;color:var(--ink)}.nk{font-size:12.5px;color:var(--muted)}li a:hover .ts,li a:hover .f{color:var(--accent)}\n'
    + VOL_CSS +
    'li.sec{font-family:var(--f-text);font-weight:700;font-size:16px;padding:16px 2px 4px;border-bottom:1px solid var(--rule)}\n'
    'footer{margin-top:32px;font-size:13px;color:var(--muted)}\n')


def _plain_yomi(s):
    s = re.sub(r'《[^》]*》', '', s or '').replace('｜', '')
    s = re.sub(r'\s+', ' ', s).strip()
    s = s.split('。')[0]
    return s[:40] + '…' if len(s) > 40 else s


def series_page(slug, name, sub, ids, ps):
    """巻ものの書全体の一覧ページ（2026-11-01 夜 編者。帖内御文章の八十通の一覧と同じ形）：
    巻ごとに段の番号・題（と題の中の括弧の内容）・書き出しの一句を並べ、各巻のページのその段へ飛ぶ"""
    e = html.escape
    secs, total, src, cite, state, author, kind = '', 0, '', '', '', '', ''
    ids = [s for s in ids if _shown(s, ps)]
    for sid in ids:
        sut, recs = dan_records(sid)
        total += len(recs)
        src = src or sut.get('source_foot', '')
        cite = cite or (sut.get('source') or {}).get('short', '')
        author = author or sut.get('author', '') or re.sub(r'\s+', ' ', sut.get('translator', '')).strip()
        kind = kind or sut.get('kind', '')
        if not cite and sut.get('taisho'):
            cite = '『大正新脩大藏經』第' + str(int(sut['taisho']['vol'])) + '巻 No.' + str(int(sut['taisho']['no'])) + '（CBETA 版）'
        state = sut.get('state') or ('編者通読済み' if sut.get('book') in SUTRAS else state)  # 三部経は編者通読済み（札なし。st_badge が空にする）
        vol = sut['title'].split('\u3000', 1)[1] if '\u3000' in sut['title'] else sut['title']
        vhead = vol.split('（')[0].strip()
        lis = ''
        for r in recs:
            t = (r.get('title') or '').strip()
            if vhead and t.startswith(vhead):
                t = t[len(vhead):].strip('\u3000 ')
            m = re.match(r'^(.*?)[\u3000 ]*（([^（）]*)）$', t)
            main, paren = (m.group(1).strip('\u3000 '), m.group(2)) if m else (t, '')
            if not main:
                main, paren = paren, ''
            first = _plain_yomi(r.get('yomi') or r.get('text'))
            if not main:
                main = first
            if isinstance(r.get('heading'), str) and r['heading']:  # 2026-11-02 巻の中の見出し（往生要集の大文など）
                lis += '<li class="sec">' + e(r['heading']) + '</li>'
            anc = ('dan%02d' % int(r['n'])) if sut.get('book') in SUTRAS else r['id']  # 三部経のページの段の id は dan01 の形
            lis += ('<li><a href="' + sut['page'] + '#' + anc + '"' + ((' data-o="' + e(r['old_id']) + '"') if r.get('old_id') else '') + '><span class="hd"><span class="n">' + str(r['n']) + '</span>'
                    '<span class="ts">' + e(main) + '</span>' + (('<span class="nk">' + e(paren) + '</span>') if paren else '') + '</span>'
                    + (('<span class="f">' + e(first) + '</span>') if first and first != main else '') + '</a></li>')
        secs += ('<details class="vol"><summary><span class="vt">' + e(vol) + '</span><span class="vc">全' + str(len(recs)) + '段</span></summary>'
                 '<p class="vgo"><a href="' + sut['page'] + '">この' + ('品' if sut['page'].startswith('hokekyo') else '巻') + 'を読む ›</a></p><ol>' + lis + '</ol></details>')
    lead = ('この書は ' + str(len(ids)) + ' ページに分けて載せています（全' + str(total) + '段）。巻の名を押すと、その巻のページが開きます。段の題から探すときは、下の「段から探す」を開いてください。'
            + ('本文は国会図書館で公開されている刊本（保護期間満了）の版面から AI（Claude）が起こした下書きで、照合前です。段の題に小さく添えた内容の見出しは、編者側で付けたものです。' if kind == 'wabun'
               else '本文は CBETA 版『大正新脩大藏經』によります。段の題は AI（Claude）が付けたものです。'))
    if ids[0].startswith('hokekyo-'):  # 法華経は二品だけ
        lead = lead.replace('この書は ', 'この経は、二十八品のうち方便品と如来寿量品だけを ', 1).replace('巻の名を押すと、その巻の', '品の名を押すと、その品の') + '浄土真宗の聖教ではありません。'
    import wabun_page
    csut = dan_records(ids[0])[0] if ids else {}
    about = ('<!--CAUTION-->' + wabun_page.caution(csut) + '<!--/CAUTION-->\n<p>' + e(csut['about']) + '</p>\n') if csut.get('caution') else ''  # 2026-12-27 内容の確かでない書は、一覧にも説明と断り書きを出す
    if csut.get('list_note'):  # 2026-12-31 真宗の聖教でないことなどを、一覧の頭でも断る書（摧邪輪）
        about += '<p>' + e(csut['about']) + '</p>\n<p><strong>' + e(csut['list_note']) + '</strong></p>\n'
    badge = st_badge(state)
    page = ('<!doctype html>\n<html lang="ja"><head><meta charset="utf-8"><meta name="viewport" content="width=device-width,initial-scale=1"><meta name="robots" content="noindex,nofollow">\n'
            '<title>' + e(name) + '</title>\n'
            '<link href="https://fonts.googleapis.com/css2?family=Zen+Kaku+Gothic+New:wght@400;500;700&family=Zen+Old+Mincho:wght@400;700&display=swap" rel="stylesheet">\n'
            '<style>\n' + SERIES_STYLE + '</style>\n</head><body><div class="wrap">\n'
            '<div class="site"><b><a href="/" style="color:inherit;text-decoration:none">浄土真宗聖教ノート</a></b></div>\n'
            '<h1>' + e(name) + badge + '</h1><p class="by">' + e('　／　'.join(x for x in (author, sub) if x)) + '</p>\n'
            + about +
            '<p class="lead">' + e(lead) + '</p>\n' + VOL_TOOLS + secs + '\n'
            '<footer>' + e(('底本：' + cite) if cite else '') + '</footer>\n'
            '<!--SITEFOOT--><!--/SITEFOOT--></div>\n' + VOL_JS +
            # 2026-11-02 前の一ページの段へのリンク（<書>#<段ID>）は、その段のある巻のページへ移す
            '<script>(function(){var h=decodeURIComponent(location.hash.slice(1));if(!h)return;var a=[].find.call(document.querySelectorAll("li a"),function(a){return a.hash==="#"+h||a.dataset.o===h});if(a)location.replace(a.hash==="#"+h?a.href:a.href.split("#")[0]+"#"+h)})()</script>\n'
            '</body></html>\n')
    return page, src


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
    for book in SUTRAS:
        for sid in (vols.vol_ids(book, load(f'data/{book}/sutra.json')) if book in vols.SPLIT else [book]):  # 2026-11-02 巻ごとのページ（大経）
            sut, recs = dan_records(sid)
            sutras[sid] = sut
            D = [to_page_data(r, gl) for r in recs]
            if gl is not None:
                for d in D:
                    collect_hits(gl, sid, d)
            tpl = open(os.path.join(ROOT, 'tools', 'templates', book + '.tpl'), encoding='utf-8').read()
            if sid != book:  # 巻のページは題に巻の名を足す
                tpl = tpl.replace('<title>' + sut['title'].split('\u3000')[0] + '</title>', '<title>' + sut['title'] + '</title>', 1).replace('<h1>' + sut['title'].split('\u3000')[0] + '</h1>', '<h1>' + sut['title'].split('\u3000')[0] + '<span class="sub">' + sut['vol'] + '</span></h1>', 1)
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
            for k in ('hl', 'ib'):  # 2026-12-10 引文の原典（抄）：引かれた所の印と、教行信証の段へのリンク
                if r.get(k):
                    x[k] = r[k]
            if r.get('yomi'):  # 2026-12-31 書き下し（_HB_Y）
                x['y'] = r['yomi']
                if r.get('yomi_notes'):
                    x['yn'] = r['yomi_notes']
            D.append(x)
        meta = {k: sut[k] for k in ('id', 'title', 'full_title', 'translator', 'taisho', 'juans')}
        for k in ('juans_label', 'about', 'notices', 'colophon'):
            if sut.get(k):
                meta[k] = sut[k]
        hp = htpl
        for a, z in (_HB_Y if any(x.get('y') for x in D) else []):
            assert hp.count(a) == 1, (sid, a[:40])
            hp = hp.replace(a, z)
        page = hp.replace('__CRUMB__', ('<a href="index.html#' + crumb_of(sut['id'])[0] + '">' + crumb_of(sut['id'])[1] + '</a>')).replace('__TITLE__', html.escape(sut['title'])).replace('__META__', json.dumps(meta, ensure_ascii=False)).replace('__DATA__', json.dumps(D, ensure_ascii=False))
        write(sut['page'], apply_footer(sut['page'], page, upd), check, results)
    # 2026-10-27：本文先行の作品に書き下しなどを足したもの（kind: full）。ひな形は full.tpl
    ftpl = open(os.path.join(ROOT, 'tools', 'templates', 'full.tpl'), encoding='utf-8').read()
    for book in honbun_ids(('full',)):
        for sid in (vols.vol_ids(book, load(f'data/{book}/sutra.json')) if book in vols.SPLIT else [book]):  # 2026-11-02 巻ごとのページ
            sut, page = full_page(sid, gl, ftpl)
            write(sut['page'], apply_footer(sut['page'], page, upd), check, results)
    # 2026-10-31：和文の作品（刊本の版面から起こしたもの。sutra.json の kind が wabun）。tools/wabun_page.py で作る
    import wabun_page
    for sid in [v for w in wabun_page.ids(ROOT) for v in (vols.vol_ids(w, load(f'data/{w}/sutra.json')) if w in vols.SPLIT else [w])]:  # 2026-11-02 巻ごとのページ
        sut, recs = dan_records(sid)
        sut['crumb_hid'], sut['crumb_group'] = crumb_of(sid)  # 2026-11-01 パンくずは TOC から
        page = wabun_page.render(sut, recs)
        wfoot = lambda d, s=sut: footer_html(d).replace('本文は CBETA 版『大正新脩大藏經』によります。', s['source_foot'])
        write(sut['page'], apply_footer(sut['page'], page, upd, wfoot), check, results)
    import kyogyo_page  # 2026-12-05 教行信証（巻ごとのページと書全体の一覧）
    kyogyo_page.build(sys.modules[__name__], gl, upd, check, results)
    # 2026-11-01 夜：巻ものの書全体の一覧ページ（<slug>.html）
    ps = publish_set()
    for slug, name, sub, ids, _, _ in series_list():
        if not any(_shown(s, ps) for s in ids):
            continue
        page, src = series_page(slug, name, sub, ids, ps)
        sfoot = lambda d, s=src: footer_html(d).replace('本文は CBETA 版『大正新脩大藏經』によります。', s) if s else footer_html(d)
        write(slug + '.html', apply_footer(slug + '.html', page, upd, sfoot), check, results)
    if gl is not None:
        tpl = open(os.path.join(ROOT, 'tools', 'templates', 'glossary.tpl'), encoding='utf-8').read()
        page = tpl.replace('__TERMS__', json.dumps(glossary_page_data(gl, sutras), ensure_ascii=False))
        write('glossary.html', apply_footer('glossary.html', page, upd, lambda d: footer_html(d).replace('本文は CBETA 版『大正新脩大藏經』によります。', STATIC_SRC)), check, results)
    for p in STATIC_PAGES:
        page = open(os.path.join(ROOT, p), encoding='utf-8').read()
        if p == 'index.html':  # 2026-11-01 収録の目次はすべて TOC から作る（それまでは七高僧・異訳・和文だけ）
            page = re.sub(r'<!--HONBUN-->.*?<!--/HONBUN-->', lambda m: '<!--HONBUN-->' + toc_html() + '<!--/HONBUN-->', page, flags=re.S)
            if '<!--RECENT-->' not in page:  # 2026-12-07 続きから読む（トップの一番上）
                page = page.replace('  <header class="top">', '<!--RECENT--><!--/RECENT-->\n  <header class="top">', 1)
            page = re.sub(r'<!--RECENT-->.*?<!--/RECENT-->', lambda m: '<!--RECENT-->' + RECENT_HTML + '<!--/RECENT-->', page, flags=re.S)
        page = note_nav(page, p)  # 2026-12-11 学習ノートの帯
        write(p, apply_footer(p, page, upd, lambda d: footer_html(d).replace('本文は CBETA 版『大正新脩大藏經』によります。', STATIC_SRC)), check, results)
    import glob
    gfoot = lambda d: footer_html(d).replace('本文は CBETA 版『大正新脩大藏經』によります。', GOBUNSHO_SRC)
    for f in sorted(glob.glob(os.path.join(ROOT, 'gobunsho', '*.html'))):
        p = 'gobunsho/' + os.path.basename(f)
        page = open(f, encoding='utf-8').read()
        write(p, apply_footer(p, page, upd, gfoot), check, results)
    upd.pop('notes/negai.html', None)
    utext = json.dumps(dict(sorted(upd.items())), ensure_ascii=False, indent=2) + '\n'
    write('data/updated.json', utext, check, results)
    write('sitemap.xml', sitemap_xml(upd), check, results)
    import search_index  # 検索用の索引 data/search.json・data/search-y.json（data/ から作る）
    for name, t in search_index.build_files().items():
        write('data/' + name, t, check, results)
    kensho_data()  # 2026-12-12 校閲の索引 data/kensho_index.json（編者モードの色と /edit の進み具合）
    import kensho_index
    write('data/kensho_index.json', json.dumps({'p': _KS['idx']}, ensure_ascii=False, separators=(',', ':')) + '\n', check, results)
    import share_index  # 2026-12-11 共有の索引 data/share/<ページID>.json（functions/s・functions/og が読む）
    sfs = share_index.build_files()
    os.makedirs(os.path.join(ROOT, 'data', 'share'), exist_ok=True)
    for p, t in sfs.items():
        write(p, t, check, results)
    for fn in sorted(os.listdir(os.path.join(ROOT, 'data', 'share'))):  # 出さなくなったページの索引
        p = 'data/share/' + fn
        if p not in sfs:
            results.append((p, False))
            if not check:
                os.remove(os.path.join(ROOT, p))
    try:  # 共有の画像のフォントに字がそろっているか（fontTools がないときは見ない）
        import og_font
        for name, lack in og_font.missing():
            print('注意　共有の画像のフォントに無い字（tools/og_font.py で絞り直す）', name, lack)
    except ImportError:
        pass
    bad = [p for p, same in results if not same]
    for p, same in results:
        print(('同じ　' if same else ('違う　' if check else '更新　')) + p)
    if check and bad:
        sys.exit(1)


if __name__ == '__main__':
    main()
