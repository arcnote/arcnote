/* 読み物ページの共通の動き（2026-11-01 夜 改訂）。build.py がすべての読み物ページに差し込む（reader.css と対）。
   1. 細い帯（書名と「段へ移動」）。切り替え欄のすぐ下に置き、スクロールで上端に来たらそのまま貼り付く（position:sticky）。
   2. 右下の「ページの先頭へ」ボタン（ないページに足す）。切り替え欄が画面の上へ抜けたら出す
   3. 赤字（要確認）があるページで、題の下に説明の一行がなければ足す
   表示の切り替え欄はページの頭に置くだけ（動かさない）。

   2026-11-01 夜の教訓（選択集がスマホでカクついた件。慈海さんの実機で ?dbg= の切り分けをして確かめた）：
   - スクロールやリサイズの見張り（addEventListener('scroll'/'resize')）を置かない。見張りの中で scrollY や大きさを読むと、
     スマホのアドレスバーの出入りなどで配置が未計算のとき、ブラウザがその場でページ全体の配置を計算し直す。
     要素の多いページ（選択集は約3万8千）では、そのたびに引っかかった（ページの上の方＝アドレスバーが動く所で起きた）。
     見張りを外した版だけカクつきが消えた。
   - 出す・隠すの判断は IntersectionObserver、帯の高さは ResizeObserver に任せる（どちらもブラウザが配置を計算し終えた後に知らせてくる）。
   - 帯を画面の外から出し入れする形もやめた（帯の中の select が、出し入れのたびにページ全体の配置のやり直しを起こした）。 */
(function(){
  /* 原因調べ（2026-11-01 夜、一時的）：URL に ?dbg=shift を付けたときだけ、画面のずれ（layout shift）と、
     そのときのフォントの読み込み・画面の大きさの変化を、右上の小さな欄に書き出す。普段は何もしない */
  if (/[?&]dbg=shift/.test(location.search) && 'PerformanceObserver' in window) {
    var box = document.createElement('div');
    box.style.cssText = 'position:fixed;right:4px;top:4px;z-index:99;max-width:70vw;max-height:45vh;overflow:auto;background:rgba(255,255,240,.95);color:#000;border:1px solid #c00;font:10px/1.35 monospace;padding:4px 6px;white-space:pre-wrap;pointer-events:auto';
    var lines = [], t0 = performance.now();
    var put = function(x){ lines.unshift(((performance.now() - t0) / 1000).toFixed(1) + 's ' + x); if (lines.length > 40) lines.pop(); box.textContent = lines.join('\n'); };
    var desc = function(n){ if (!n) return '?'; if (n.nodeType === 3) n = n.parentElement; if (!n || !n.tagName) return '?';
      var d = n.tagName.toLowerCase() + (n.id ? '#' + n.id : '') + (n.className && typeof n.className === 'string' ? '.' + n.className.trim().split(/\s+/).join('.') : '');
      var p = n.closest && n.closest('section'); if (p && p.id) d += ' in #' + p.id;
      return d + ' 「' + (n.textContent || '').trim().slice(0, 8) + '」'; };
    var start = function(){ document.body.appendChild(box); put('dbg=shift 開始 y=' + Math.round(scrollY) + ' h=' + innerHeight); };
    if (document.body) start(); else addEventListener('DOMContentLoaded', start);
    try {
      new PerformanceObserver(function(l){ l.getEntries().forEach(function(e){
        var src = (e.sources || []).slice(0, 3).map(function(s){ return desc(s.node) + ' dy=' + Math.round(s.currentRect.y - s.previousRect.y) + ' dh=' + Math.round(s.currentRect.height - s.previousRect.height); }).join(' / ');
        put('ずれ ' + e.value.toFixed(4) + (e.hadRecentInput ? '(操作直後)' : '') + ' y=' + Math.round(scrollY) + ' ' + src);
      }); }).observe({type: 'layout-shift', buffered: true});
    } catch (_) { put('layout-shift を測れないブラウザ'); }
    if (document.fonts) { document.fonts.addEventListener('loadingdone', function(e){ put('フォント読込 ' + e.fontfaces.length + '件'); }); }
    if (window.visualViewport) { var vh = innerHeight; visualViewport.addEventListener('resize', function(){ if (innerHeight !== vh) { put('画面の高さ ' + vh + '→' + innerHeight); vh = innerHeight; } }); }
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
  bar.appendChild(inner);
  c.parentNode.insertBefore(bar, c.nextSibling);

  /* 通して読むのときは「段へ移動」を隠す */
  var syncMode = function(){ bar.classList.toggle('all', root.getAttribute('data-mode') === 'all'); };
  new MutationObserver(syncMode).observe(root, {attributes: true, attributeFilter: ['data-mode']}); syncMode();

  /* 段へ飛んだとき、見出しが帯に隠れないように（帯の高さが変わったときだけ書き換える） */
  var st = document.createElement('style'), mt = -1;
  document.head.appendChild(st);
  var setMargin = function(h){ h = Math.round(h) + 12; if (h !== mt) { mt = h; st.textContent = 'section.dan,section.tsu{scroll-margin-top:' + h + 'px}'; } };
  if ('ResizeObserver' in window) {
    new ResizeObserver(function(es){ var e = es[es.length - 1]; var b = e.borderBoxSize && e.borderBoxSize[0]; setMargin(b ? b.blockSize : e.target.offsetHeight); }).observe(bar);
  } else {
    setMargin(bar.offsetHeight);
  }
})();
