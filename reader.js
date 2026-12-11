/* 読み物ページの共通の動き（2026-11-01 夜 改訂）。build.py がすべての読み物ページに差し込む（reader.css と対）。
   1. 細い帯（書名・「段へ移動」・「表示」）。題の下に置き、スクロールで上端に来たらそのまま貼り付く（position:sticky）。
      表示の切り替え欄は帯の中にあり、「表示」を押すと帯の下に開く（2026-12-10）。
   2. 右下の「ページの先頭へ」ボタン（ないページに足す）。切り替え欄が画面の上へ抜けたら出す
   3. 赤字（要確認）があるページで、題の下に説明の一行がなければ足す

   2026-11-01 夜の教訓（選択集がスマホでカクついた件。編者の実機で ?dbg= の切り分けをして確かめた）：
   - スクロールやリサイズの見張り（addEventListener('scroll'/'resize')）を置かない。見張りの中で scrollY や大きさを読むと、
     スマホのアドレスバーの出入りなどで配置が未計算のとき、ブラウザがその場でページ全体の配置を計算し直す。
     要素の多いページ（選択集は約3万8千）では、そのたびに引っかかった（ページの上の方＝アドレスバーが動く所で起きた）。
     見張りを外した版だけカクつきが消えた。
   - 出す・隠すの判断は IntersectionObserver、帯の高さは ResizeObserver に任せる（どちらもブラウザが配置を計算し終えた後に知らせてくる）。
   - 帯を画面の外から出し入れする形もやめた（帯の中の select が、出し入れのたびにページ全体の配置のやり直しを起こした）。 */
(function(){
  /* 4. メモ欄と編者モード（2026-11-02）
     - 読む人：/api/memo からこのページの公開済みのメモを受け取り、段のメモ欄に出す。
       このページのメモを受け口で扱っていない（known が false）ときと、つながらないときは、ページに組み込んだメモのまま。
     - 編者：このブラウザに編者の印（localStorage の arcEditor。arcnote.org/edit で付く）があれば editor.js を読み込む。
       editor.js が下書きを含めて描き直し、直す・消す・公開のボタンを付ける。印は秘密ではない（書けるかは受け口が決める）。
     - 前の確認モード（#arcreview=合言葉）は 2026-11-02 にやめた。合言葉が残っていれば消す。 */
  var memo = (function(){
    var page = location.pathname.replace(/^\/+|\/+$/g, '').replace(/\.html$/, '').replace(/\//g, '-') || 'index';
    var SECS = 'section.dan[id],section.tsu[id]';
    var esc = function(s){ return String(s).replace(/[&<>"]/g, function(c){ return {'&':'&amp;','<':'&lt;','>':'&gt;','"':'&quot;'}[c]; }); };
    /* メモの本文を HTML にする。http:// か https:// で始まる URL だけを a 要素にし、ほかは esc した文字のまま出す（改行は <br>）。
       URL は ASCII の字が続くあいだ。空白・和文の字や約物（「」（）、。など）・<>"' の手前で切る。
       終わりの . , ; : ! ? と、対の開きがない ) ] は URL に入れない。 */
    var URLRE = /https?:\/\/[A-Za-z0-9\-._~:\/?#\[\]@!$&()*+,;=%]+/gi;
    var linkify = function(s){
      s = String(s);
      var out = '', last = 0, m, u, c;
      URLRE.lastIndex = 0;
      while ((m = URLRE.exec(s))) {
        u = m[0];
        for (;;) {
          c = u.charAt(u.length - 1);
          if ('.,;:!?'.indexOf(c) >= 0 ||
              (c === ')' && u.split('(').length <= u.split(')').length - 1) ||
              (c === ']' && u.split('[').length <= u.split(']').length - 1)) u = u.slice(0, -1);
          else break;
        }
        if (!/^https?:\/\/[^\/?#]/i.test(u)) continue;
        out += esc(s.slice(last, m.index)) + '<a href="' + esc(u) + '" rel="noopener">' + esc(u) + '</a>';
        last = m.index + u.length;
        URLRE.lastIndex = last;
      }
      return (out + esc(s.slice(last))).replace(/\n/g, '<br>');
    };
    var day = function(iso){ try { return new Date(iso).toLocaleDateString('sv-SE', {timeZone: 'Asia/Tokyo'}); } catch (e) { return String(iso).slice(0, 10); } };
    function lcOf(sec, make){
      var lc = sec.querySelector('.layer.Lc');
      if (lc || !make) return lc;
      lc = document.createElement('div');
      lc.className = 'layer Lc';
      lc.innerHTML = '<div class="lab">メモ（編者個人の理解）</div>';
      var foot = sec.querySelector(':scope > .foot');
      sec.insertBefore(lc, foot || null);
      return lc;
    }
    function render(list, editable){
      var by = {};
      (list || []).forEach(function(m){ (by[m.dan] = by[m.dan] || []).push(m); });
      document.querySelectorAll(SECS).forEach(function(sec){
        var ms = by[sec.id] || [], lc = lcOf(sec, editable || ms.length);
        if (!lc) return;
        Array.prototype.slice.call(lc.children).forEach(function(x){ if (!x.classList.contains('lab')) x.remove(); });
        var h = '';
        if (!ms.length) h = '<p class="com empty">まだありません。</p>';
        ms.forEach(function(m){
          var ed = m.updated && day(m.updated) !== day(m.created) ? '（直し ' + day(m.updated) + '）' : '';
          h += '<div class="memo' + (m.pub === false ? ' draft' : '') + '" data-id="' + esc(m.id) + '"><p class="com">' +
               (m.pub === false ? '<span class="mz-draft">下書き・自分にだけ見えます</span>' : '') +
               linkify(m.text) + '<br><span class="src">— 編者　' + day(m.created) + ed + '</span></p>';
          if (editable) {
            h += '<div class="mz-tools"><button type="button" data-mz="edit" data-id="' + esc(m.id) + '">直す</button>' +
                 (m.pub === false ? '<button type="button" data-mz="pub" data-id="' + esc(m.id) + '">公開する</button>'
                                  : '<button type="button" data-mz="unpub" data-id="' + esc(m.id) + '">下書きに戻す</button>') +
                 '<button type="button" class="warn" data-mz="del" data-id="' + esc(m.id) + '">消す</button></div>';
          }
          h += '</div>';
        });
        if (editable) h += '<div class="mz-tools mz-add"><button type="button" data-mz="add">＋ メモを書く</button></div>';
        lc.insertAdjacentHTML('beforeend', h);
      });
    }
    function loadPublic(){
      if (!document.querySelector(SECS)) return;
      fetch('/api/memo?page=' + encodeURIComponent(page)).then(function(r){ return r.ok ? r.json() : null; }).then(function(j){
        if (j && j.ok && j.known) render(j.memos, false);
      }).catch(function(){});
    }
    return {page: page, render: render, loadPublic: loadPublic, linkify: linkify};
  })();
  window.arcMemo = memo;
  try {
    if (/(?:^#|&)arcreview=/.test(location.hash)) history.replaceState(null, '', location.pathname + location.search);
    localStorage.removeItem('arcReview');
  } catch (e) {}
  /* 2026-12-12 校閲と✓：編者がすべての確認を済ませた段にだけ、見出しの横に小さな✓（claude/検証段階.md）。
     build.py が <meta name="arc-ks" content='{"段の目印":"日付"}'> を置いたページだけ。全段✓なら題の横にも。 */
  (function(){
    var m = document.querySelector('meta[name="arc-ks"]');
    if (!m) return;
    var ks = {};
    try { ks = JSON.parse(m.getAttribute('content')); } catch (e) { return; }
    var mk = function(d, big){
      var a = document.createElement('a');
      a.className = 'kscheck' + (big ? ' big' : ''); a.href = '/hanrei#h-kousetsu'; a.textContent = '✓';
      var t = '編者校閲済み' + (d ? '（' + d + '）' : '');
      a.title = t; a.setAttribute('aria-label', t);
      return a;
    };
    var put = function(){
      Object.keys(ks).forEach(function(id){
        var sec = document.getElementById(id);
        var h = sec && sec.querySelector('.dh h2');
        if (h && !h.querySelector('.kscheck')) h.appendChild(mk(ks[id]));
      });
    };
    put();
    if (m.getAttribute('data-all') === '1') {
      var h1 = document.querySelector('h1');
      if (h1 && !h1.querySelector('.kscheck')) { var sub = h1.querySelector('.sub'); h1.insertBefore(mk('', true), sub); }
    }
    var box = document.getElementById('dans');
    if (box && 'MutationObserver' in window) new MutationObserver(put).observe(box, {childList: true});
  })();

  /* 2026-12-12 ご報告をいただき確認中の段：見出しの下に赤字の一行（build.py が <meta name="arc-rp"> を置く。data の段の kakunin） */
  (function(){
    var m = document.querySelector('meta[name="arc-rp"]');
    if (!m) return;
    var rp = {};
    try { rp = JSON.parse(m.getAttribute('content')); } catch (e) { return; }
    var put = function(){
      Object.keys(rp).forEach(function(id){
        var sec = document.getElementById(id), dh = sec && sec.querySelector('.dh');
        if (!dh || sec.querySelector('.rpnote')) return;
        var p = document.createElement('p');
        p.className = 'rpnote';
        p.innerHTML = 'この段はご報告をいただき、確認しています。<a href="/hanrei#h-aka">赤字について</a>';
        dh.parentNode.insertBefore(p, dh.nextSibling);
      });
    };
    put();
    var box = document.getElementById('dans');
    if (box && 'MutationObserver' in window) new MutationObserver(put).observe(box, {childList: true});
  })();

  var isEditor = false;
  try { isEditor = !!localStorage.getItem('arcEditor'); } catch (e) {}
  if (isEditor && document.querySelector('section.dan[id],section.tsu[id]')) {
    var rs = document.createElement('script');
    rs.src = '/editor.js?t=' + Math.floor(Date.now() / 36e5);
    rs.onerror = memo.loadPublic;
    document.head.appendChild(rs);
  } else {
    memo.loadPublic();
  }

  var reduce = function(){ return matchMedia('(prefers-reduced-motion: reduce)').matches; };
  var toTop = function(e){ if (e) e.preventDefault(); scrollTo({top:0, behavior: reduce() ? 'auto' : 'smooth'}); };
  var root = document.getElementById('root') || document.body;

  /* 3. 赤字の一行 */
  var head = document.querySelector('header.sutra');
  if (head && !head.querySelector('.legend')) {
    var n = document.querySelectorAll('.dans li.kcn').length || document.querySelectorAll('.dans .qk').length;
    if (n) {
      var lg = document.createElement('p');
      lg.className = 'legend';
      lg.innerHTML = '<span class="dq">赤字</span>は要確認（読みに自信がない所・編者の判断で読んだ所など）。このページでは ' + n + ' か所。';
      head.appendChild(lg);
    }
  }

  /* 2. ページの先頭へ */
  var top = document.getElementById('totop');
  if (!top) {
    top = document.createElement('a');
    top.href = '#'; top.id = 'totop'; top.className = 'totop'; top.textContent = '↑';
    top.setAttribute('aria-label', 'ページの先頭へ戻る'); top.title = 'ページの先頭へ';
    document.body.appendChild(top);
    top.addEventListener('click', toTop);
  }

  var c = document.querySelector('.controls');

  /* 切り替え欄（なければ題）が画面の上へ抜けたら、先頭へボタンを出す。
     ページの頭から切り替え欄の下の端までを覆う透明の目印（.rmark）を置き、それが画面から外れたら出す
     （切り替え欄そのものを見ると、段へ移動などで一気に飛んだとき、見え隠れの変化がなく知らせが来ないため）。
     目印の高さは、題や切り替え欄の大きさが変わったとき（ResizeObserver＝配置の計算が済んだ後）にだけ測り直す */
  var mark = c || document.querySelector('h1');
  if (mark && 'IntersectionObserver' in window) {
    var rm = document.createElement('div');
    rm.className = 'rmark'; rm.setAttribute('aria-hidden', 'true');
    rm.style.cssText = 'position:absolute;top:0;left:0;width:1px;pointer-events:none;visibility:hidden';
    document.body.appendChild(rm);
    var fit = function(){ rm.style.height = Math.max(1, Math.round(mark.getBoundingClientRect().bottom + scrollY)) + 'px'; };
    fit();
    if ('ResizeObserver' in window) {
      var ro = new ResizeObserver(fit);
      ro.observe(mark); if (head) ro.observe(head);
    }
    new IntersectionObserver(function(es){
      top.classList.toggle('on', !es[es.length - 1].isIntersecting);
    }).observe(rm);
  } else {
    top.classList.add('on');
  }

  /* 1. 帯 */
  if (!c || document.querySelector('.rbar')) return;
  var main = c.getAttribute('data-title') || '', sub = '';
  var h1 = document.querySelector('header.sutra h1') || document.querySelector('h1');
  if (!main && h1) {
    var k = h1.cloneNode(true), s = k.querySelector('.sub');
    if (s) { sub = s.textContent.trim(); s.remove(); }
    k.querySelectorAll('.badge').forEach(function(x){ x.remove(); });
    main = k.textContent.trim();
  }
  var bar = document.createElement('div');
  bar.className = 'rbar'; bar.setAttribute('role', 'navigation'); bar.setAttribute('aria-label', 'この書物の中の移動');
  var inner = document.createElement('div'); inner.className = 'in';
  var t = document.createElement('button');
  t.type = 'button'; t.className = 't'; t.setAttribute('aria-label', 'ページの頭へ（' + main + '）');
  t.textContent = main;
  if (sub) { var sm = document.createElement('small'); sm.textContent = sub; t.appendChild(sm); }
  t.addEventListener('click', function(){ toTop(); });
  inner.appendChild(t);
  var j = document.getElementById('jump');
  if (j) inner.appendChild(j);           /* 「段へ移動」は帯へ移す（選ぶと、その段へ。動きは各ページのまま） */
  /* 2026-12-10 表示の切り替え欄を帯の中へ（編者：本文までを近く。スクロールした先でも切り替えられるように）。
     帯に「表示」のボタンを置き、押すと切り替え欄が帯のすぐ下に重なって開く（position:absolute。開閉でページの配置は動かない）。
     押したときだけ動く。スクロールの見張りは置かない。JS が動かないときは、切り替え欄はページの頭に出たまま。 */
  var vb = document.createElement('button');
  vb.type = 'button'; vb.className = 'vb'; vb.textContent = '表示'; vb.setAttribute('aria-expanded', 'false');
  inner.appendChild(vb);
  bar.appendChild(inner);
  var sent = document.createElement('div'); sent.className = 'rsent'; sent.setAttribute('aria-hidden', 'true');
  c.parentNode.insertBefore(sent, c);
  c.parentNode.insertBefore(bar, c);
  bar.appendChild(c);
  mark = sent;                           /* 先頭へボタンの目印は、切り替え欄のあった場所に */
  if (!c.id) c.id = 'rview';
  vb.setAttribute('aria-controls', c.id);
  var setOpen = function(o){ bar.classList.toggle('open', o); vb.setAttribute('aria-expanded', o ? 'true' : 'false'); };
  vb.addEventListener('click', function(){ setOpen(!bar.classList.contains('open')); });
  document.addEventListener('click', function(ev){ if (bar.classList.contains('open') && !bar.contains(ev.target)) setOpen(false); });
  document.addEventListener('keydown', function(ev){ if (ev.key === 'Escape' && bar.classList.contains('open')) { setOpen(false); vb.focus(); } });
  /* 隠している層があることを、帯のすぐ下に一行で知らせる（表示の切り替えのたびに書き換える） */
  var hint = document.createElement('p'); hint.className = 'vhint'; hint.hidden = true;
  bar.parentNode.insertBefore(hint, bar.nextSibling);
  window.arcViewHint = function(){
    var all = root.getAttribute('data-mode') === 'all', off = [];
    [].forEach.call(c.querySelectorAll('label.chk'), function(l){
      var b = l.querySelector('input[type="checkbox"]');
      if (!b || b.checked || (all && l.classList.contains('only-dan'))) return;
      off.push(l.textContent.replace(/\s+/g, ''));
    });
    hint.hidden = !off.length;
    hint.textContent = off.length ? '隠している層：' + off.join('・') + '（帯の「表示」で出せます）' : '';
  };
  c.addEventListener('change', window.arcViewHint);
  window.arcViewHint();

  /* 通して読むのときは「段へ移動」を隠す */
  var syncMode = function(){ bar.classList.toggle('all', root.getAttribute('data-mode') === 'all'); window.arcViewHint(); };
  new MutationObserver(syncMode).observe(root, {attributes: true, attributeFilter: ['data-mode']}); syncMode();

  /* 段へ飛んだとき、見出しが帯に隠れないように（帯の高さが変わったときだけ書き換える） */
  var st = document.createElement('style'), mt = -1;
  document.head.appendChild(st);
  var setMargin = function(h){ h = Math.round(h) + 12; if (h !== mt) { mt = h; st.textContent = 'section.dan,section.tsu{scroll-margin-top:' + h + 'px}'; } };
  if ('ResizeObserver' in window) {
    new ResizeObserver(function(es){ var e = es[es.length - 1]; var b = e.borderBoxSize && e.borderBoxSize[0]; setMargin(b ? b.blockSize : e.target.offsetHeight); }).observe(bar);
  }
  setMargin(bar.offsetHeight);           /* はじめに一度（# 付きで開いたときの位置合わせに間に合うように） */
})();

/* 2026-12-07 表示の切り替え（ルビ・本文・異同・書き下し・現代仮名・注・メモなど）を、ほかのページでも引き継ぐ。
   このブラウザの中（localStorage の arcView）にだけ覚える。外へは送らない。欄の名前（「ルビ」「注」など）で覚えるので、
   同じ名前の欄のあるページでは同じ状態で開く。「段ごと／通して読む」は引き継がない（重いページで通読が勝手に開かないように）。
   各ページのひな形が自分で覚えている状態（arc-amida など）より、こちらを後から当てる。 */
(function(){
  var c = document.querySelector('.controls');
  if (!c) return;
  var KEY = 'arcView', st = {};
  try { st = JSON.parse(localStorage.getItem(KEY) || '{}') || {}; } catch (e) { st = {}; }
  var name = function(b){ return (b.parentNode && b.parentNode.textContent || '').replace(/\s+/g, ''); };
  /* 2026-12-10 はじめて開いたときは、本文・書き下し（現代仮名）・ルビを出し、下の層は隠しておく（編者）。
     読む人が一度でも切り替えた欄は、その選びのほうを使う。 */
  var OFF = {'異同': 1, '書き下しの比較': 1, '注': 1, 'メモ': 1, '欄番号': 1};
  var boxes = [].slice.call(c.querySelectorAll('label.chk input[type="checkbox"]'));
  boxes.forEach(function(b){
    var n = name(b);
    if (!n) return;
    var want = Object.prototype.hasOwnProperty.call(st, n) ? !!st[n] : !OFF[n];
    if (b.checked !== want) b.click();
  });
  if (window.arcViewHint) window.arcViewHint();
  /* 層を隠すと段の位置が上へずれるので、# 付きで開いたときはその段へ合わせ直す */
  try {
    var hid = decodeURIComponent(location.hash.slice(1)), tg = hid && document.getElementById(hid);
    if (tg) tg.scrollIntoView();
  } catch (e) {}
  c.addEventListener('change', function(ev){
    var b = ev.target;
    if (!b || b.type !== 'checkbox') return;
    var n = name(b);
    if (!n) return;
    st[n] = b.checked;
    try { localStorage.setItem(KEY, JSON.stringify(st)); } catch (e) {}
  });
})();

/* 2026-12-07 巻の切り替え（帯）と「続きから読む」の記録。
   - build.py が巻のページに置いた select.volsel を、帯の書名の右へ移す。選ぶとその巻へ。
   - 読み物のページを開いたら、そのページ（と開いたときの段の #）をこのブラウザの中（localStorage の arcRecent）に5件まで覚える。
     トップの一番上の「続きから読む」がこれを出す。外へは送らない。スクロールの見張りは置かない。 */
(function(){
  var inn = document.querySelector('.rbar .in'), sel = document.querySelector('select.volsel');
  if (inn && sel) {
    var t = inn.querySelector('.t');
    inn.insertBefore(sel, t ? t.nextSibling : inn.firstChild);
    sel.hidden = false;
    inn.parentNode.classList.add('hasvol');
    sel.addEventListener('change', function(){ if (sel.value) location.href = sel.value; });
  }
  if (!document.querySelector('.controls')) return;
  var h = document.querySelector('h1');
  if (!h) return;
  var c = h.cloneNode(true);
  [].forEach.call(c.querySelectorAll('.badge'), function(x){ x.parentNode.removeChild(x); });
  var sub = c.querySelector('.sub'), st = sub ? sub.textContent.replace(/\s+/g, ' ').trim() : '';
  if (sub) sub.parentNode.removeChild(sub);
  var title = (document.title.split('｜')[0] || '').replace(/\s+$/, '') || (c.textContent.replace(/\s+/g, ' ').trim() + (st ? '\u3000' + st : ''));  /* ページの題（書名　巻）を使う */
  var KEY = 'arcRecent';
  var curH = '', curD = '';
  var save = function(){
    var L = [];
    try { L = JSON.parse(localStorage.getItem(KEY) || '[]') || []; } catch (e) { L = []; }
    var k = location.pathname.replace(/\.html$/, '');
    L = L.filter(function(x){ return x && typeof x.u === 'string' && x.u.replace(/\.html$/, '') !== k; });
    L.unshift({u: location.pathname, h: curH || location.hash || '', t: title, d: curD});
    try { localStorage.setItem(KEY, JSON.stringify(L.slice(0, 5))); } catch (e) {}
  };
  save();
  addEventListener('hashchange', function(){ curH = ''; curD = ''; save(); });
  /* 2026-12-10 読んでいる段を覚える（「続きから読む」がその段へ戻る）。画面の上寄りの帯に入った段を、
     IntersectionObserver が知らせてくる（配置の計算が済んだ後。スクロールの見張りは置かない）。書き込みは少し待ってまとめる。 */
  if ('IntersectionObserver' in window) {
    var tm = 0;
    var io = new IntersectionObserver(function(es){
      var hit = null;
      es.forEach(function(e){ if (e.isIntersecting) hit = e.target; });
      if (!hit) return;
      var no = hit.querySelector('.dh .no');
      curH = '#' + hit.id; curD = no ? no.textContent.replace(/\s+/g, '').slice(0, 12) : '';
      clearTimeout(tm); tm = setTimeout(save, 800);
    }, {rootMargin: '-12% 0px -70% 0px'});
    /* 段を描き直すページ（表示を切り替えると段を作り直すひな形）があるので、段の入れ物を見張って、新しい段も見る */
    var watch = function(){ [].forEach.call(document.querySelectorAll('section.dan[id],section.tsu[id]'), function(x){ if (!x.arcIO) { x.arcIO = 1; io.observe(x); } }); };
    watch();
    var box = document.getElementById('dans');
    if (box && 'MutationObserver' in window) new MutationObserver(watch).observe(box, {childList: true});
  }
})();
