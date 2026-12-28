# 浄土真宗聖教ノート（arcnote）

浄土真宗の聖教を、原典の本文に、書き下し（和文の書は現代仮名）・本文の異同・書き下しの比較・メモを重ねて読むノートです。公開している場所は <https://arcnote.org/> です。

このリポジトリには、公開しているページと、そのもとになるデータ、ページを作る道具がすべて入っています。AI や検索エンジンが読むための案内は `llms.txt` にあります。

## 読むときの注意
- 書き下し・現代仮名・用語の説明と、刊本の版面から読み取った本文は、AI（Claude）を用いて作っています。多くは編者の確認が済んでおらず（題の横に「校閲中」の札）、原典との一字ずつの照合はこれからです。
- 現代語訳はありません。現代仮名は訳ではなく、読みを示すものです。
- 作り方と確かめた範囲は凡例（`hanrei.html`）に、何のために誰が作っているかは `about.html` に書いてあります。

## ページ
ページの名前は作品IDと同じです（`https://arcnote.org/<作品ID>`）。何ページかに分かれる書は、巻ごとのページ（`<作品ID>-<巻>.html`）と、書全体の一覧のページ（`<作品ID>.html`）があります。すべてのページの一覧は `sitemap.xml` にあります。

- 入口：`index.html`（トップの目次。経典／七高僧／宗祖 親鸞聖人／本願寺の相承／蓮如上人／関係典籍／諸宗の典籍）
- 経典：浄土三部経 `daikyo.html`（巻上 `daikyo-jo.html`・巻下 `daikyo-ge.html`）・`kangyo.html`・`amida.html`、お経の異訳 `daiamidakyo.html`・`byodogakukyo.html`・`nyoraie.html`・`shogongyo.html`・`shosankyo.html`
- 七高僧：`igyobon.html`・`joron.html`・`ronchu.html`・`sanamidabutsuge.html`・`ryakuron.html`・`anrakushu.html`・`kangyosho.html`・`hojisan.html`・`kannenbomon.html`・`ojoraisan.html`・`hanjusan.html`、源信和尚の往生要集 `ojoyoshu.html`（巻の本・末ごとに `ojoyoshu-jo-hon.html` など6ページ）、源空聖人（法然聖人）の選択集 `senchakushu.html`、起請文・法語・問答・御消息、和語灯録 `wagotoroku.html`（`wagotoroku-1.html`〜）・拾遺和語灯録 `shuiwagotoroku.html`
- 宗祖 親鸞聖人：顕浄土真実教行証文類 `kyogyo.html`（各巻 `kyogyo-kyo.html`・`kyogyo-gyo.html`・`kyogyo-shin1.html`・`kyogyo-shin2.html`・`kyogyo-sho.html`・`kyogyo-butsu.html`・`kyogyo-kesin1.html`・`kyogyo-kesin2.html`）と引文の一覧 `kyogyo-inmon.html`、三帖和讃 `jodowasan.html`・`kosowasan.html`・`shozomatsuwasan.html`、和文の聖教・御消息、宗祖が書写・依用された書、宗祖の周辺（`tannisho.html` など）
- 本願寺の相承：覚如上人・存覚上人の書
- 蓮如上人：帖内御文章 `gobunsho/`（八十通の一覧 `gobunsho/index.html`、一帖一ページ `gobunsho/1.html`〜`gobunsho/5.html`）、帖外御文章 `chogaigobunsho.html`、著述、聞書・言行録、蓮如上人が依用された書
- 関係典籍（2026-12-11 に「史料」から改めた）：臨終行儀の関係資料、顕浄土真実教行証文類に引かれる書（引かれている所とその前後の抜き出し）、牛盗人の関係資料
- 諸宗の典籍（2026-12-27）：浄土真宗の聖教ではない、ほかの宗派で大切にされている経と祖師方の書。いまは法華経の方便品・如来寿量品（`hokekyo`）、金剛般若波羅蜜経（`kongokyo`）、楞伽経の抜き出し（四巻本 `ryogakyo-shikan`・十巻本 `ryogakyo-jikkan`）、雑阿含経・増一阿含経・四分律の抜き出し（`zoagongyo`・`zoitsuagongyo`・`shibunritsu`）、末法灯明記（`mappotomyoki`）、摧邪輪（抜き出し）（`zaijarin`）、碧巌録（抜き出し）（`hekiganroku`）、一遍上人語録（`ippengoroku`）、正法眼蔵（抜き出し）（`shobogenzo`）、弁道話（`bendowa`）、立正安国論（`risshoankokuron`）。
- 学習ノート：`notes/`（編者個人の理解を書いた文章）
- 検索 `search.html`（索引は `data/search.json` と `data/search-y.json`）、用語集 `glossary.html`、凡例 `hanrei.html`、開発ログ `log.html`、このノートについて `about.html`、見つからないページ `404.html`

## データと作り方
- 正本は `data/` の JSON（一段一ファイル）。書物のページと用語集のページは、そこから `tools/build.py` で作ります。HTML を直接直しません。
  - `data/<作品ID>/sutra.json`：作品ごとの情報（書名・撰者・底本・段IDの並びなど）。`kind` は、三部経はなし（専用のひな形）、本文だけの書は `honbun`、本文に書き下しなどを足した書は `full`、刊本の版面から起こした書は `wabun`。
  - `data/<作品ID>/NN.json`（巻のある作品は `jo-001.json` など、段IDから作品IDを除いた名前）：段ID（例 `amida-03`、`ronchu-jo-001`、`tannisho-05`）・底本の番地（大正蔵の巻・頁・段・行、刊本の頁・コマ）・本文・書き下し（現代仮名）・本文の異同・書き下しの比較・注・メモ・検証段階・作成記録。
  - `data/kyogyo/`：顕浄土真実教行証文類（一段一ファイルと、巻の並び `kans.json`）。`data/gobunsho/`：帖内御文章（一通一ファイル）。
  - `data/glossary.json`：用語集。`data/search.json`・`data/search-y.json`：検索の索引（本文などと、書き下し）。`data/updated.json`：ページごとの最終更新日。
- 道具（`tools/`）：`build.py`（全体を作る。目次 `TOC`、共通のヘッダー・フッター、canonical、説明と共有の印、`sitemap.xml`、検索の索引も）、`wabun_page.py`（刊本から起こした書のページ）、`kyogyo_page.py`（顕浄土真実教行証文類のページ）、`vols.py`（巻ごとのページ）、`search_index.py`（検索の索引）、`kotoba_lint.py`（公開される文の言い方の点検）、`templates/`（ひな形）。
- 書物のページの共通の見た目と動きは `reader.css`・`reader.js`。`build.py` が `?v=<中身のmd5の8桁>` 付きで各ページに差し込みます。
- 段IDは一度公開したら変えません。なくなったページの住所は `_redirects` で新しいページへ移します。
- 作り直し：`python3 tools/build.py`。作り直した結果が今のページと同じかだけを見るときは `python3 tools/build.py --check`。言い方の点検は `python3 tools/kotoba_lint.py`。
- 読む人のページはすべて静的な HTML です。編者がメモや修正の指示を書くための仕組み（`edit.html`・`editor.js`・`functions/`・`lib/`）だけ、Cloudflare Pages の Functions を使います。これがなくても、ページは読めます。
- 検索エンジンと AI のための案内：`robots.txt`・`sitemap.xml`・`llms.txt`。応答の見出しは `_headers`。

## 誤りの報告
各段の「この段の誤りを報告」か、ページ下の「ご指摘・ご意見」からお知らせください。

## ライセンス
CC BY-NC-SA 4.0（<https://creativecommons.org/licenses/by-nc-sa/4.0/deed.ja>）
三部経・お経の異訳・七高僧（インド・中国）の本文と、関係典籍の抜き出し・法華経の二品・金剛般若波羅蜜経、楞伽経・雑阿含経・増一阿含経・四分律の抜き出しは『大正新脩大藏經』（CBETA版、CC BY-NC-SA 4.0）によります。刊本の版面から起こした書の本文は、国立国会図書館デジタルコレクションで公開されている保護期間満了の刊本によります（どの刊本かは各ページに記しています）。書き下しの比較は、読みが分かれる箇所だけを短く引用しています。
