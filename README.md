# 浄土真宗聖教ノート（arcnote）

浄土真宗の聖教を、原典の本文に、書き下し（和文の書は現代仮名の読みやすい形）・本文の異同・書き下しの比較・メモを重ねて読むノートです。

## ページ
- 入口：`index.html`（トップの目次。聖典全書の流れ：経典／七高僧／宗祖 親鸞聖人／本願寺の相承／蓮如上人／史料）
- 浄土三部経：`daikyo.html`（仏説無量寿経）、`kangyo.html`（仏説観無量寿経）、`amida.html`（仏説阿弥陀経）
- お経の異訳：`daiamidakyo.html`・`byodogakukyo.html`・`nyoraie.html`・`shogongyo.html`・`shosankyo.html`
- 七高僧（インド・中国）：`igyobon.html`・`joron.html`・`ronchu.html`・`sanamidabutsuge.html`・`ryakuron.html`・`anrakushu.html`・`kangyosho.html`・`hojisan.html`・`kannenbomon.html`・`ojoraisan.html`・`hanjusan.html`
- 源信和尚：往生要集 `ojoyoshu1.html`〜`ojoyoshu10.html`（大文第一〜第十）と書全体の段の一覧 `ojoyoshu.html`
- 源空聖人（法然聖人）：選択集 `senchakushu.html`、起請文・法語・問答・御消息など、和語灯録 `wagotoroku1.html`〜`wagotoroku5.html`・拾遺和語灯録 `shuiwagotoroku6.html`・`shuiwagotoroku7.html` と、それぞれの一覧 `wagotoroku.html`・`shuiwagotoroku.html`
- 宗祖が書写・依用された書、宗祖の周辺、本願寺の相承（覚如上人・存覚上人）、蓮如上人が依用された書：作品ID の名のページ（`tannisho.html` など。一覧はトップの目次）
- 帖内御文章：`gobunsho/`（八十通の一覧 `gobunsho/index.html`、一帖一ページ `gobunsho/1.html`〜`gobunsho/5.html`）
- 検索：`search.html`（索引は `data/search.json`）
- 用語集：`glossary.html`
- 凡例：`hanrei.html`（作り方と確かめた範囲。実際にやっていることだけを書き、仕組みが整った分から書き足す）
- 開発ログ：`log.html`（区切りの出来事）
- このノートについて：`about.html`（何のために・誰が作っているか。編者）
- 見つからないページ：`404.html`（Cloudflare Pages が存在しないURLに対して返す）

## データと作り方
- 正本は `data/` の JSON（一段一ファイル）。書物のページと用語集のページは、そこから `tools/build.py` で作る。HTML を直接直さない。
  - `data/<作品ID>/sutra.json`：作品ごとの情報（書名・撰者・底本・段IDの並びなど）。`kind` は、三部経は専用、本文に書き下しなどを足した作品は `full`、刊本の版面から起こした和文・漢文の作品は `wabun`。
  - `data/<作品ID>/NN.json`（巻のある作品は `jo-001.json` など、段IDから作品IDを除いたもの）：段ID（例 `amida-03`、`ronchu-jo-001`、`tannisho-05`）・底本の番地（大正蔵の巻・頁・段・行、刊本の頁・コマ）・本文・書き下し（現代仮名）・本文の異同・書き下しの比較・注・メモ・検証段階・作成記録
  - `data/gobunsho/`：帖内御文章（一通一ファイル）
  - `data/glossary.json`：用語集（語・読み・別の書き方・説明・確認の状態）
  - `data/search.json`：検索の索引（`tools/search_index.py` が作る。`build.py` だけでは作り直されない）
  - `data/updated.json`：ページごとの最終更新日
- トップの目次とパンくずは `tools/build.py` の `TOC` から作る（大項目 → 人・まとまり → 分類 → 書）。何ページかに分かれる書は `TOC` の巻もの（`('series', 書名, 添え書き, [作品ID…], slug)`）にまとめ、書全体の段の一覧のページ（`<slug>.html`）も `build.py` が作る。
- 書物のページの共通の見た目と動きは `reader.css`・`reader.js`。`build.py` が `?v=<中身のmd5の8桁>` 付きで各ページに差し込む（中身を変えるとブラウザの古いキャッシュを読まないように）。
- 共通のヘッダー・フッターも `build.py` が全ページに入れる（各ページの `<!--SITEFOOT--><!--/SITEFOOT-->`）。
- 段IDは一度公開したら変えない。
- 作り直し：`python3 tools/build.py`、続けて `python3 tools/search_index.py`。作り直した結果が今のページと同じかだけを見るときは `python3 tools/build.py --check`。

## ライセンス
CC BY-NC-SA 4.0（https://creativecommons.org/licenses/by-nc-sa/4.0/deed.ja）
三部経・お経の異訳・七高僧（インド・中国）の本文は『大正新脩大藏經』（CBETA版、CC BY-NC-SA 4.0）による。刊本の版面から起こした書の本文は、国立国会図書館デジタルコレクションで公開されている保護期間満了の刊本による（どの刊本かは各ページに記す）。書き下しの比較は、読みが分かれる箇所だけを短く引用しています。
