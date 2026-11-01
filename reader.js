/* 読み物ページの共通の動き（2026-11-01）。build.py がすべての読み物ページに差し込む（reader.css と対）。
   1. 表示の切り替え欄（.controls）：題の下を過ぎたら浮かせ、下へスクロールで隠れ、上へスクロールで出る（三部経の動きにそろえた）
   2. 浮いている間、欄の上に小さく書名を出す。押すとページの頭へ
   3. 右下の「ページの先頭へ」ボタン（ないページに足す）
   4. 赤字（要確認）があるページで、題の下に説明の一行がなければ足す
   5. 層の表示を切り替えたとき、読んでいた所が画面の中でずれないように戻す
   2026-11-01 夕：浮く／沈むの境目で欄が揺れた（書名の行で欄の高さが変わり、本文が押されて境目をまたぎ直していた）。
   書名は欄の高さを変えない置き方にし（reader.css）、境目はページを開いたときに一度だけ測って固定する。 */
(function(){
  var reduce = function(){ return matchMedia('(prefers-reduced-motion: reduce)').matches; };
  var toTop = function(e){ if (e) e.preventDefault(); scrollTo({top:0, behavior: reduce() ? 'auto' : 'smooth'}); };

  /* 4. 赤字の一行 */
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

  /* 3. ページの先頭へ */
  if (!document.getElementById('totop')) {
    var t = document.createElement('a');
    t.href = '#'; t.id = 'totop'; t.className = 'totop'; t.textContent = '↑';
    t.setAttribute('aria-label', 'ページの先頭へ戻る'); t.title = 'ページの先頭へ';
    document.body.appendChild(t);
    var g = function(){ t.classList.toggle('on', scrollY > 600); };
    addEventListener('scroll', g, {passive: true}); g();
    t.addEventListener('click', toTop);
  }

  var c = document.querySelector('.controls');
  if (!c || c.getAttribute('data-reader')) return;
  c.setAttribute('data-reader', '1');

  /* 2. 小さな書名（欄の上の余白に重ねる。欄の高さは変えない） */
  var title = c.getAttribute('data-title'), main = '', sub = '', b = null;
  var h1 = document.querySelector('header.sutra h1') || document.querySelector('h1');
  if (title) main = title;
  else if (h1) {
    var k = h1.cloneNode(true), s = k.querySelector('.sub');
    if (s) { sub = s.textContent.trim(); s.remove(); }
    k.querySelectorAll('.badge').forEach(function(x){ x.remove(); });
    main = k.textContent.trim();
  }
  if (main) {
    b = document.createElement('button');
    b.type = 'button'; b.className = 'ctl-title'; b.setAttribute('aria-label', 'ページの頭へ（' + main + '）');
    b.textContent = main;
    if (sub) { var sm = document.createElement('small'); sm.textContent = sub; b.appendChild(sm); }
    b.addEventListener('click', function(){ toTop(); });
    c.insertBefore(b, c.firstChild);
  }

  /* 1. 隠れ方。境目（欄が本来の位置を離れる所）は、欄の手前に置いた目印の位置で決める */
  var mark = document.createElement('div');
  mark.setAttribute('aria-hidden', 'true');
  mark.style.cssText = 'height:0;margin:0;padding:0';
  c.parentNode.insertBefore(mark, c);
  var lim = 0;
  var measure = function(){ lim = mark.getBoundingClientRect().top + scrollY + c.offsetHeight; };
  measure();
  addEventListener('resize', measure, {passive: true});
  addEventListener('load', measure);
  var last = scrollY, acc = 0;
  function f(){
    var y = scrollY, d = y - last; last = y;
    if (y < lim) { c.classList.remove('ctl-hide', 'ctl-float'); acc = 0; return; }
    c.classList.add('ctl-float');
    if (c.contains(document.activeElement) && document.activeElement !== b) { c.classList.remove('ctl-hide'); acc = 0; return; }
    acc = (Math.sign(d) === Math.sign(acc)) ? acc + d : d;
    if (acc > 24) c.classList.add('ctl-hide'); else if (acc < -24) c.classList.remove('ctl-hide');
  }
  addEventListener('scroll', f, {passive: true}); f();

  /* 5. 層を切り替えたら、読んでいた所を元の高さに戻す（上の方の層が消えて本文がずれるのを防ぐ） */
  var pick = function(){
    var bar = c.classList.contains('ctl-hide') ? 0 : Math.max(0, c.getBoundingClientRect().bottom);
    var list = document.querySelectorAll('.dans .layer, .dans .dh, .all .layer > div > p, .all h4');
    for (var i = 0; i < list.length; i++) {
      var r = list[i].getBoundingClientRect();
      if (r.height && r.bottom > bar + 4) return {el: list[i], top: r.top, sec: list[i].closest('section'), stop: list[i].closest('section') ? list[i].closest('section').getBoundingClientRect().top : 0};
    }
    return null;
  };
  c.addEventListener('change', function(){
    if (scrollY < lim) return;
    var a = pick();
    if (!a) return;
    requestAnimationFrame(function(){ requestAnimationFrame(function(){
      var d = 0;
      if (a.el.getClientRects().length) d = a.el.getBoundingClientRect().top - a.top;
      else if (a.sec && a.sec.getClientRects().length) d = a.sec.getBoundingClientRect().top - a.stop;
      if (Math.abs(d) > 1) { scrollBy({top: d, behavior: 'instant'}); last = scrollY; }
    }); });
  }, true);
})();
