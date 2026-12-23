#!/usr/bin/env python3
"""検索用の索引 data/search.json と data/search-y.json を data/ の JSON から作る（build.py から呼ばれる。単独でも動く）。
search.json は段ごとに 本文(h)・メモ(m)・書き下しの比較(r) の文字列を持ち、search-y.json は書き下し(y)だけを
同じ段の順の並びで持つ（2026-12-22 本文を先に読めるように分けた）。v は二つが同じ版であることの印。ルビ《》は外す。
fold は旧字→新字の対応（検索のとき、検索語と本文の両方に当てて、字体の違いを吸収する）。"""
import hashlib, json, os, re
import sys
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import vols  # 2026-11-02 巻ごとのページ

NIHON = {'jodowasan','kosowasan','shozomatsuwasan','sangyoojomonrui-ryaku','sangyoojomonrui-ko','songoshinzomeimon','ichinentanenmoni','yuishinshomoni','mattosho','goshosokushu','kudensho','gaijasho','tannisho','anjinketsujosho','jimyosho','nyoninojokikigaki','jodoshinyosho','shojinhongaishu','hajakenshosho','jodokenmonshu','shoshingetaii','rennyowakashu','chogaigobunsho','rennyogoichidaikikigaki','kuzenkikigaki','renjunki','jitsugokyuki','jitsugoki','honganjisahonoshidai','mukashimonogatariki','eigenkikigaki','yuishinsho','goseimonogatari','jirikitarikiji','ichinentanenfunbetsuji','jodoshuryakuyomon','shogakusho','genkyuhogo','gyakushuseppo','soosanmonkishomon','ichinengichojikishomon','nenbutsugyojakunjo','nikajogimonkanpu','motsugoyuikaimon','shujisho','gangansho','saiyosho','hongansho','kyogyoshinshotaii','shussegani','ichimaikishomon','etchukomyobo','kurodashonin','shichikajo','junimondo','nenbutsuojogi','nenbutsudai','senchakushu','wagotoroku-1','wagotoroku-2','wagotoroku-3','wagotoroku-4','wagotoroku-5','shuiwagotoroku-6','shuiwagotoroku-7','nijugozanmaikisho','rinjugyogi','ichigotaiyohimitsushu'} | {'ojoyoshu-jo-hon', 'ojoyoshu-jo-matsu', 'ojoyoshu-chu-hon', 'ojoyoshu-chu-matsu', 'ojoyoshu-ge-hon', 'ojoyoshu-ge-matsu'}
ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
FOLD = "乘乗 亂乱 來来 佛仏 傳伝 內内 兩両 勸勧 參参 國国 墮堕 壽寿 學学 實実 寶宝 專専 對対 尙尚 屬属 廣広 廻回 彌弥 從従 德徳 惡悪 惱悩 應応 懷懐 擇択 據拠 攝摂 數数 斷断 氣気 沒没 淨浄 滿満 濟済 發発 盡尽 眞真 稱称 經経 緣縁 舊旧 萬万 處処 虛虚 號号 覺覚 覽覧 觀観 證証 說説 變変 豐豊 輕軽 轉転 邊辺 鄕郷 釋釈 醉酔 鎭鎮 關関 隨随 雜雑 靈霊 靜静 顏顔 顯顕 齊斉 齡齢 當当 會会 曾曽 晝昼 拜拝 樂楽 歡歓 歸帰 殘残 爐炉 燈灯 獵猟 盜盗 禮礼 聽聴 脫脱 藏蔵 勞労 卷巻 餘余 躰体 无無 讚讃 讀読 總総 體体 寳宝 舍舎 與与 爲為 將将 敎教 樣様 歲歳"
RUBY = re.compile(r'《[^》]*》|｜')

# 結果に出てくる作品の並び（トップの収録の順）
ORDER = ['daikyo', 'kangyo', 'amida', 'gobunsho', 'kyogyo', 'jodowasan', 'kosowasan', 'shozomatsuwasan', 'igyobon', 'joron', 'ronchu', 'sanamidabutsuge', 'ryakuron', 'anrakushu',
         'kangyosho', 'hojisan', 'kannenbomon', 'ojoraisan', 'hanjusan', 'daiamidakyo', 'byodogakukyo', 'nyoraie', 'shogongyo', 'shosankyo', 'ichimaikishomon', 'etchukomyobo', 'kurodashonin', 'shichikajo', 'junimondo', 'nenbutsuojogi', 'nenbutsudai', 'senchakushu', 'wagotoroku-1', 'wagotoroku-2', 'wagotoroku-3', 'wagotoroku-4', 'wagotoroku-5', 'shuiwagotoroku-6', 'shuiwagotoroku-7', 'ojoyoshu-jo-hon', 'ojoyoshu-jo-matsu', 'ojoyoshu-chu-hon', 'ojoyoshu-chu-matsu', 'ojoyoshu-ge-hon', 'ojoyoshu-ge-matsu', 'nijugozanmaikisho', 'rinjugyogi', 'ichigotaiyohimitsushu', 'zohozokyo', 'hoonjurin']


def clean(s):
    return RUBY.sub('', s or '').strip()


def load(p):
    with open(os.path.join(ROOT, p), encoding='utf-8') as f:
        return json.load(f)


def readings_text(rs):
    out = []
    for r in rs or []:
        for k in ('phrase', 'this'):
            if r.get(k): out.append(r[k])
        for side in ('hongwanji', 'otani'):
            t = (r.get(side) or {}).get('text')
            if t: out.append(t)
        if r.get('note'): out.append(r['note'])
    return '\n'.join(out)


def build():
    works, recs = [], []
    for w in sorted(os.listdir(os.path.join(ROOT, 'data')), key=lambda w: (ORDER.index(w) if w in ORDER else 99, w)):
        _ps = os.environ.get('ARC_PUBLISH')  # 段階公開：日本の祖師方の作品は指定した分だけ索引に入れる
        if _ps and w in NIHON and w not in _ps.split(','):
            continue
        d = os.path.join(ROOT, 'data', w)
        if not os.path.isdir(d) or w == 'share':  # share は共有の索引（2026-12-11。作品ではない）
            continue
        if w == 'kyogyo':  # 2026-12-05 教行信証（data/kyogyo は巻の並び kans.json と一段一ファイル）
            import kyogyo_page
            wi = len(works); works.append('顕浄土真実教行証文類')
            recs += kyogyo_page.search_recs(ROOT, wi, load, clean)
            continue
        if w == 'gobunsho':
            wi = len(works); works.append('御文章')
            for fn in sorted(f for f in os.listdir(d) if f.endswith('.json')):
                x = load('data/gobunsho/' + fn)
                rec = {'w': wi, 'u': '/gobunsho/' + str(x['jo']) + '#gobunsho-' + fn[:-5], 'l': x['label'] + ' ' + (x.get('tsusho') or '')}
                for k, v in (('h', clean(x.get('text'))), ('y', clean(x.get('yomi'))), ('m', clean(x.get('memo')))):
                    if v: rec[k] = v
                recs.append(rec)
            continue
        s = load('data/%s/sutra.json' % w)
        wi = len(works); works.append(s.get('short') or s.get('title') or w)
        page = '/' + s['page'].replace('.html', '')
        byid = {}
        for fn in os.listdir(d):
            if fn != 'sutra.json' and fn.endswith('.json'):
                y = load('data/%s/%s' % (w, fn)); byid[y['id']] = y
        for did in s['dan_ids']:
            x = byid[did]
            # 大経・観経・小経のページの段の ID は dan01 形式（ほかの作品は段ID そのまま）
            anchor = ('dan%02d' % int(x['n'])) if w in ('daikyo', 'kangyo', 'amida') else x['id']
            if w in vols.SPLIT:  # 2026-11-02 巻ごとのページ
                page = '/' + w + '-' + vols.vol_slug(w, x['id'])
            rec = {'w': wi, 'u': page + '#' + anchor, 'l': '段' + str(x.get('no') or x.get('n') or '') + ' ' + (x.get('title') or '')}
            for k, v in (('h', clean(x.get('text'))), ('y', clean(x.get('yomi'))), ('m', clean(x.get('memo'))), ('r', readings_text(x.get('readings')))):
                if v: rec[k] = v
            recs.append(rec)
    return json.dumps({'fold': FOLD, 'works': works, 'recs': recs}, ensure_ascii=False, separators=(',', ':')) + '\n'


def build_files():
    """公開する二つのファイル。build() は分ける前の形のまま（kensho_index・share_index・akaok_apply が使う）"""
    t = build()
    d = json.loads(t)
    dump = lambda o: json.dumps(o, ensure_ascii=False, separators=(',', ':')) + '\n'
    v = hashlib.md5(t.encode('utf-8')).hexdigest()[:12]
    ys = [r.pop('y', '') for r in d['recs']]
    return {'search.json': dump({'v': v, **d}), 'search-y.json': dump({'v': v, 'y': ys})}


if __name__ == '__main__':
    for name, t in build_files().items():
        with open(os.path.join(ROOT, 'data', name), 'w', encoding='utf-8', newline='\n') as f:
            f.write(t)
        print(name, len(t.encode('utf-8')), 'bytes')
