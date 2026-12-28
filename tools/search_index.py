#!/usr/bin/env python3
"""検索用の索引 data/search.json と data/search-y.json を data/ の JSON から作る（build.py から呼ばれる。単独でも動く）。
search.json は段ごとに 本文(h)・メモ(m)・書き下しの比較(r) の文字列を持ち、search-y.json は書き下し(y)だけを
同じ段の順の並びで持つ（2026-12-22 本文を先に読めるように分けた）。v は二つが同じ版であることの印。ルビ《》は外す。
fold は旧字→新字の対応（検索のとき、検索語と本文の両方に当てて、字体の違いを吸収する）。"""
import hashlib, json, os, re
import sys
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import vols  # 2026-11-02 巻ごとのページ

NIHON = {'jodowasan','kosowasan','shozomatsuwasan','sangyoojomonrui-ryaku','sangyoojomonrui-ko','songoshinzomeimon','ichinentanenmoni','yuishinshomoni','mattosho','goshosokushu','godensho','shomyoden','mappotomyoki','risshoankokuron','kudensho','gaijasho','tannisho','anjinketsujosho','jimyosho','nyoninojokikigaki','jodoshinyosho','shojinhongaishu','hajakenshosho','kenmyosho','busensho','ketchisho','hoonki','hokkemondo','zonkakuhogo','jodokenmonshu','shoshingetaii','rennyowakashu','chogaigobunsho','rennyogoichidaikikigaki','kuzenkikigaki','renjunki','jitsugokyuki','jitsugoki','honganjisahonoshidai','mukashimonogatariki','eigenkikigaki','itokuki','hogouragaki','yuishinsho','goseimonogatari','jirikitarikiji','ichinentanenfunbetsuji','jodoshuryakuyomon','shogakusho','genkyuhogo','gyakushuseppo','soosanmonkishomon','ichinengichojikishomon','nenbutsugyojakunjo','nikajogimonkanpu','motsugoyuikaimon','shujisho','gangansho','saiyosho','hongansho','kyogyoshinshotaii','shussegani','ichimaikishomon','etchukomyobo','kurodashonin','shichikajo','junimondo','nenbutsuojogi','nenbutsudai','senchakushu','wagotoroku-1','wagotoroku-2','wagotoroku-3','wagotoroku-4','wagotoroku-5','shuiwagotoroku-6','shuiwagotoroku-7','nijugozanmaikisho','rinjugyogi','ichigotaiyohimitsushu'} | {'ojoyoshu-jo-hon', 'ojoyoshu-jo-matsu', 'ojoyoshu-chu-hon', 'ojoyoshu-chu-matsu', 'ojoyoshu-ge-hon', 'ojoyoshu-ge-matsu'}
ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
FOLD = "乘乗 亂乱 來来 佛仏 傳伝 內内 兩両 勸勧 參参 國国 墮堕 壽寿 學学 實実 寶宝 專専 對対 尙尚 屬属 廣広 廻回 彌弥 從従 德徳 惡悪 惱悩 應応 懷懐 擇択 據拠 攝摂 數数 斷断 氣気 沒没 淨浄 滿満 濟済 發発 盡尽 眞真 稱称 經経 緣縁 舊旧 萬万 處処 虛虚 號号 覺覚 覽覧 觀観 證証 說説 變変 豐豊 輕軽 轉転 邊辺 鄕郷 釋釈 醉酔 鎭鎮 關関 隨随 雜雑 靈霊 靜静 顏顔 顯顕 齊斉 齡齢 當当 會会 曾曽 晝昼 拜拝 樂楽 歡歓 歸帰 殘残 爐炉 燈灯 獵猟 盜盗 禮礼 聽聴 脫脱 藏蔵 勞労 卷巻 餘余 躰体 无無 讚讃 讀読 總総 體体 寳宝 舍舎 與与 爲為 將将 敎教 樣様 歲歳"
# 2026-12-23 に足した分（底本の旧字・異体字で、上になかったもの。別の字になる 疎→疏・纔→才・禦→御 などは入れない）
FOLD += (
    " 眾衆 聲声 嚴厳 莊荘 卽即 歎嘆 龍竜 俱倶 增増 禪禅 剎刹 圓円 癡痴 獨独 假仮 礙碍 燒焼 絕絶 條条 臺台 壞壊 續続 繫繋 藥薬 鐵鉄 樓楼 縱縦 辨弁 淺浅 觸触 舉挙 圍囲 雙双 隱隠 齋斎 拔抜 黑黒 橫横 權権 黃黄"
    " 莖茎 醫医 悅悦 辯弁 喻喩 值値 徧遍 歷歴 廢廃 髮髪 遥遙 焰焔 每毎 惠恵 戲戯 竝並 獸獣 寫写 豫予 譽誉 遲遅 狀状 勵励 辭辞 譯訳 囑嘱 錄録 决決 缺欠 步歩 單単 蟲虫 淚涙 兒児 淸清 曉暁 輭軟 錢銭 渴渇 圖図"
    " 旣既 麤麁 竊窃 碎砕 偷偸 畫画 收収 劍剣 叓事 僞偽 恆恒 營営 榮栄 驗験 賴頼 繩縄 挍校 祕秘 顚顛 點点 牀床 穩穏 澤沢 强強 薰薫 戶戸 繪絵 疊畳 飮飲 溪渓 峯峰 鄉郷 爭争 嶋島 驅駆 狹狭 黨党 戀恋 帶帯 帀匝"
    " 齒歯 髓髄 污汚 徑径 寢寝 聰聡 祿禄 奧奥 慙慚 搖揺 讓譲 藝芸 脣唇 縣県 彈弾 寬寛 萠萌 拂払 戰戦 價価 况況 龜亀 閱閲 賣売 溫温 擊撃 幷并 瘂唖 踐践 繼継 戾戻 默黙 腦脳 滯滞 檢検 徵徴 愼慎 衞衛 羣群 纖繊"
    " 曆暦 啟啓 娛娯 裝装 產産 濱浜 毗毘 軀躯 蠟蝋 絲糸 壯壮 吞呑 叅参 逈迥 鋪舗 貳弐 廁厠 團団 陷陥 遞逓 贊賛 瘦痩 廳庁 區区 凢凡 㝡最 鑄鋳 稻稲 禱祷 獻献 涉渉 晚晩 揭掲 剝剥 屛屏 尒爾 飜翻 罸罰 烟煙 麥麦"
    " 綠緑 濤涛 晉晋 敘叙 擔担 巖巌 嶽岳 壹壱 吳呉 勳勲 辦弁 恠怪 鹽塩 瀨瀬 榆楡 敕勅 摑掴 彥彦 嚙噛 儉倹 亙亘 拋抛 蠶蚕 蘆芦 潛潜 孃嬢 塡填 姬姫 卧臥 瀆涜 醬醤 萊莱 膽胆 搜捜 壤壌 噓嘘 剩剰 囬回 窻窓 靑青"
    " 郞郎 屢屡 燄焔 沉沈 淩凌 兔兎 霸覇 險険 繡繍 穰穣 稅税 犧犠 澀渋 櫻桜 效効 慘惨 彎弯 壘塁 卻却 冣最 頹頽 麵麺 熖焔 蟬蝉 躭耽 皷鼓 凉涼 驛駅 騷騒 螢蛍 緖緒 溼湿 樞枢 挾挟 巢巣 啞唖 隸隷 珎珍 塲場 蘂蕊"
    " 舘館 徃往 葢蓋"
)
RUBY = re.compile(r'《[^》]*》|｜')

# 結果に出てくる作品の並び（トップの収録の順）
ORDER = ['daikyo', 'kangyo', 'amida', 'gobunsho', 'kyogyo', 'jodowasan', 'kosowasan', 'shozomatsuwasan', 'igyobon', 'joron', 'ronchu', 'sanamidabutsuge', 'ryakuron', 'anrakushu',
         'kangyosho', 'hojisan', 'kannenbomon', 'ojoraisan', 'hanjusan', 'daiamidakyo', 'byodogakukyo', 'nyoraie', 'shogongyo', 'shosankyo', 'ichimaikishomon', 'etchukomyobo', 'kurodashonin', 'shichikajo', 'junimondo', 'nenbutsuojogi', 'nenbutsudai', 'senchakushu', 'wagotoroku-1', 'wagotoroku-2', 'wagotoroku-3', 'wagotoroku-4', 'wagotoroku-5', 'shuiwagotoroku-6', 'shuiwagotoroku-7', 'ojoyoshu-jo-hon', 'ojoyoshu-jo-matsu', 'ojoyoshu-chu-hon', 'ojoyoshu-chu-matsu', 'ojoyoshu-ge-hon', 'ojoyoshu-ge-matsu', 'nijugozanmaikisho', 'rinjugyogi', 'ichigotaiyohimitsushu', 'shomyoden', 'hokekyo', 'kongokyo', 'ryogakyo-shikan', 'ryogakyo-jikkan', 'zoagongyo', 'zoitsuagongyo', 'shibunritsu', 'mappotomyoki', 'zaijarin', 'hekiganroku', 'ippengoroku', 'shobogenzo', 'bendowa', 'risshoankokuron', 'zohozokyo', 'hoonjurin']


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
