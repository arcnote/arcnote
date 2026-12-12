/* 編者モード（2026-11-02。確認モード〈review.js〉の後継。置き換え指示とメモを一つにした）
   reader.js が、このブラウザに編者の印（localStorage の arcEditor）があるときだけ読み込む。ふつうの読者には読み込まれない。
   印は arcnote.org/edit（Google ログインの関所の内側）を開くと付く。印は秘密ではない。書き込めるかどうかは、
   受け口（functions/api/edit/*）がログインの印を確かめて決める。

   使い方：
   - 語句を選ぶ → 下に「✎ 直す」「＋ メモ」→
       直す：直した後の文字を打って「送る」→ 確認表の「置き換え指示」タブへ（受け口が Apps Script へ取り次ぐ）
       メモ：その段のメモを書く（選んだ語句を「」で頭に入れておく）
   - 段のメモ欄：「＋ メモを書く」、各メモの「直す」「消す」「公開する／下書きに戻す」
   - メモは、はじめは下書き（自分にだけ見える）。「公開する」を押すと読む人にも出る。
   - 置き換え指示は、送れなかったらこのブラウザに残し、あとで送り直す（左下の札に「送信待ち n」）。
   - マーカー（2026-12-10）：語句を選ぶ →「🖍 引く」で線を引く。引いた所を押すと、色を変える・消す。
     印は受け口（/api/edit/mark）に置くので、同じログインの PC でもスマホでも見える。読む人には出ない。
     印は段・層・引いた文字・前後の文字で持ち、本文が直っても引いた文字を探し直して付け直す。見つからない印は左下の札に出す。
     一覧は /edit（左下の札を押す）。一覧から開くと、その印の所へ移る（?hl=<印の id>）。
   - マーカーとメモ（2026-12-10）：語句を選んで「＋ メモ」で書くと、その所に線も引かれ、メモと結びつく。
     線を押すと「メモを書く」（結びついたメモがあれば「メモを見る」）。メモの側には「本文の所へ」。
     結びつきはメモの mark 欄にだけ持つ。読む人に出す公開のメモには出ない（線も読む人には出ない）。
   - しおり（2026-12-10）：段の見出しの右の「🔖」で挟む・外す。/api/edit/shiori に置く。一覧は /edit。
   - 校閲の色（2026-12-12）：段の見出しの ●（赤・黄・緑・青✓）を押して「通読した」「校閲済みにする」。題の下に「校閲の進み」の表。
     記録は /api/edit/kensho（KV の v:<ページID>）。指紋が変わった段は最初から。決まりは claude/検証段階.md。
   - 赤字の「このままでOK」（2026-12-12）：赤字を押すと下に帯。OK は /api/edit/akaok（KV の a:<ページID>）、公開のとき林が data に当てる。

   - 「本文のみ」の引かれる書（2026-12-13）：本文が段の直下の p.kan にあるページも、本文の層として線・直す・メモが使える。

   reader.js の教訓どおり、スクロール・リサイズの見張りは置かない（selectionchange だけ。配置は読まない）。 */
(function(){
  'use strict';
  if (window.__arcEditor) return;
  window.__arcEditor = 1;
  var M = window.arcMemo;                     /* reader.js のメモ欄の描き方 */
  if (!M) return;

  var QK = 'arcEditQ';
  var SKIP = '.lab,rt,rp,a.nref,a.back,a.ban,button,.cpy,script,style,.rv-ui,.mz-tools';
  var LAYER = {Lk: '本文', Ly: '書き下し', Ln: '注', Lc: 'メモ', Lv: '本文の異同', Lw: '書き下しの比較'};
  var PAGE = M.page;
  /* 本文の層。「本文のみ」の引かれる書（honbun.tpl）は、本文が層に包まれず段の直下の p.kan にある。それも本文（Lk）として扱う（2026-12-13） */
  var LSEL = '.layer, section.dan > .kan, section.tsu > .kan';
  function lcls(el){ return el.classList.contains('layer') ? ((el.className.match(/\bL[a-z]\b/) || [])[0] || '') : 'Lk'; }
  var state = 'checking';                     /* checking / ok / login */

  /* ---------- 見た目 ---------- */
  var css = document.createElement('style');
  css.textContent =
    '.rv-ui{font-family:system-ui,-apple-system,"Hiragino Sans","Yu Gothic UI",sans-serif;font-size:15px;line-height:1.5;color:#222}' +
    '.rv-gos{position:fixed;left:50%;bottom:16px;transform:translateX(-50%);z-index:9998;display:none;gap:8px}' +
    '.rv-gos.on{display:flex}' +
    '@media (max-width:600px){.rv-gos{bottom:120px}}' +   /* スマホは本文3行分ほど上に（2026-11-03 編者） */
    '.rv-gos button{border:0;border-radius:999px;padding:12px 20px;background:#b45309;color:#fff;font-size:16px;font-weight:600;box-shadow:0 4px 14px rgba(0,0,0,.25);cursor:pointer;white-space:nowrap}' +
    '.rv-gos button.m{background:#2f5d50}' +
    '.rv-badge{position:fixed;left:8px;bottom:8px;z-index:9997;background:#b45309;color:#fff;border-radius:6px;padding:2px 8px;font-size:12px;opacity:.85;text-decoration:none}' +
    '.rv-badge.login{background:#9f1239;opacity:1;font-size:13px;padding:5px 10px}' +
    '.rv-sheet{position:fixed;left:0;right:0;bottom:0;z-index:9999;background:#fffdf7;border-top:2px solid #b45309;box-shadow:0 -6px 20px rgba(0,0,0,.18);padding:14px 16px 18px;max-height:85vh;overflow:auto;display:none}' +
    '.rv-sheet.memo{border-top-color:#2f5d50}' +
    '.rv-sheet.on{display:block}' +
    '.rv-sheet .in{max-width:640px;margin:0 auto}' +
    '.rv-sheet .meta{font-size:12px;color:#666;margin-bottom:6px;word-break:break-all}' +
    '.rv-sheet .ctx{background:#f3efe4;border-radius:6px;padding:8px 10px;margin-bottom:10px;word-break:break-all}' +
    '.rv-sheet .ctx b{background:#fde68a;color:#7c2d12;font-weight:600;padding:0 2px}' +
    '.rv-sheet label{display:block;font-size:13px;color:#555;margin:8px 0 3px}' +
    '.rv-sheet input[type=text],.rv-sheet textarea{width:100%;box-sizing:border-box;font-size:16px;padding:8px 10px;border:1px solid #c9bfa8;border-radius:6px;background:#fff;color:#222;font-family:inherit}' +
    '.rv-sheet textarea{min-height:3em;resize:vertical}' +
    '.rv-sheet textarea.big{min-height:9em}' +
    '.rv-sheet .hint{font-size:12px;color:#888;margin-top:3px}' +
    '.rv-sheet .q{display:flex;align-items:center;gap:6px;margin-top:10px;font-size:14px;color:#444}' +
    '.rv-sheet .q input{width:18px;height:18px}' +
    '.rv-sheet .btns{display:flex;gap:10px;justify-content:flex-end;margin-top:14px}' +
    '.rv-sheet .btns button{font-size:16px;padding:9px 20px;border-radius:8px;border:1px solid #b45309;background:#fff;color:#b45309;cursor:pointer}' +
    '.rv-sheet .btns button.send{background:#b45309;color:#fff}' +
    '.rv-sheet.memo .btns button{border-color:#2f5d50;color:#2f5d50}' +
    '.rv-sheet.memo .btns button.send{background:#2f5d50;color:#fff}' +
    '.rv-sheet .btns button:disabled{opacity:.5}' +
    '.rv-toast{position:fixed;left:50%;top:14px;transform:translateX(-50%);z-index:10000;background:#333;color:#fff;border-radius:8px;padding:9px 16px;font-size:14px;display:none;max-width:90vw}' +
    '.rv-toast.on{display:block}' +
    '.mz-tools{display:flex;flex-wrap:wrap;gap:6px;margin-top:6px;font-family:system-ui,-apple-system,"Hiragino Sans","Yu Gothic UI",sans-serif}' +
    '.mz-tools button{font-size:13px;padding:3px 12px;border-radius:999px;border:1px solid #2f5d50;background:transparent;color:#2f5d50;cursor:pointer}' +
    '.mz-tools button.warn{border-color:#9f1239;color:#9f1239}' +
    '.mz-tools button.warn.armed{background:#9f1239;color:#fff}' +
    '.mz-add{margin-top:8px}' +
    '.rv-gos{left:0;right:0;margin:0 auto;transform:none;width:max-content;max-width:96vw;flex-wrap:wrap;justify-content:center}' +
    '@media (max-width:600px){.rv-gos button{padding:10px 14px;font-size:15px}}' +
    '.rv-gos button.h{background:#a16207}' +
    '.rv-bm{font-size:13px;line-height:1.4;padding:1px 8px;border-radius:999px;border:1px solid #c9bfa8;background:transparent;color:#8a7f69;cursor:pointer;white-space:nowrap;opacity:.7}' +
    '.rv-bm.on{border-color:#b45309;background:#b45309;color:#fff;opacity:1}' +
    '@media (prefers-color-scheme:dark){.rv-bm{border-color:#555;color:#aaa}.rv-bm.on{border-color:#d97706;background:#d97706;color:#111}}' +
    'mark.arc-hl{color:inherit;padding:0;border-radius:2px;cursor:pointer;-webkit-box-decoration-break:clone;box-decoration-break:clone}' +
    'mark.arc-hl.c-y{background:#fde68a}mark.arc-hl.c-g{background:#bbf7d0}mark.arc-hl.c-b{background:#bfdbfe}mark.arc-hl.c-p{background:#fbcfe8}' +
    'mark.arc-hl.flash{outline:2px solid #b45309;outline-offset:2px}' +
    'mark.arc-hl.has-memo{box-shadow:inset 0 -2px 0 #2f5d50}' +
    '.memo.flash{outline:2px solid #2f5d50;outline-offset:4px;border-radius:4px}' +
    '.rv-hlbar .tx.m{border-color:#2f5d50;color:#2f5d50}' +
    '.rv-hlbar{position:fixed;left:0;right:0;margin:0 auto;width:max-content;max-width:94vw;box-sizing:border-box;bottom:16px;z-index:9998;display:none;flex-wrap:wrap;justify-content:center;align-items:center;gap:10px;background:#fffdf7;border:1px solid #c9bfa8;border-radius:18px;padding:8px 14px;box-shadow:0 4px 14px rgba(0,0,0,.2)}' +
    '.rv-hlbar.on{display:flex}' +
    '@media (max-width:600px){.rv-hlbar{bottom:120px}}' +
    '.rv-hlbar .dot{width:30px;height:30px;border-radius:50%;border:2px solid transparent;cursor:pointer;padding:0}' +
    '.rv-hlbar .dot.now{border-color:#7c2d12}' +
    '.rv-hlbar .dot.c-y{background:#fde68a}.rv-hlbar .dot.c-g{background:#bbf7d0}.rv-hlbar .dot.c-b{background:#bfdbfe}.rv-hlbar .dot.c-p{background:#fbcfe8}' +
    '.rv-hlbar .tx{font-size:14px;padding:5px 12px;border-radius:999px;border:1px solid #9f1239;background:transparent;color:#9f1239;cursor:pointer;white-space:nowrap}' +
    '.rv-hlbar .tx.armed{background:#9f1239;color:#fff}' +
    '.rv-hlbar .tx.x{border-color:#888;color:#555}' +
    '@media (prefers-color-scheme:dark){mark.arc-hl.c-y{background:rgba(250,204,21,.38)}mark.arc-hl.c-g{background:rgba(74,222,128,.32)}mark.arc-hl.c-b{background:rgba(96,165,250,.36)}mark.arc-hl.c-p{background:rgba(244,114,182,.34)}.rv-hlbar{background:#1f1d1a;border-color:#555}.rv-hlbar .tx{color:#fda4af;border-color:#fda4af}.rv-hlbar .tx.x{color:#ccc;border-color:#777}.rv-hlbar .tx.m{color:#8fc7b4;border-color:#8fc7b4}mark.arc-hl.has-memo{box-shadow:inset 0 -2px 0 #8fc7b4}.rv-hlbar .dot.now{border-color:#fff}}' +
    '@media (prefers-color-scheme:dark){.rv-sheet{background:#1f1d1a;color:#eee}.rv-sheet .ctx{background:#2d2a24}.rv-sheet .meta,.rv-sheet label{color:#aaa}.rv-sheet input[type=text],.rv-sheet textarea{background:#111;color:#eee;border-color:#555}.rv-sheet .btns button{background:#1f1d1a}.rv-sheet .q{color:#ccc}.mz-tools button{color:#8fc7b4;border-color:#8fc7b4}.mz-tools button.warn{color:#fda4af;border-color:#fda4af}}';
  document.head.appendChild(css);

  function el(tag, cls, html){ var e = document.createElement(tag); e.className = 'rv-ui ' + (cls || ''); if (html != null) e.innerHTML = html; return e; }
  function esc(s){ return String(s).replace(/[&<>"]/g, function(c){ return {'&':'&amp;','<':'&lt;','>':'&gt;','"':'&quot;'}[c]; }); }

  var gos = el('div', 'rv-gos', '<button type="button" class="h">🖍 引く</button><button type="button" class="k">✎ 直す</button><button type="button" class="m">＋ メモ</button>');
  var badge = el('a', 'rv-badge', '編者モード');
  var toast = el('div', 'rv-toast');
  var sheet = el('div', 'rv-sheet',
    '<div class="in"><div class="meta"></div><div class="ctx"></div>' +
    '<div class="f-k"><label for="rv-after">直した後</label><input type="text" id="rv-after" autocomplete="off" autocapitalize="off" spellcheck="false">' +
    '<div class="hint">空にして送ると「削除」。文字を足すときは、隣の字ごと選んで打ち直す。</div>' +
    '<label for="rv-note">林へのメモ（なくてもよい）</label><textarea id="rv-note" rows="2"></textarea>' +
    '<label class="q"><input type="checkbox" id="rv-q">？ 確かめてから（調べてから直す）</label></div>' +
    '<div class="f-m"><label for="rv-memo">メモ（編者個人の理解）</label><textarea id="rv-memo" class="big"></textarea>' +
    '<label class="q pubq"><input type="checkbox" id="rv-pub">すぐ公開する（外すと下書き。自分にだけ見える）</label></div>' +
    '<div class="btns"><button type="button" class="cancel">やめる</button><button type="button" class="send">送る</button></div></div>');
  document.body.appendChild(gos); document.body.appendChild(badge); document.body.appendChild(toast); document.body.appendChild(sheet);
  var fAfter = sheet.querySelector('#rv-after'), fNote = sheet.querySelector('#rv-note'), fQ = sheet.querySelector('#rv-q');
  var fMemo = sheet.querySelector('#rv-memo'), fPub = sheet.querySelector('#rv-pub'), bSend = sheet.querySelector('.send');
  var bK = gos.querySelector('.k'), bM = gos.querySelector('.m'), bH = gos.querySelector('.h');

  var tt;
  function say(msg, ms){ toast.textContent = msg; toast.classList.add('on'); clearTimeout(tt); tt = setTimeout(function(){ toast.classList.remove('on'); }, ms || 3500); }
  var loginUrl = '/edit?back=' + encodeURIComponent(location.pathname + location.hash);
  function setBadge(){
    var n = loadQ().length;
    if (state === 'login') {
      badge.className = 'rv-ui rv-badge login'; badge.href = loginUrl;
      badge.textContent = 'ログインが切れています（押して入り直す）' + (n ? '・送信待ち ' + n : '');
    } else {
      badge.className = 'rv-ui rv-badge'; badge.href = '/edit#shiori';
      var lost = hlLost || 0;
      badge.textContent = '編者モード' + (state === 'checking' ? '…' : '') + (n ? '・送信待ち ' + n : '') + (lost ? '・見つからない印 ' + lost : '');
    }
  }

  /* ---------- 受け口とのやりとり ---------- */
  /* ログインが切れていると、関所がログイン画面へ回そうとする（redirect）。manual にして、それを「切れた」と読む */
  function api(path, body){
    var o = {method: body ? 'POST' : 'GET', credentials: 'same-origin', redirect: 'manual', cache: 'no-store', headers: {}};
    if (body) { o.headers['content-type'] = 'application/json'; o.headers['x-arc'] = '1'; o.body = JSON.stringify(body); }
    return fetch(path, o).then(function(r){
      if (r.type === 'opaqueredirect' || r.status === 401 || r.status === 403 && !body) { state = 'login'; setBadge(); return {ok: false, err: 'login'}; }
      return r.json().then(function(j){ if (state !== 'ok') { state = 'ok'; setBadge(); } return j; }, function(){ return {ok: false, err: '返事が変です'}; });
    });
  }
  /* 受け口の中で失敗したとき（err:'server'）は、理由（msg）も出す（2026-11-03。入力規則で止まったのに「server」としか出なかったため） */
  function errMsg(j){
    if ((j && j.err) === 'login') return 'ログインが切れています。左下の札から入り直してください';
    var m = (j && j.err) || '送れませんでした';
    if (j && j.msg) m += '（' + String(j.msg).replace(/^Exception:\s*/, '').slice(0, 160) + '）';
    return m;
  }

  /* ---------- メモ欄（下書きを含めて描き、道具を付ける） ---------- */
  var memos = [];
  function refresh(){
    return api('/api/edit/memo?page=' + encodeURIComponent(PAGE)).then(function(j){
      if (j.ok) { memos = j.memos || []; drawMemos(); }
      else if (j.err === 'login') { M.loadPublic(); }      /* 入れないあいだは読む人と同じ見え方 */
      return j;
    }).catch(function(){ M.loadPublic(); });
  }
  function apply(j, okMsg){
    if (j && j.ok) { memos = j.memos || []; drawMemos(); if (okMsg) say(okMsg); return true; }
    say(errMsg(j), 6000); return false;
  }
  function memoOp(body, okMsg){
    body.page = PAGE;
    body.title = document.title.replace(/｜.*$/, '');
    body.path = location.pathname;
    return api('/api/edit/memo', body).then(function(j){ return apply(j, okMsg); }, function(){ say('つながりません。少しして、もう一度', 6000); return false; });
  }

  /* メモ欄のボタン（reader.js が data-mz に操作の名、data-id にメモの id を付けて描く） */
  document.addEventListener('click', function(e){
    var b = e.target.closest && e.target.closest('button[data-mz]');
    if (!b) return;
    var op = b.getAttribute('data-mz'), id = b.getAttribute('data-id'), sec = b.closest('section[id]');
    var m = memos.filter(function(x){ return x.id === id; })[0];
    if (op === 'jump' && m) { hlGo(m.mark); return; }
    if (op === 'add') openMemo({dan: sec && sec.id, text: ''});
    else if (op === 'edit' && m) openMemo({dan: m.dan, id: m.id, text: m.text, pub: m.pub});
    else if (op === 'pub' && m) { b.disabled = true; memoOp({op: 'pub', id: id, pub: true}, '公開しました'); }
    else if (op === 'unpub' && m) { b.disabled = true; memoOp({op: 'pub', id: id, pub: false}, '下書きに戻しました（読む人には見えません）'); }
    else if (op === 'del' && m) {
      /* 二度押しで消す（確かめの窓は出さない） */
      if (!b.classList.contains('armed')) { b.classList.add('armed'); b.textContent = 'もう一度押すと消す'; setTimeout(function(){ b.classList.remove('armed'); b.textContent = '消す'; }, 3000); return; }
      b.disabled = true; memoOp({op: 'del', id: id}, '消しました');
    }
  });

  /* ---------- 選んだ所を読み取る ---------- */
  function clean(s){ return s.replace(/[\r\n\t]+/g, '').replace(/ {2,}/g, ' '); }
  function strip(frag){ frag.querySelectorAll(SKIP).forEach(function(x){ x.remove(); }); return frag; }
  function textUpTo(layer, node, off){
    var r = document.createRange(); r.setStart(layer, 0); r.setEnd(node, off);
    return strip(r.cloneContents()).textContent;
  }
  function closest(n, sel){ while (n && n.nodeType !== 1) n = n.parentNode; return n && n.closest ? n.closest(sel) : null; }

  /* 確認表の作品タブの D 列（段ID）に当たる形。三部経は section の id が dan01 なので、書の ID をつける */
  function sheetDan(work, id){
    var m = /^dan(\d+)$/.exec(id);
    if (!m) return id;
    return work.replace(/-(jo|ge)$/, '') + '-' + m[1];
  }
  function layerName(layer){
    var cls = lcls(layer);
    var lab = layer.querySelector('.lab'), t = lab ? (lab.firstChild && lab.firstChild.nodeType === 3 ? lab.firstChild.nodeValue : lab.textContent) : '';
    t = (t || '').trim();
    if (cls === 'Ly') return /^書き下し/.test(t) ? '書き下し' : '現代仮名';
    if (cls === 'Ln' && /異同/.test(t)) return '注';
    return LAYER[cls] || t.replace(/（.*$/, '') || 'その他';
  }

  function capture(){
    var sel = getSelection();
    if (!sel || sel.rangeCount === 0 || sel.isCollapsed) return null;
    var r = sel.getRangeAt(0);
    var layer = closest(r.startContainer, LSEL), sec = closest(r.startContainer, 'section[id]');
    if (!layer || !sec || closest(r.endContainer, LSEL) !== layer) return null;
    if (closest(r.startContainer, '.lab') || closest(r.startContainer, '.mz-tools')) return null;
    var work = PAGE, id = sec.id;
    var o = {work: work, dan: id, sheetDan: sheetDan(work, id), layer: layerName(layer),
             url: location.origin + location.pathname + '#' + id};

    var rtS = closest(r.startContainer, 'rt'), rtE = closest(r.endContainer, 'rt');
    if (rtS && rtS === rtE) {
      /* ルビの中だけを選んだとき：ルビを直す指示。前後は「親字《ルビ》」の形で */
      var rb = rtS.closest('ruby'), whole = rtS.textContent;
      var a = document.createRange(); a.setStart(rtS, 0); a.setEnd(r.startContainer, r.startOffset);
      var s = a.toString().length, txt = r.toString();
      var base = rb ? strip(rb.cloneNode(true)).textContent : '';
      o.orig = txt; o.ruby = 1;
      o.ctx = clean(base) + '《' + whole.slice(0, s) + '【' + txt + '】' + whole.slice(s + txt.length) + '》';
      o.layer += '（ルビ）';
    } else {
      var full = strip(layer.cloneNode(true)).textContent;
      var s0 = textUpTo(layer, r.startContainer, r.startOffset).length;
      var e0 = textUpTo(layer, r.endContainer, r.endOffset).length;
      var orig = full.slice(s0, e0);
      if (!clean(orig).trim()) return null;
      var before = clean(full.slice(0, s0)), after = clean(full.slice(e0));
      o.orig = clean(orig);
      o.ctx = before.slice(-10) + '【' + o.orig + '】' + after.slice(0, 10);
    }
    if (o.orig.length > 400) return null;
    return o;
  }

  /* ---------- 「✎ 直す」「＋ メモ」の出し入れ ---------- */
  var cur = null, curH = null, hideT;
  document.addEventListener('selectionchange', function(){
    if (sheet.classList.contains('on')) return;
    var c = capture(), h = hlCapture();
    if (c || h) {
      cur = c; curH = h; clearTimeout(hideT);
      hlBarOff();
      bK.style.display = c ? '' : 'none';
      if (c) bK.textContent = '✎ 直す（' + (c.orig.length > 6 ? c.orig.slice(0, 6) + '…' : c.orig) + '）';
      bM.style.display = c && c.layer !== 'メモ' ? '' : 'none';
      bH.style.display = h ? '' : 'none';
      gos.classList.add('on');
    }
    else { clearTimeout(hideT); hideT = setTimeout(function(){ gos.classList.remove('on'); }, 600); }   /* スマホでボタンを押す間に選択が消えても間に合うように */
  });
  [bK, bM, bH].forEach(function(b){ b.addEventListener('pointerdown', function(e){ e.preventDefault(); }); });   /* 押したときに選択を消さない */
  bK.addEventListener('click', function(){ if (cur) openFix(cur); });
  bM.addEventListener('click', function(){ if (cur) openMemo({dan: cur.dan, text: '「' + cur.orig + '」\n', sel: curH}); });
  bH.addEventListener('click', function(){ if (curH) { hlAdd(curH); gos.classList.remove('on'); } });

  var editing = null;
  function show(kind){
    sheet.classList.toggle('memo', kind === 'memo');
    sheet.querySelector('.f-k').style.display = kind === 'fix' ? '' : 'none';
    sheet.querySelector('.f-m').style.display = kind === 'memo' ? '' : 'none';
    gos.classList.remove('on'); sheet.classList.add('on'); bSend.disabled = false;
  }
  function openFix(o){
    editing = {kind: 'fix', o: o};
    sheet.querySelector('.meta').textContent = '置き換え指示　' + o.work + '　' + o.dan + '　' + o.layer;
    var cx = sheet.querySelector('.ctx'); cx.style.display = ''; cx.innerHTML = esc(o.ctx).replace('【', '<b>').replace('】', '</b>');
    fAfter.value = o.orig; fNote.value = ''; fQ.checked = false; bSend.textContent = '送る';
    show('fix');
    setTimeout(function(){ fAfter.focus(); try { fAfter.setSelectionRange(0, fAfter.value.length); } catch (e) {} }, 30);
  }
  function danTitle(id){
    var sec = document.getElementById(id), h = sec && sec.querySelector('h2, h3');
    return h ? h.textContent.trim().slice(0, 30) : '';
  }
  function openMemo(o){
    if (!o.dan) return;
    editing = {kind: 'memo', o: o};
    sheet.querySelector('.meta').textContent = (o.id ? 'メモを直す　' : 'メモを書く　') + PAGE + '　' + o.dan + '　' + danTitle(o.dan);
    sheet.querySelector('.ctx').style.display = 'none';
    fMemo.value = o.text || '';
    sheet.querySelector('.pubq').style.display = o.id ? 'none' : '';
    fPub.checked = false;
    bSend.textContent = o.id ? '保存' : (state === 'login' ? '保存（ログインが要ります）' : '保存');
    show('memo');
    setTimeout(function(){ fMemo.focus(); try { var n = fMemo.value.length; fMemo.setSelectionRange(n, n); } catch (e) {} }, 30);
  }
  function close(){ sheet.classList.remove('on'); editing = null; }
  sheet.querySelector('.cancel').addEventListener('click', close);
  bSend.addEventListener('click', function(){
    if (!editing) return;
    if (editing.kind === 'fix') {
      var o = editing.o, after = fAfter.value;
      if (after === o.orig && !fNote.value.trim()) { say('直した後が元と同じです（林へのメモがあれば送れます）'); return; }
      var item = {};
      for (var k in o) item[k] = o[k];
      item.after = after; item.memo = fNote.value.trim(); item.q = fQ.checked;
      item.uid = Date.now().toString(36) + Math.random().toString(36).slice(2, 7);
      item.at = new Date().toISOString();
      var q = loadQ(); q.push(item); saveQ(q);
      close(); try { getSelection().removeAllRanges(); } catch (e) {}
      flush(true);
    } else {
      var m = editing.o, text = fMemo.value.replace(/\s+$/, '');
      if (!text.trim()) { say(m.id ? '空にはできません（消すときはメモ欄の「消す」で）' : 'メモが空です'); return; }
      if (state === 'login') { location.href = loginUrl; return; }
      bSend.disabled = true;
      var body = m.id ? {op: 'edit', id: m.id, text: text} : {op: 'add', dan: m.dan, text: text, pub: fPub.checked};
      var okMsg = m.id ? '保存しました' : (fPub.checked ? '公開しました' : '下書きに保存しました（自分にだけ見えます）');
      /* 選んで書いたメモは、先にその所に線を引き、その線とメモを結ぶ（線を引けなくてもメモは保存する） */
      var pre = !m.id && !m.mark && m.sel ? hlAdd(m.sel, true) : Promise.resolve(m.mark || null);
      pre.then(function(markId){
        if (!m.id && markId) body.mark = markId;
        if (body.mark) okMsg = (fPub.checked ? '公開しました' : '下書きに保存しました') + '。本文にも線を引きました（線は自分にだけ見えます）';
        return memoOp(body, okMsg).then(function(ok){
          if (!ok && markId && !m.mark) hlDel(markId);    /* メモが保存できなかったら、いま引いた線は戻す */
          return ok;
        });
      }).then(function(ok){
        bSend.disabled = false;
        if (ok) { close(); try { getSelection().removeAllRanges(); } catch (e) {} }   /* 失敗したら書いた文は窓に残す */
      });
    }
  });
  fAfter.addEventListener('keydown', function(e){ if (e.key === 'Enter' && !e.isComposing) { e.preventDefault(); bSend.click(); } });
  fMemo.addEventListener('keydown', function(e){ if (e.key === 'Enter' && (e.ctrlKey || e.metaKey) && !e.isComposing) { e.preventDefault(); bSend.click(); } });
  document.addEventListener('keydown', function(e){ if (e.key === 'Escape' && sheet.classList.contains('on')) close(); });

  /* ---------- 置き換え指示を送る（送れなかったものは残して、あとで送り直す） ---------- */
  function loadQ(){ try { return JSON.parse(localStorage.getItem(QK) || '[]'); } catch (e) { return []; } }
  function saveQ(q){ try { localStorage.setItem(QK, JSON.stringify(q)); } catch (e) {} }

  var busy = false;
  function flush(loud){
    setBadge();
    if (busy || state === 'login') return;
    var q = loadQ(); if (!q.length) return;
    busy = true;
    var item = q[0];
    api('/api/edit/okikae', item).then(function(j){
      busy = false;
      if (j && j.ok) {
        saveQ(loadQ().filter(function(x){ return x.uid !== item.uid; }));
        if (loud) say('送りました' + (j.row ? '（置き換え指示 ' + j.row + ' 行目' + (j.marked ? '・' + j.marked + 'を要修正に' : '') + '）' : ''));
        flush(loud);
      } else {
        setBadge();
        if (j && j.err === 'login') say('ログインが切れています。このブラウザに残しました。左下の札から入り直すと送ります', 6000);
        else say('送れませんでした：' + ((j && j.err) === 'key' ? '受け口の合言葉が違います（Cloudflare の GAS_KEY）' : errMsg(j)), 10000);
      }
    }).catch(function(){
      busy = false; setBadge();
      if (loud) say('送れませんでした。このブラウザに残し、次に開いたとき送り直します', 6000);
    });
  }
  window.addEventListener('online', function(){ flush(false); });

  /* 古い確認モードの名残を片付ける（送信待ちは引き継ぐ） */
  try {
    var old = JSON.parse(localStorage.getItem('arcReviewQ') || '[]');
    if (old.length) { saveQ(loadQ().concat(old.map(function(x){ var y = {}; for (var k in x) if (k !== 'key') y[k] = x[k]; return y; }))); }
    localStorage.removeItem('arcReviewQ');
  } catch (e) {}

  /* ---------- マーカー（2026-12-10。編者だけ。印は /api/edit/mark に置く） ---------- */
  /* 層の文字の数え方：ルビ・段の札・注の番号・ボタン類は数えない（用語のボタンの字は本文なので数える） */
  var HL_SKIP = '.lab,rt,rp,a.nref,a.back,a.ban,.cpy,script,style,.rv-ui,.mz-tools';
  var HL_COLORS = {y: '黄', g: '緑', b: '青', p: '桃'};
  var HK = 'arcHlColor';
  var marks = [], hlLost = 0, hlAt = 0, hlChain = Promise.resolve();

  function hlLayers(){ return document.querySelectorAll('section.dan[id] .layer, section.tsu[id] .layer, section.dan[id] > .kan, section.tsu[id] > .kan'); }
  function hlKeyOf(layer){
    var cls = lcls(layer);
    var sec = layer.closest('section[id]');
    if (!cls || cls === 'Lc' || !sec) return null;
    var same = Array.prototype.filter.call(sec.querySelectorAll(LSEL), function(x){ return lcls(x) === cls; });
    return {dan: sec.id, layer: cls + ':' + same.indexOf(layer)};
  }
  function hlFind(dan, key){
    var sec = document.getElementById(dan);
    if (!sec) return null;
    var p = key.split(':'), same = Array.prototype.filter.call(sec.querySelectorAll(LSEL), function(x){ return lcls(x) === p[0]; });
    return same[+p[1]] || null;
  }
  /* 層の文字を、数える文字のノードの並びとして読む */
  function hlModel(layer){
    var nodes = [], text = '', w = document.createTreeWalker(layer, NodeFilter.SHOW_TEXT, {acceptNode: function(n){
      var e = n.parentNode;
      return e && e.closest && e.closest(HL_SKIP) && layer.contains(e.closest(HL_SKIP)) ? NodeFilter.FILTER_REJECT : NodeFilter.FILTER_ACCEPT;
    }});
    for (var n = w.nextNode(); n; n = w.nextNode()) { nodes.push({n: n, s: text.length}); text += n.nodeValue; }
    return {nodes: nodes, text: text};
  }
  /* 選択の端（ノードと位置）を、層の文字の何字目かに直す */
  function hlPos(model, c, o){
    var r = document.createRange(); r.setStart(c, o); r.collapse(true);
    for (var i = 0; i < model.nodes.length; i++) {
      var x = model.nodes[i];
      if (x.n === c) return x.s + o;
      try { if (r.comparePoint(x.n, 0) >= 0) return x.s; } catch (e) {}
    }
    return model.text.length;
  }
  /* 空白を除いた文字と、もとの位置の対応 */
  function hlSqueeze(s){
    var t = '', idx = [];
    for (var i = 0; i < s.length; i++) if (!/\s/.test(s[i])) { t += s[i]; idx.push(i); }
    return {t: t, idx: idx};
  }
  function sq(s){ return String(s || '').replace(/\s+/g, ''); }

  function hlCapture(){
    var sel = getSelection();
    if (!sel || sel.rangeCount === 0 || sel.isCollapsed) return null;
    var r = sel.getRangeAt(0);
    var layer = closest(r.startContainer, LSEL);
    if (!layer || closest(r.endContainer, LSEL) !== layer) return null;
    if (closest(r.startContainer, '.lab') || closest(r.startContainer, '.mz-tools')) return null;
    var k = hlKeyOf(layer);
    if (!k) return null;
    var m = hlModel(layer), s = hlPos(m, r.startContainer, r.startOffset), e = hlPos(m, r.endContainer, r.endOffset);
    if (e <= s) return null;
    var text = m.text.slice(s, e);
    if (!sq(text) || text.length > 2000) return null;
    return {dan: k.dan, layer: k.layer, text: text, start: s,
            pre: sq(m.text.slice(Math.max(0, s - 80), s)).slice(-20), post: sq(m.text.slice(e, e + 80)).slice(0, 20)};
  }

  /* 印の場所を探す：引いた文字の出てくる所のうち、前後の字がよく合い、もとの位置に近い所 */
  function hlResolve(mk, model){
    var S = hlSqueeze(model.text), t = sq(mk.text);
    if (!t) return null;
    var pre = sq(mk.pre), post = sq(mk.post), best = null;
    for (var i = S.t.indexOf(t), guard = 0; i >= 0 && guard < 500; i = S.t.indexOf(t, i + 1), guard++) {
      var a = 0, b = 0;
      while (a < pre.length && i - a - 1 >= 0 && S.t[i - a - 1] === pre[pre.length - a - 1]) a++;
      while (b < post.length && S.t[i + t.length + b] === post[b]) b++;
      var raw = S.idx[i], score = (a + b) * 1e7 - Math.abs(raw - (mk.start || 0));
      if (!best || score > best.score) best = {score: score, s: raw, e: S.idx[i + t.length - 1] + 1};
    }
    return best;
  }
  function hlWrap(layer, s, e, mk){
    var model = hlModel(layer), first = null;
    model.nodes.forEach(function(x){
      var len = x.n.nodeValue.length, ls = Math.max(s, x.s) - x.s, le = Math.min(e, x.s + len) - x.s;
      if (ls >= le) return;
      var node = x.n;
      if (!/\S/.test(node.nodeValue.slice(ls, le))) return;           /* 字のない所（行の区切りなど）は包まない */
      if (le < len) node.splitText(le);
      if (ls > 0) node = node.splitText(ls);
      var w = document.createElement('mark');
      w.className = 'arc-hl c-' + (HL_COLORS[mk.color] ? mk.color : 'y');
      w.setAttribute('data-hl', mk.id);
      node.parentNode.insertBefore(w, node); w.appendChild(node);
      if (!first) first = w;
    });
    return first;
  }
  function hlClear(){
    document.querySelectorAll('mark.arc-hl').forEach(function(w){
      var p = w.parentNode;
      while (w.firstChild) p.insertBefore(w.firstChild, w);
      p.removeChild(w); p.normalize();
    });
  }
  function hlRender(){
    hlClear();
    var lost = 0;
    marks.forEach(function(mk){
      var layer = hlFind(mk.dan, mk.layer), hit = layer && hlResolve(mk, hlModel(layer));
      if (!hit) { lost++; return; }
      hlWrap(layer, hit.s, hit.e, mk);
    });
    hlLost = lost; setBadge(); hlMemoFlags();
  }

  function hlApi(body){
    var p = hlChain.then(function(){
      body.page = PAGE;
      body.title = document.title.replace(/｜.*$/, '');
      body.path = location.pathname;
      return api('/api/edit/mark', body);
    }).then(function(j){
      if (j && j.ok) { marks = j.marks || []; return j; }
      throw j || {};
    });
    hlChain = p.catch(function(){});                  /* 一つずつ送る（同じページの印を二か所から同時に書き換えないように） */
    return p;
  }
  function hlFail(j){
    marks = marks.filter(function(x){ return !/^tmp-/.test(x.id); }); hlRender();
    hlLoad(true);
    say((j && j.err) === 'login' ? 'ログインが切れています。左下の札から入り直してください' : '印を保存できませんでした：' + errMsg(j), 6000);
  }
  function hlAdd(c, quiet){
    if (state === 'login') { if (!quiet) say('ログインが切れています。左下の札から入り直してください', 6000); return Promise.resolve(null); }
    var color = 'y';
    try { color = localStorage.getItem(HK) || 'y'; } catch (e) {}
    if (!HL_COLORS[color]) color = 'y';
    var tmp = {id: 'tmp-' + Date.now().toString(36), dan: c.dan, layer: c.layer, text: c.text, pre: c.pre, post: c.post, start: c.start, color: color};
    marks.push(tmp); hlRender();                         /* 先に引いて見せ、保存の返事で正にする */
    try { getSelection().removeAllRanges(); } catch (e) {}
    return hlApi({op: 'add', mark: tmp}).then(function(j){
      hlRender();
      var ms = j.marks || [];
      return ms.length ? ms[ms.length - 1].id : null;    /* 受け口は足した印を最後に置く（送るのは一つずつ） */
    }, function(j){ if (quiet) { marks = marks.filter(function(x){ return x !== tmp; }); hlRender(); } else hlFail(j); return null; });
  }
  function hlDel(id){
    marks = marks.filter(function(x){ return x.id !== id; }); hlRender();
    return hlApi({op: 'del', id: id}).then(function(){ hlRender(); }, function(){ hlLoad(true); });
  }
  /* 線とメモの結びつき */
  function memoFor(markId){ return memos.filter(function(x){ return x.mark && x.mark === markId; })[0] || null; }
  function hlMemoFlags(){
    document.querySelectorAll('mark.arc-hl').forEach(function(w){ w.classList.toggle('has-memo', !!memoFor(w.getAttribute('data-hl'))); });
  }
  function drawMemos(){
    M.render(memos, true);
    memos.forEach(function(m){
      if (!m.mark) return;
      var box = document.querySelector('.memo[data-id="' + m.id + '"] .mz-tools');
      if (box && !box.querySelector('[data-mz="jump"]')) box.insertAdjacentHTML('afterbegin', '<button type="button" data-mz="jump" data-id="' + esc(m.id) + '">↑ 本文の所へ</button>');
    });
    hlMemoFlags();
  }
  function flashEls(els){
    els.forEach(function(x){ x.classList.add('flash'); });
    setTimeout(function(){ els.forEach(function(x){ x.classList.remove('flash'); }); }, 3000);
  }
  function hlGo(markId){
    var ws = document.querySelectorAll('mark.arc-hl[data-hl="' + String(markId).replace(/[^A-Za-z0-9-]/g, '') + '"]');
    if (!ws.length) { say('本文の所が見つかりません（線が消されたか、本文が直った所かもしれません）', 5000); return; }
    ws[0].scrollIntoView({block: 'center'}); flashEls(Array.prototype.slice.call(ws));
  }
  function memoGo(memoId){
    var d = document.querySelector('.memo[data-id="' + memoId + '"]');
    if (!d) return;
    d.scrollIntoView({block: 'center'}); flashEls([d]);
  }

  /* 引いた所を押すと、色を変える・消す */
  var hlBar = el('div', 'rv-hlbar',
    Object.keys(HL_COLORS).map(function(c){ return '<button type="button" class="dot c-' + c + '" data-c="' + c + '" aria-label="' + HL_COLORS[c] + '"></button>'; }).join('') +
    '<button type="button" class="tx m">メモを書く</button><button type="button" class="tx del">消す</button><button type="button" class="tx x">閉じる</button>');
  document.body.appendChild(hlBar);
  var hlCur = null;
  function hlBarOff(){ hlBar.classList.remove('on'); hlCur = null; }
  function hlBarOn(id){
    var mk = marks.filter(function(x){ return x.id === id; })[0];
    if (!mk || /^tmp-/.test(id)) return;
    hlCur = mk;
    hlBar.querySelectorAll('.dot').forEach(function(d){ d.classList.toggle('now', d.getAttribute('data-c') === mk.color); });
    var del = hlBar.querySelector('.del'); del.classList.remove('armed'); del.textContent = '消す';
    hlBar.querySelector('.m').textContent = memoFor(mk.id) ? 'メモを見る' : 'メモを書く';
    gos.classList.remove('on'); hlBar.classList.add('on');
  }
  hlBar.addEventListener('pointerdown', function(e){ e.preventDefault(); });
  hlBar.addEventListener('click', function(e){
    var b = e.target.closest('button');
    if (!b || !hlCur) return;
    var mk = hlCur;
    if (b.classList.contains('x')) { hlBarOff(); return; }
    if (b.classList.contains('m')) {
      var mm = memoFor(mk.id);
      hlBarOff();
      if (mm) memoGo(mm.id);
      else openMemo({dan: mk.dan, text: '「' + clean(mk.text).trim() + '」\n', mark: mk.id});
      return;
    }
    if (b.classList.contains('dot')) {
      var c = b.getAttribute('data-c');
      try { localStorage.setItem(HK, c); } catch (e2) {}
      if (c === mk.color) { hlBarOff(); return; }
      mk.color = c; hlRender(); hlBarOff();
      hlApi({op: 'color', id: mk.id, color: c}).then(function(){ hlRender(); }, hlFail);
      return;
    }
    if (b.classList.contains('del')) {
      if (!b.classList.contains('armed')) { b.classList.add('armed'); b.textContent = 'もう一度押すと消す'; return; }
      marks = marks.filter(function(x){ return x !== mk; }); hlRender(); hlBarOff();
      var had = memoFor(mk.id);
      hlApi({op: 'del', id: mk.id}).then(function(){ hlRender(); say(had ? '印を消しました（メモは残っています）' : '印を消しました'); }, hlFail);
    }
  });
  document.addEventListener('click', function(e){
    var w = e.target.closest && e.target.closest('mark.arc-hl');
    if (!w) { if (hlCur && !(e.target.closest && e.target.closest('.rv-hlbar'))) hlBarOff(); return; }
    if (e.target.closest('a,button')) return;            /* 注の番号・用語のボタンはそのまま */
    var sel = getSelection();
    if (sel && !sel.isCollapsed) return;                 /* 選んでいる最中は出さない */
    hlBarOn(w.getAttribute('data-hl'));
  });
  document.addEventListener('keydown', function(e){ if (e.key === 'Escape' && hlCur) hlBarOff(); });

  /* 読み込み。quiet でなければ、見つからない印を知らせ、?hl= の印の所へ移る */
  function hlLoad(quiet){
    hlAt = Date.now();
    return api('/api/edit/mark?page=' + encodeURIComponent(PAGE)).then(function(j){
      if (!j || !j.ok) return;
      var same = JSON.stringify(j.marks || []) === JSON.stringify(marks);
      marks = j.marks || [];
      if (!same || !quiet) hlRender();
      if (quiet) return;
      if (hlLost) say('見つからない印が ' + hlLost + ' 本あります（本文が直った所かもしれません）。一覧は左下の札から', 6000);
      var go = new URLSearchParams(location.search).get('hl');
      if (go) {
        var w = document.querySelector('mark.arc-hl[data-hl="' + go.replace(/[^A-Za-z0-9-]/g, '') + '"]');
        if (w) { w.scrollIntoView({block: 'center'}); document.querySelectorAll('mark.arc-hl[data-hl="' + w.getAttribute('data-hl') + '"]').forEach(function(x){ x.classList.add('flash'); }); setTimeout(function(){ document.querySelectorAll('mark.flash').forEach(function(x){ x.classList.remove('flash'); }); }, 4000); }
        else say('その印はこのページで見つかりませんでした', 5000);
        try { history.replaceState(null, '', location.pathname + location.hash); } catch (e) {}
      }
    }).catch(function(){});
  }
  /* ほかの端末で引いた印：このタブに戻ってきたとき、30秒以上たっていれば読み直す（選んでいる最中・窓を開いている最中は待つ） */
  document.addEventListener('visibilitychange', function(){
    if (document.visibilityState !== 'visible' || Date.now() - hlAt < 30e3 || state === 'login') return;
    var sel = getSelection();
    if (sheet.classList.contains('on') || hlCur || (sel && !sel.isCollapsed)) return;
    hlLoad(true); bmLoad();
  });

  /* ---------- しおり（2026-12-10。編者だけ。/api/edit/shiori に置く） ---------- */
  /* 段の見出しの右に 🔖。押すと挟む、もう一度押すと外す。一覧は /edit */
  var shiori = [], bmChain = Promise.resolve();
  function bmLabel(sec){
    var no = sec.querySelector('.dh .no'), h = sec.querySelector('h2, h3'), t = sec.id;
    if (h) { h = h.cloneNode(true); h.querySelectorAll('.ts').forEach(function(x){ x.insertAdjacentText('beforebegin', '　'); }); t = h.textContent.trim(); }
    return ((no ? no.textContent.trim() + '　' : '') + t).slice(0, 80);
  }
  function bmDraw(){
    document.querySelectorAll('section.dan[id], section.tsu[id]').forEach(function(sec){
      var b = sec.querySelector(':scope > .dh > .rv-bm, :scope > .rv-bm');
      if (!b) {
        b = document.createElement('button');
        b.type = 'button'; b.className = 'rv-ui rv-bm';
        var dh = sec.querySelector(':scope > .dh'), no = dh && dh.querySelector(':scope > .no');
        if (no) dh.insertBefore(b, no.nextSibling); else if (dh) dh.insertBefore(b, dh.firstChild); else sec.insertBefore(b, sec.firstChild);   /* 段の番号のすぐ右 */
      }
      var on = shiori.some(function(x){ return x.page === PAGE && x.dan === sec.id; });
      b.classList.toggle('on', on);
      b.textContent = on ? '🔖 しおり' : '🔖';
      b.title = on ? 'しおりを外す' : 'この段にしおりを挟む';
      b.setAttribute('aria-pressed', on ? 'true' : 'false');
    });
  }
  function bmApi(body){
    var p = bmChain.then(function(){ return api('/api/edit/shiori', body); }).then(function(j){
      if (j && j.ok) { shiori = j.items || []; return j; }
      throw j || {};
    });
    bmChain = p.catch(function(){});
    return p;
  }
  function bmLoad(){
    return api('/api/edit/shiori').then(function(j){ if (j && j.ok) { shiori = j.items || []; bmDraw(); } }).catch(function(){});
  }
  document.addEventListener('click', function(e){
    var b = e.target.closest && e.target.closest('.rv-bm');
    if (!b) return;
    e.preventDefault();
    if (state === 'login') { say('ログインが切れています。左下の札から入り直してください', 6000); return; }
    var sec = b.closest('section[id]'), cur = shiori.filter(function(x){ return x.page === PAGE && x.dan === sec.id; })[0];
    var before = shiori.slice();
    if (cur) {
      shiori = shiori.filter(function(x){ return x !== cur; }); bmDraw();
      bmApi({op: 'del', id: cur.id}).then(function(){ bmDraw(); say('しおりを外しました'); }, function(j){ shiori = before; bmDraw(); say('外せませんでした：' + errMsg(j), 6000); });
    } else {
      shiori = [{id: 'tmp', page: PAGE, dan: sec.id}].concat(shiori); bmDraw();
      bmApi({op: 'add', page: PAGE, path: location.pathname, title: document.title.replace(/｜.*$/, ''), dan: sec.id, label: bmLabel(sec)})
        .then(function(){ bmDraw(); say('しおりを挟みました（一覧は左下の札から）'); }, function(j){ shiori = before; bmDraw(); say('挟めませんでした：' + errMsg(j), 6000); });
    }
  });

  /* ---------- 校閲の色（2026-12-12。決まりは claude/検証段階.md） ---------- */
  /* 段の見出しに ●（赤：確かめ待ちあり／黄：未通読／緑：通読済み・照合前／青✓：校閲済み）。押すと「通読した」「校閲済みにする」。
     材料は build が作る /data/kensho_index.json（指紋・赤の数・照合）と、受け口 /api/edit/kensho の記録。
     直した段は指紋が変わるので、記録があっても効かない（最初から）。上げるのは編者のボタンだけ。 */
  var KS = {idx: null, rec: {}}, ksOpen = null;
  var KSC = {r: ['#c8102e', '赤'], y: ['#c99700', '黄'], g: ['#2e8b57', '緑'], b: ['#1f6fd1', '青']};
  var ksCss = document.createElement('style');
  ksCss.textContent =
    '.rv-ks{font-size:13px;line-height:1.4;padding:1px 8px;border-radius:999px;border:1px solid currentColor;background:transparent;cursor:pointer;white-space:nowrap;margin-left:4px}' +
    '.rv-ks i{font-style:normal;margin-right:3px}' +
    '.rv-kspan{margin:6px 0 10px;padding:10px 12px;border:1px solid #c9bfa8;border-radius:8px;background:#fffdf7;font-size:14px}' +
    '.rv-kspan p{margin:0 0 6px}.rv-kspan .row{display:flex;flex-wrap:wrap;gap:8px;margin-top:8px}' +
    '.rv-kspan button{font-size:14px;padding:5px 14px;border-radius:999px;border:1px solid #555;background:#fff;color:#333;cursor:pointer}' +
    '.rv-kspan button.up{border-color:#1f6fd1;background:#1f6fd1;color:#fff}.rv-kspan button:disabled{opacity:.4;cursor:default}' +
    '.rv-kspan .why{font-size:12px;color:#777}' +
    '.rv-kstab{margin:10px 0 0;font-size:14px}.rv-kstab summary{cursor:pointer;color:#555}' +
    '.rv-kstab .sum span{margin-right:12px;white-space:nowrap}.rv-kstab ol{list-style:none;padding:0;margin:8px 0 0;display:flex;flex-wrap:wrap;gap:4px}' +
    '.rv-kstab ol a{display:inline-block;min-width:2.6em;text-align:center;padding:2px 6px;border-radius:6px;border:1px solid currentColor;text-decoration:none;font-size:12px}' +
    '@media (prefers-color-scheme:dark){.rv-kspan{background:#1f1d1a;border-color:#555;color:#eee}.rv-kspan button{background:#1f1d1a;color:#eee;border-color:#888}.rv-kstab summary{color:#bbb}}';
  document.head.appendChild(ksCss);
  function ksEntry(id){
    var p = KS.idx && KS.idx[PAGE];
    if (!p) return null;
    for (var i = 0; i < p.d.length; i++) if (p.d[i][0] === id) return p.d[i];
    return null;
  }
  function ksState(id){
    var d = ksEntry(id);
    if (!d) return null;
    var r = KS.rec[id] || {}, fp = d[1];
    var t = r.t && r.t.h === fp ? r.t : null, k = t && r.k && r.k.h === fp ? r.k : null;
    var c = d[2] ? 'r' : !t ? 'y' : !k ? 'g' : 'b';
    return {c: c, red: d[2], q: d[4] || 0, rp: d[5] || 0, fp: fp, shogo: !!d[3], t: t, k: k, stale: !!(r.t && !t)};
  }
  function ksLabel(st){
    if (st.c === 'r') return ksWhy(st, true);
    if (st.c === 'y') return '未通読';
    if (st.c === 'g') return '通読済み ' + st.t.at.slice(5);
    return '校閲済み ' + st.k.at.slice(5);
  }
  /* 赤のわけ：赤字（要確認の注）と、[?]（教行信証の訓点）・〔？〕（読みの不確か）を分けて出す。どれもページでは赤字 */
  function ksWhy(st, short){
    var dq = st.red - st.q - st.rp, a = [];
    if (st.rp) a.push((short ? '報告 ' : 'ご報告の確認中 ') + st.rp);
    if (dq) a.push('赤字 ' + dq);
    if (st.q) a.push((short ? '' : '読みの不確か') + (PAGE.indexOf('kyogyo') === 0 ? '[?]' : '〔？〕') + ' ' + st.q);
    return a.join('・');
  }
  function ksDraw(){
    if (!KS.idx) return;
    document.querySelectorAll('section.dan[id], section.tsu[id]').forEach(function(sec){
      var st = ksState(sec.id), dh = sec.querySelector(':scope > .dh');
      if (!st || !dh) return;
      var b = dh.querySelector(':scope > .rv-ks');
      if (!b) {
        b = document.createElement('button'); b.type = 'button'; b.className = 'rv-ui rv-ks';
        var bm = dh.querySelector(':scope > .rv-bm'), no = dh.querySelector(':scope > .no'), at = bm || no;
        if (at) dh.insertBefore(b, at.nextSibling); else dh.insertBefore(b, dh.firstChild);
      }
      b.style.color = KSC[st.c][0];
      b.innerHTML = '<i>' + (st.c === 'b' ? '✓' : '●') + '</i>' + esc(ksLabel(st));
      b.title = KSC[st.c][1] + '：' + ksLabel(st) + (st.stale ? '（直したので最初からになりました）' : '');
      b.setAttribute('aria-label', b.title);
    });
    ksTable();
    if (ksOpen) ksPanel(ksOpen);
  }
  function ksTable(){
    var p = KS.idx && KS.idx[PAGE], h1 = document.querySelector('h1');
    if (!p || !h1) return;
    var box = document.querySelector('.rv-kstab');
    var open = box ? box.open : false;
    if (!box) {
      box = document.createElement('details'); box.className = 'rv-ui rv-kstab';
      var hd = h1.closest('header') || h1.parentNode;
      hd.appendChild(box);
    }
    var n = {r: 0, y: 0, g: 0, b: 0}, items = '';
    p.d.forEach(function(d){
      var st = ksState(d[0]); n[st.c]++;
      var sec = document.getElementById(d[0]), no = sec && sec.querySelector('.dh .no');
      var lab = no ? no.textContent.replace(/\s+/g, '').replace(/^段/, '') : d[0].replace(/^.*-/, '');
      items += '<li><a href="#' + esc(d[0]) + '" style="color:' + KSC[st.c][0] + '" title="' + esc(ksLabel(st)) + '">' + (st.c === 'b' ? '✓' : '') + esc(lab) + '</a></li>';
    });
    box.innerHTML = '<summary>校閲の進み（編者だけ）　<span class="sum">' +
      ['r', 'y', 'g', 'b'].map(function(c){ return '<span style="color:' + KSC[c][0] + '">' + (c === 'b' ? '✓' : '●') + KSC[c][1] + ' ' + n[c] + '</span>'; }).join('') +
      '</span></summary><ol>' + items + '</ol>';
    box.open = open;
  }
  function ksPanel(id){
    var sec = document.getElementById(id), st = ksState(id);
    document.querySelectorAll('.rv-kspan').forEach(function(x){ if (x.dataset.id !== id) x.remove(); });
    if (!sec || !st) return;
    var pn = sec.querySelector(':scope > .rv-kspan');
    if (!pn) { pn = document.createElement('div'); pn.className = 'rv-ui rv-kspan'; pn.dataset.id = id; var dh = sec.querySelector(':scope > .dh'); sec.insertBefore(pn, dh ? dh.nextSibling : sec.firstChild); }
    var why = '';
    if (st.c === 'r') why = '確かめ待ちがあります（' + ksWhy(st, false) + '）。' + (st.q ? (PAGE.indexOf('kyogyo') === 0 ? '[?] は訓点の赤い字・仮名です。' : '〔？〕は現代仮名（書き下し）の中の赤字です。') : '') + 'すべて片づくと黄になります。';
    else if (st.c === 'y') why = 'まだ通読していません。' + (st.stale ? '直したので、前の通読の記録は効かなくなりました。' : '');
    else if (st.c === 'g') why = '通読済み（' + st.t.at + '）。' + (st.shogo ? '照合の記録はそろっています。' : '照合の記録（本文の照合・書き下しの比較の判定）がまだなので、校閲済みにはできません。');
    else why = '校閲済み（' + st.k.at + '）。次の公開で、読む人のページにも✓が出ます。';
    pn.innerHTML = '<p><b style="color:' + KSC[st.c][0] + '">' + (st.c === 'b' ? '✓' : '●') + ' ' + KSC[st.c][1] + '</b>　' + esc(why) + '</p>' +
      '<div class="row">' +
      (st.c === 'y' ? '<button type="button" class="up" data-ks="tsudoku">通読した</button>' : '') +
      (st.c === 'g' ? '<button type="button" class="up" data-ks="kousetsu"' + (st.shogo ? '' : ' disabled') + '>校閲済みにする</button>' : '') +
      (st.k ? '<button type="button" data-ks="undo" data-w="k">校閲済みを外す</button>' : '') +
      (st.t ? '<button type="button" data-ks="undo" data-w="t">通読を外す</button>' : '') +
      '<button type="button" data-ks="close">閉じる</button></div>' +
      '<p class="why">上げるのは編者のボタンだけ。直すと自動で最初からになります（条件は凡例「校閲と✓」）。</p>';
  }
  function ksLoad(){
    var idx = fetch('/data/kensho_index.json?t=' + Math.floor(Date.now() / 6e5), {cache: 'no-cache'}).then(function(r){ return r.ok ? r.json() : null; }).catch(function(){ return null; });
    var rec = api('/api/edit/kensho?page=' + encodeURIComponent(PAGE)).catch(function(){ return {}; });
    return Promise.all([idx, rec]).then(function(a){
      if (a[0]) KS.idx = a[0].p || {};
      if (a[1] && a[1].ok) KS.rec = a[1].dans || {};
      ksDraw();
    });
  }
  document.addEventListener('click', function(e){
    var b = e.target.closest && e.target.closest('.rv-ks');
    if (b) { e.preventDefault(); var id = b.closest('section[id]').id; ksOpen = ksOpen === id ? null : id; if (ksOpen) ksPanel(id); else document.querySelectorAll('.rv-kspan').forEach(function(x){ x.remove(); }); return; }
    var k = e.target.closest && e.target.closest('[data-ks]');
    if (!k) return;
    e.preventDefault();
    var id = k.closest('.rv-kspan').dataset.id, op = k.dataset.ks;
    if (op === 'close') { ksOpen = null; k.closest('.rv-kspan').remove(); return; }
    if (state === 'login') { say('ログインが切れています。左下の札から入り直してください', 6000); return; }
    var st = ksState(id);
    k.disabled = true;
    api('/api/edit/kensho', {op: op, what: k.dataset.w, page: PAGE, dan: id, h: st && st.fp, path: location.pathname, title: document.title.replace(/｜.*$/, '')}).then(function(j){
      if (j && j.ok) {
        KS.rec = j.dans || {}; ksDraw();
        say(op === 'tsudoku' ? '通読済みにしました（緑）' : op === 'kousetsu' ? '校閲済みにしました（青✓）' : '外しました');
      } else { k.disabled = false; say('できませんでした：' + errMsg(j), 6000); }
    });
  });
  var ksBox = document.getElementById('dans');
  if (ksBox && 'MutationObserver' in window) new MutationObserver(function(){ bmDraw(); ksDraw(); akDraw(); }).observe(ksBox, {childList: true});

  /* ---------- 赤字の「このままでOK」（2026-12-12。慈海さん） ---------- */
  /* 編者モードで赤字を押すと、下に小さな帯：注の赤字・[?] は「このままでOK」「直す」、〔？〕は「読みを入れる」、
     報告確認中の一行は「誤りではなかった」。OK は /api/edit/akaok（KV a:<ページID>）に置き、その場で灰色にする。
     ページの赤字が外れるのは、公開のときに林が tools/akaok_apply.py で data に当ててから（注には何も残さない）。 */
  var AK = [], akCur = null;
  var akCss = document.createElement('style');
  akCss.textContent =
    '.ak-ok,.ak-ok *{color:#9a9a9a!important;text-decoration:line-through;text-decoration-color:#9a9a9a}' +
    'section[id] .dq,section[id] a.nref.dq,section[id] .kun .uq,section[id] .wn.q{cursor:pointer}' +
    '.rv-akbar{position:fixed;left:0;right:0;margin:0 auto;width:max-content;max-width:94vw;box-sizing:border-box;bottom:16px;z-index:9998;display:none;flex-wrap:wrap;justify-content:center;align-items:center;gap:8px;background:#fffdf7;border:1px solid #c8102e;border-radius:16px;padding:8px 12px;box-shadow:0 4px 14px rgba(0,0,0,.2)}' +
    '.rv-akbar.on{display:flex}@media (max-width:600px){.rv-akbar{bottom:120px}}' +
    '.rv-akbar .t{font-size:13px;color:#555;max-width:80vw}' +
    '.rv-akbar button{font-size:14px;padding:6px 14px;border-radius:999px;border:1px solid #555;background:#fff;color:#333;cursor:pointer;white-space:nowrap}' +
    '.rv-akbar button.ok{border-color:#2e8b57;background:#2e8b57;color:#fff}.rv-akbar button.fx{border-color:#b45309;color:#b45309}' +
    '.rpnote .rv-akrp{margin-left:.8em;font-size:12px;padding:1px 10px;border-radius:999px;border:1px solid currentColor;background:transparent;color:inherit;cursor:pointer}' +
    '@media (prefers-color-scheme:dark){.rv-akbar{background:#1f1d1a}.rv-akbar .t{color:#ccc}.rv-akbar button{background:#1f1d1a;color:#eee;border-color:#888}}';
  document.head.appendChild(akCss);
  var akBar = el('div', 'rv-akbar'); document.body.appendChild(akBar);
  function akSec(e){ return e.closest('section[id]'); }
  function akNote(e){                              /* 注の赤字の番号（1から）と、注の語 */
    var a = e.matches('a.nref') ? e : e.matches('li.dq') ? null : (e.nextElementSibling && e.nextElementSibling.matches('a.nref.dq') ? e.nextElementSibling : e.querySelector('a.nref.dq'));
    var id = a ? a.id : e.id, m = /-(\d+)$/.exec(id || '');
    return m ? {k: +m[1], ref: a} : null;
  }
  function akUqs(sec){ return [].slice.call(sec.querySelectorAll('.layer.Lk .uq, :scope > .kan .uq')); }
  function akTarget(e){
    var sec = akSec(e); if (!sec) return null;
    if (e.closest('.kun .uq')) { var u = e.closest('.uq'), list = akUqs(sec); return {kind: 'q', dan: sec.id, n: list.indexOf(u), cnt: list.length, el: u, w: u.textContent.slice(0, 10)}; }
    if (e.closest('.wn.q')) return {kind: 'wq', dan: sec.id, el: e.closest('.wn.q')};
    var d = e.closest('a.nref.dq, span.dq, li.dq');
    if (d) { var nt = akNote(d); if (!nt) return null; var sp = nt.ref && nt.ref.previousElementSibling && nt.ref.previousElementSibling.matches('span.dq') ? nt.ref.previousElementSibling : null;
      return {kind: 'dq', dan: sec.id, k: nt.k, el: sp || nt.ref || d, ref: nt.ref, w: (sp ? sp.textContent : '').slice(0, 20)}; }
    return null;
  }
  function akFind(t){
    return AK.filter(function(x){ return x.dan === t.dan && x.kind === t.kind && (t.kind !== 'dq' || x.k === t.k) && (t.kind !== 'q' || (x.n === t.n && x.cnt === t.cnt)); })[0] || null;
  }
  function akDraw(){
    document.querySelectorAll('.ak-ok').forEach(function(x){ x.classList.remove('ak-ok'); });
    AK.forEach(function(x){
      var sec = document.getElementById(x.dan); if (!sec) return;
      if (x.kind === 'dq') {
        var ref = document.getElementById('r-' + x.dan + '-' + x.k), li = document.getElementById('n-' + x.dan + '-' + x.k);
        [ref, ref && ref.previousElementSibling && ref.previousElementSibling.matches('span.dq') ? ref.previousElementSibling : null, li].forEach(function(e){ if (e) e.classList.add('ak-ok'); });
      } else if (x.kind === 'q') {
        var list = akUqs(sec); if (list.length === x.cnt && list[x.n]) list[x.n].classList.add('ak-ok');
      } else if (x.kind === 'rp') {
        var rp = sec.querySelector('.rpnote'); if (rp) rp.classList.add('ak-ok');
      }
    });
    document.querySelectorAll('.rpnote').forEach(function(rp){
      if (rp.querySelector('.rv-akrp')) return;
      var b = document.createElement('button'); b.type = 'button'; b.className = 'rv-ui rv-akrp'; b.textContent = '誤りではなかった';
      rp.appendChild(b);
    });
    document.querySelectorAll('.rpnote').forEach(function(rp){
      var sec = akSec(rp), b = rp.querySelector('.rv-akrp');
      if (b && sec) b.textContent = AK.some(function(x){ return x.dan === sec.id && x.kind === 'rp'; }) ? '取り消す' : '誤りではなかった';
    });
  }
  function akApi(body){
    body.page = PAGE; body.path = location.pathname; body.title = document.title.replace(/｜.*$/, '');
    return api('/api/edit/akaok', body).then(function(j){ if (j && j.ok) { AK = j.items || []; akDraw(); } return j; });
  }
  function akLoad(){ return api('/api/edit/akaok?page=' + encodeURIComponent(PAGE)).then(function(j){ if (j && j.ok) { AK = j.items || []; akDraw(); } }).catch(function(){}); }
  function akOff(){ akBar.classList.remove('on'); akCur = null; }
  function akSelect(t){                            /* 「直す」：赤字の所を選んだことにして、置き換え指示を開く */
    var r = document.createRange(), e = t.el;
    if (t.kind === 'dq' && !e.matches('span.dq') && t.ref) {
      var p = t.ref.previousSibling;
      if (!p || p.nodeType !== 3 || !p.textContent.length) return null;
      r.setStart(p, Math.max(0, p.textContent.length - 2)); r.setEnd(p, p.textContent.length);
    } else r.selectNodeContents(e);
    var sel = getSelection(); sel.removeAllRanges(); sel.addRange(r);
    var o = capture(); sel.removeAllRanges(); return o;
  }
  function akShow(t){
    akCur = t;
    var done = akFind(t), lab;
    if (t.kind === 'dq') {
      var li = document.getElementById('n-' + t.dan + '-' + t.k), nt = li ? (li.querySelector('span') || li).textContent.trim() : '';
      lab = '注 ' + t.k + (t.w ? '「' + t.w + '」' : '') + (nt ? '：' + (nt.length > 90 ? nt.slice(0, 90) + '…' : nt) : '');
    }
    else if (t.kind === 'q') lab = '訓点の [?]（この段の ' + (t.n + 1) + ' / ' + t.cnt + '）';
    else lab = '〔？〕（読めない・読みに自信がない所）';
    akBar.innerHTML = '<span class="t">' + esc(lab) + (done ? '　OK済み（公開すると赤字が外れます）' : '') + '</span>' +
      (t.kind === 'wq' ? '<button type="button" class="fx" data-ak="fix">読みを入れる</button>'
        : (done ? '<button type="button" data-ak="undo">OKを取り消す</button>' : '<button type="button" class="ok" data-ak="ok">このままでOK</button>') +
          '<button type="button" class="fx" data-ak="fix">直す</button>') +
      '<button type="button" data-ak="x">閉じる</button>';
    akBar.classList.add('on');
  }
  document.addEventListener('click', function(e){
    var rpb = e.target.closest && e.target.closest('.rv-akrp');
    if (rpb) {
      e.preventDefault();
      if (state === 'login') { say('ログインが切れています。左下の札から入り直してください', 6000); return; }
      var sec = akSec(rpb), had = AK.filter(function(x){ return x.dan === sec.id && x.kind === 'rp'; })[0];
      (had ? akApi({op: 'del', id: had.id}) : akApi({op: 'add', item: {dan: sec.id, kind: 'rp'}})).then(function(j){
        say(j && j.ok ? (had ? '取り消しました' : '「誤りではなかった」にしました（公開すると、この一行が外れます）') : 'できませんでした：' + errMsg(j), 5000);
      });
      return;
    }
    var b = e.target.closest && e.target.closest('[data-ak]');
    if (b && akCur) {
      e.preventDefault();
      var t = akCur, op = b.getAttribute('data-ak');
      if (op === 'x') { akOff(); return; }
      if (op === 'fix') { var o = akSelect(t); akOff(); if (o) openFix(o); else say('この所はうまく選べませんでした。語句を指で選んで「✎ 直す」から送ってください', 6000); return; }
      if (state === 'login') { say('ログインが切れています。左下の札から入り直してください', 6000); return; }
      b.disabled = true;
      var done = akFind(t);
      (op === 'undo' && done ? akApi({op: 'del', id: done.id}) : akApi({op: 'add', item: {dan: t.dan, kind: t.kind, k: t.k, n: t.n, cnt: t.cnt, w: t.w}})).then(function(j){
        if (j && j.ok) { say(op === 'undo' ? 'OK を取り消しました' : 'このままでOK にしました（公開すると赤字が外れます）'); akShow(t); }
        else { b.disabled = false; say('できませんでした：' + errMsg(j), 6000); }
      });
      return;
    }
    if (e.target.closest && e.target.closest('.rv-akbar')) return;
    if (getSelection && !getSelection().isCollapsed) return;   /* 語句を選んでいるときは、いつもの「直す」「メモ」 */
    var t2 = e.target.closest && akTarget(e.target);
    if (t2) { e.preventDefault(); e.stopPropagation(); akShow(t2); return; }
    if (akBar.classList.contains('on') && !(e.target.closest && e.target.closest('.rv-sheet'))) akOff();
  }, true);

  setBadge();
  bmDraw();
  ksLoad();
  akLoad();
  var goMemo = new URLSearchParams(location.search).get('memo');
  refresh().then(function(){ flush(false); bmLoad(); return hlLoad(false); }).then(function(){
    /* 入口の一覧からメモを押して来たとき（?memo=<メモの id>）は、そのメモの所へ */
    var go = goMemo;
    if (!go) return;
    if (document.querySelector('.memo[data-id="' + go.replace(/[^A-Za-z0-9-]/g, '') + '"]')) memoGo(go.replace(/[^A-Za-z0-9-]/g, ''));
    else say('そのメモはこのページで見つかりませんでした', 5000);
    try { history.replaceState(null, '', location.pathname + location.hash); } catch (e) {}
  });
})();
