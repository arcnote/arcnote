# lib/og — 段ごとの共有の画像（2026-12-11）

共有の住所 `/s/<ページID>/<段の目印>?t=<選んだ語句>`（functions/s）と、共有の画像 `/og/<ページID>/<段の目印>.png`（functions/og）の部品。

- `share.js`：段の引き方（data/share/<ページID>.json）、画像に出す文の抜き出し、語句の確かめ。
- `card.js`：画像を描く（satori で SVG → resvg で PNG。1200×675。見た目は og.png に合わせる）。
- `vendor.mjs`：satori 0.12.2・yoga-wasm-web 0.3.3・@resvg/resvg-wasm 2.6.2 を esbuild で一つにまとめたもの。
- `yoga.wasm`・`resvg.wasm`：上の二つの wasm（Workers では wasm を読み込みのときに組み立てられないので、別のファイルにして import する）。
- `serif-r.otf`・`serif-b.otf`：Noto Serif CJK JP を、画像に使う字だけに絞ったもの（tools/og_font.py）。`serif-lack.txt` は元のフォントにも無い字（画像では空白になる）。

## 決まり
- 段ごとの画像を出すのは、Cloudflare Pages の変数 `OG_DYNAMIC` が `1` のときだけ。Workers の無料プランは1回の処理が 10ms までで、画像を描くと超えるため。変数が無いときは、共有の住所は段ごとの題と抜き出しを返し、画像は共通の og.png にする。
- 語句（t）は、その段の書き下しにあるときだけ画像に出す（ないときは段の頭から）。
- 描いた画像は Cloudflare に取っておく（住所の v が鍵。中身か描き方が変わると v が変わる）。描き方を変えたら share.js の `RENDER` を上げる。
- 段を足したら build（tools/build.py）が data/share を作り直し、フォントに無い字があれば知らせる。そのときは `python3 tools/og_font.py` で絞り直す。

## 部品を作り直すとき
```
npm i satori@0.12.2 yoga-wasm-web@0.3.3 @resvg/resvg-wasm
# entry.mjs:
#   export { default as satori, init as initSatoriYoga } from 'satori/wasm';
#   export { default as initYoga } from 'yoga-wasm-web';
#   export { initWasm as initResvg, Resvg } from '@resvg/resvg-wasm';
npx esbuild entry.mjs --bundle --format=esm --platform=neutral --main-fields=module,main --minify --legal-comments=eof --outfile=lib/og/vendor.mjs
cp node_modules/yoga-wasm-web/dist/yoga.wasm node_modules/@resvg/resvg-wasm/index_bg.wasm lib/og/   # index_bg.wasm は resvg.wasm に名前を替える
```
satori 0.13 以降は字の組みに harfbuzz の wasm を使い、それを読み込みのときに組み立てるので、Workers では動かない（2026-12-11 に 0.64 で確かめた）。

## ライセンス
- satori・@resvg/resvg-wasm：Mozilla Public License 2.0（vendor.mjs の末尾に各部品の告知）。
- yoga-wasm-web（Yoga）：MIT License。
- Noto Serif CJK JP：SIL Open Font License 1.1。
