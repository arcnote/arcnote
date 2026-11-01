/* 読み物ページの共通の動き（2026-11-01）。build.py がすべての読み物ページに差し込む（reader.css と対）。
   1. 表示の切り替え欄（.controls）：題の下を過ぎたら浮かせ、下へスクロールで隠れ、上へスクロールで出る（三部経の動きにそろえた）
   2. 浮いている間、欄の上に小さく書名を出す。押すとページの頭へ
   3. 右下の「ページの先頭へ」ボタン（ないページに足す）
   4. 赤字（要確認）があるページで、題の下に説明の一行がなければ足す */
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

  /* 2. 小さな書名 */
  var title = c.getAttribute('data-title'), main = '', sub = '', b;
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

  /* 1. 隠れ方 */
  var last = scrollY, acc = 0;
  function f(){
    var y = scrollY, d = y - last; last = y;
    var lim = head ? head.offsetTop + head.offsetHeight + c.offsetHeight : 300;
    if (y < lim || (c.contains(document.activeElement) && document.activeElement !== b)) {
      c.classList.remove('ctl-hide'); c.classList.toggle('ctl-float', y >= lim); acc = 0; return;
    }
    c.classList.add('ctl-float');
    acc = (Math.sign(d) === Math.sign(acc)) ? acc + d : d;
    if (acc > 24) c.classList.add('ctl-hide'); else if (acc < -24) c.classList.remove('ctl-hide');
  }
  addEventListener('scroll', f, {passive: true}); f();
})();
