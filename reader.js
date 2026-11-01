/* 読み物ページの共通の動き（2026-11-01 夕 改訂）。build.py がすべての読み物ページに差し込む（reader.css と対）。
   1. 細い帯（書名と「段へ移動」）。切り替え欄のすぐ下に置き、スクロールで上端に来たらそのまま貼り付く（position:sticky）。
      2026-11-01 夜：前は画面の外から出し入れしていたが、帯の中の「段へ移動」（select）を動かすたびにブラウザがページ全体の配置をやり直し、
      要素の多いページ（選択集）で帯が出入りする瞬間に引っかかった。出し入れそのものをやめた
   2. 右下の「ページの先頭へ」ボタン（ないページに足す）
   3. 赤字（要確認）があるページで、題の下に説明の一行がなければ足す
   表示の切り替え欄はページの頭に置くだけ（動かさない）。 */
(function(){
  /* 切り分け用（2026-11-01 夜、一時的）：URL に ?dbg=… を付けると仕掛けを外して開ける。カンマで並べられる。
     none＝このスクリプトを動かさない／nocss＝reader.css を外す／nobar＝帯を作らない／nostick＝帯を貼り付けない／notop＝先頭へボタンを外す／notoc＝段の目次を外す／nosel＝帯に「段へ移動」を入れない／nolisten＝スクロール・リサイズの見張りをしない／nostyle＝段の見出しの余白の style を足さない／barhide＝帯を作るが表示しない */
  var dbg = ((location.search.match(/[?&]dbg=([a-z,]+)/) || [])[1] || '').split(',');
  var D = function(k){ return dbg.indexOf(k) >= 0; };
  if (D('nocss')) { var lk = document.querySelector('link[href*="reader.css"]'); if (lk) lk.disabled = true; }
  if (D('notoc')) { var tc = document.getElementById('tocd'); if (tc) tc.remove(); }
  if (D('none')) return;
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
  if (D('notop')) { if (top) top.remove(); top = document.createElement('a'); }
  else if (!top) {
    top = document.createElement('a');
    top.href = '#'; top.id = 'totop'; top.className = 'totop'; top.textContent = '↑';
    top.setAttribute('aria-label', 'ページの先頭へ戻る'); top.title = 'ページの先頭へ';
    document.body.appendChild(top);
    top.addEventListener('click', toTop);
  }

  /* 1. 上の帯 */
  var c = document.querySelector('.controls');
  if (!c || document.querySelector('.rbar') || D('nobar')) return;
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
  if (j && !D('nosel')) inner.appendChild(j);           /* 「段へ移動」は帯へ移す（選ぶと、その段へ。動きは各ページのまま） */
  bar.appendChild(inner);
  if (D('nostick')) bar.style.position = 'static';
  if (D('barhide')) bar.style.display = 'none';
  c.parentNode.insertBefore(bar, c.nextSibling);   /* 切り替え欄のすぐ下に置き、スクロールで上に来たら貼り付く（sticky） */

  /* 通して読むのときは「段へ移動」を隠す */
  var syncMode = function(){ bar.classList.toggle('all', root.getAttribute('data-mode') === 'all'); };
  new MutationObserver(syncMode).observe(root, {attributes: true, attributeFilter: ['data-mode']}); syncMode();

  /* 題の下（切り替え欄の終わり）を過ぎたら先頭へボタンを出す。境目は読み込みとリサイズのときだけ測る */
  var lim = 0;
  var measure = function(){ lim = c.getBoundingClientRect().bottom + scrollY; };
  measure();
  addEventListener('load', measure);
  var shown = null;
  var f = function(){
    var on = scrollY > lim;
    if (on !== shown) { shown = on; top.classList.toggle('on', on); }
  };
  if (!D('nolisten')) { addEventListener('scroll', f, {passive: true}); f(); }

  /* 段へ飛んだとき、見出しが帯に隠れないように */
  var st = document.createElement('style'), mt = -1;
  var setMargin = function(){ var h = bar.offsetHeight + 12; if (h !== mt) { mt = h; st.textContent = 'section.dan,section.tsu{scroll-margin-top:' + h + 'px}'; } };
  if (!D('nostyle')) { document.head.appendChild(st); setMargin(); }

  /* 画面の幅が変わったときだけ測り直す（2026-11-01 夜）。スマホのアドレスバーが出入りすると高さだけの resize が何度も来るので、
     そのたびに測り直したり style を書き換えたりしない（書き換えるとページ全体の計算がやり直しになり、大きなページ〈選択集〉で引っかかった） */
  var lastW = innerWidth;
  if (!D('nolisten')) addEventListener('resize', function(){ if (innerWidth === lastW) return; lastW = innerWidth; measure(); setMargin(); f(); }, {passive: true});
})();
