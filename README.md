# 浄土真宗聖教ノート（arcnote）

浄土真宗の聖教を、流布本の本文・書き下し・本文の異同・書き下しの比較・メモを重ねて読むノートです。あわせて、編者の学習ノートを公開しています。

- 入口：`index.html`
- 浄土三部経：`daikyo.html`（仏説無量寿経）、`kangyo.html`（仏説観無量寿経）、`amida.html`（仏説阿弥陀経）
- 御文章（帖内）：`gobunsho/`
- 七高僧・お経の異訳（本文先行。浄土論は書き下し試作）：`igyobon.html`・`joron.html`・`ronchu.html`・`sanamidabutsuge.html`・`ryakuron.html`・`anrakushu.html`・`kangyosho.html`・`hojisan.html`・`kannenbomon.html`・`ojoraisan.html`・`hanjusan.html`、`daiamidakyo.html`・`byodogakukyo.html`・`nyoraie.html`・`shogongyo.html`・`shosankyo.html`
- 学習ノート：`notes/`
- 用語集：`glossary.html`
- 凡例：`hanrei.html`（作り方と確かめた範囲。実際にやっていることだけを書き、仕組みが整った分から書き足す）
- 開発ログ：`log.html`（フェーズごとの歩み）
- このノートについて：`about.html`（何のために・誰が作っているか。編者）
- 見つからないページ：`404.html`（Cloudflare Pages が存在しないURLに対して返す）

## データと作り方
- 正本は `data/` の JSON（一段一ファイル）。経のページと用語集のページは、そこから `tools/build.py` で作る。HTML を直接直さない。
  - `data/<経>/sutra.json`：経ごとの情報（経名・大正蔵番号・分の切れ目・段IDの並び）
  - `data/<経>/NN.json`（巻のある作品は `jo-001.json` など、段IDから作品IDを除いたもの）：段ID（例 `amida-03`、`ronchu-jo-001`）・大正蔵の番地・頁・本文・書き下し・本文の異同・書き下しの比較・メモ・検証段階・作成記録
  - `data/glossary.json`：用語集（語・読み・別の書き方・説明・確認の状態）
  - `data/updated.json`：ページごとの最終更新日
- 共通のフッターは `tools/build.py` が全ページに入れる（各ページの `<!--SITEFOOT--><!--/SITEFOOT-->`）。
- 段IDは一度公開したら変えない。
- 本文先行の作品（`sutra.json` の kind が `honbun`）はひな形 `tools/templates/honbun.tpl`、書き下しなどを足したもの（kind が `full`）は `full.tpl` で作る。トップの「七高僧・お経の異訳」の一覧も `build.py` が `sutra.json` から作る。
- 作り直し：`python3 tools/build.py`。作り直した結果が今のページと同じかだけを見るときは `--check`。

## ライセンス
CC BY-NC-SA 4.0（https://creativecommons.org/licenses/by-nc-sa/4.0/deed.ja）
本文は『大正新脩大藏經』（CBETA版、CC BY-NC-SA 4.0）による。書き下しの比較は、読みが分かれる箇所だけを短く引用しています。
