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
  var state = 'checking';                     /* checking / ok / login */

  /* ---------- 見た目 ---------- */
  var css = document.createElement('style');
  css.textContent =
    '.rv-ui{font-family:system-ui,-apple-system,"Hiragino Sans","Yu Gothic UI",sans-serif;font-size:15px;line-height:1.5;color:#222}' +
    '.rv-gos{position:fixed;left:50%;bottom:16px;transform:translateX(-50%);z-index:9998;display:none;gap:8px}' +
    '.rv-gos.on{display:flex}' +
    '@media (max-width:600px){.rv-gos{bottom:120px}}' +   /* スマホは本文3行分ほど上に（2026-11-03 慈海さん） */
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
    '@media (prefers-color-scheme:dark){.rv-sheet{background:#1f1d1a;color:#eee}.rv-sheet .ctx{background:#2d2a24}.rv-sheet .meta,.rv-sheet label{color:#aaa}.rv-sheet input[type=text],.rv-sheet textarea{background:#111;color:#eee;border-color:#555}.rv-sheet .btns button{background:#1f1d1a}.rv-sheet .q{color:#ccc}.mz-tools button{color:#8fc7b4;border-color:#8fc7b4}.mz-tools button.warn{color:#fda4af;border-color:#fda4af}}';
  document.head.appendChild(css);

  function el(tag, cls, html){ var e = document.createElement(tag); e.className = 'rv-ui ' + (cls || ''); if (html != null) e.innerHTML = html; return e; }
  function esc(s){ return String(s).replace(/[&<>"]/g, function(c){ return {'&':'&amp;','<':'&lt;','>':'&gt;','"':'&quot;'}[c]; }); }

  var gos = el('div', 'rv-gos', '<button type="button" class="k">✎ 直す</button><button type="button" class="m">＋ メモ</button>');
  var badge = el('a', 'rv-badge', '編者モード');
  var toast = el('div', 'rv-toast');
  var sheet = el('div', 'rv-sheet',
    '<div class="in"><div class="meta"></div><div class="ctx"></div>' +
    '<div class="f-k"><label for="rv-after">直した後</label><input type="text" id="rv-after" autocomplete="off" autocapitalize="off" spellcheck="false">' +
    '<div class="hint">空にして送ると「削除」。文字を足すときは、隣の字ごと選んで打ち直す。</div>' +
    '<label for="rv-note">林へのメモ（なくてもよい）</label><textarea id="rv-note" rows="2"></textarea>' +
    '<label class="q"><input type="checkbox" id="rv-q">？ 確かめてから（林が調べてから直す）</label></div>' +
    '<div class="f-m"><label for="rv-memo">メモ（編者個人の理解）</label><textarea id="rv-memo" class="big"></textarea>' +
    '<label class="q pubq"><input type="checkbox" id="rv-pub">すぐ公開する（外すと下書き。自分にだけ見える）</label></div>' +
    '<div class="btns"><button type="button" class="cancel">やめる</button><button type="button" class="send">送る</button></div></div>');
  document.body.appendChild(gos); document.body.appendChild(badge); document.body.appendChild(toast); document.body.appendChild(sheet);
  var fAfter = sheet.querySelector('#rv-after'), fNote = sheet.querySelector('#rv-note'), fQ = sheet.querySelector('#rv-q');
  var fMemo = sheet.querySelector('#rv-memo'), fPub = sheet.querySelector('#rv-pub'), bSend = sheet.querySelector('.send');
  var bK = gos.querySelector('.k'), bM = gos.querySelector('.m');

  var tt;
  function say(msg, ms){ toast.textContent = msg; toast.classList.add('on'); clearTimeout(tt); tt = setTimeout(function(){ toast.classList.remove('on'); }, ms || 3500); }
  var loginUrl = '/edit?back=' + encodeURIComponent(location.pathname + location.hash);
  function setBadge(){
    var n = loadQ().length;
    if (state === 'login') {
      badge.className = 'rv-ui rv-badge login'; badge.href = loginUrl;
      badge.textContent = 'ログインが切れています（押して入り直す）' + (n ? '・送信待ち ' + n : '');
    } else {
      badge.className = 'rv-ui rv-badge'; badge.removeAttribute('href');
      badge.textContent = '編者モード' + (state === 'checking' ? '…' : '') + (n ? '・送信待ち ' + n : '');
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
      if (j.ok) { memos = j.memos || []; M.render(memos, true); }
      else if (j.err === 'login') { M.loadPublic(); }      /* 入れないあいだは読む人と同じ見え方 */
      return j;
    }).catch(function(){ M.loadPublic(); });
  }
  function apply(j, okMsg){
    if (j && j.ok) { memos = j.memos || []; M.render(memos, true); if (okMsg) say(okMsg); return true; }
    say(errMsg(j), 6000); return false;
  }
  function memoOp(body, okMsg){
    body.page = PAGE;
    return api('/api/edit/memo', body).then(function(j){ return apply(j, okMsg); }, function(){ say('つながりません。少しして、もう一度', 6000); return false; });
  }

  /* メモ欄のボタン（reader.js が data-mz に操作の名、data-id にメモの id を付けて描く） */
  document.addEventListener('click', function(e){
    var b = e.target.closest && e.target.closest('button[data-mz]');
    if (!b) return;
    var op = b.getAttribute('data-mz'), id = b.getAttribute('data-id'), sec = b.closest('section[id]');
    var m = memos.filter(function(x){ return x.id === id; })[0];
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
    var cls = (layer.className.match(/\bL[a-z]\b/) || [])[0] || '';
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
    var layer = closest(r.startContainer, '.layer'), sec = closest(r.startContainer, 'section[id]');
    if (!layer || !sec || closest(r.endContainer, '.layer') !== layer) return null;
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
  var cur = null, hideT;
  document.addEventListener('selectionchange', function(){
    if (sheet.classList.contains('on')) return;
    var c = capture();
    if (c) {
      cur = c; clearTimeout(hideT);
      bK.textContent = '✎ 直す（' + (c.orig.length > 6 ? c.orig.slice(0, 6) + '…' : c.orig) + '）';
      bM.style.display = c.layer === 'メモ' ? 'none' : '';
      gos.classList.add('on');
    }
    else { clearTimeout(hideT); hideT = setTimeout(function(){ gos.classList.remove('on'); }, 600); }   /* スマホでボタンを押す間に選択が消えても間に合うように */
  });
  [bK, bM].forEach(function(b){ b.addEventListener('pointerdown', function(e){ e.preventDefault(); }); });   /* 押したときに選択を消さない */
  bK.addEventListener('click', function(){ if (cur) openFix(cur); });
  bM.addEventListener('click', function(){ if (cur) openMemo({dan: cur.dan, text: '「' + cur.orig + '」\n'}); });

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
      memoOp(body, m.id ? '保存しました' : (fPub.checked ? '公開しました' : '下書きに保存しました（自分にだけ見えます）')).then(function(ok){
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

  setBadge();
  refresh().then(function(){ flush(false); });
})();
