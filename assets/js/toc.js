/* What we do: the theory of change lights up under the pointer, or a tap. Impact: stories filter by the country result they contribute to. Without this file everything shows. */
(function () {
  function all(s, el) { return Array.prototype.slice.call((el || document).querySelectorAll(s)); }

  all('[data-toc]').forEach(function (box) {
    box.classList.add('live');

    // pointing at a line lights its pathway; pointing at a step also shows one sentence of detail under it.
    // Two drawings of the map, wide and tall (phones), of which one shows; both are kept in the same state
    var map = box.querySelector('.routes'), card = box.querySelector('.tcard'), routes = all('.route', map), nodes = all('.rnode', map), steps = all('.step', map), at = null, timer;
    function feeds(g) { return g.getAttribute('data-feeds').trim().split(/\s+/).map(Number); }
    function light(on, results) {   // the pathways and results to light, or nothing for the whole map
      box.classList.toggle('picked', !!on);
      routes.forEach(function (g) { g.classList.toggle('on', !!on && on.indexOf(+g.getAttribute('data-route')) > -1); });
      nodes.forEach(function (g) { g.classList.toggle('on', !!on && results.indexOf(+g.getAttribute('data-result')) > -1); });
    }
    function branches(res) { all('.br', map).forEach(function (g) { g.classList.toggle('off', !!res && g.getAttribute('data-to') !== res); }); }
    function lightRoute(n) { branches(null); light([n], nodes.map(function (g) { return feeds(g).indexOf(n) > -1 ? +g.getAttribute('data-result') : 0; })); }
    function mark(g) {
      if (at) { at.classList.remove('at'); at.removeAttribute('aria-describedby'); }
      at = g; if (g) { g.classList.add('at'); g.setAttribute('aria-describedby', card.id); }
    }
    function close() { clearTimeout(timer); mark(null); card.hidden = true; branches(null); light(null); }
    function later() { clearTimeout(timer); timer = setTimeout(close, 120); }
    function show(g) {
      clearTimeout(timer);
      if (g === at) return;
      var res = g.getAttribute('data-result'), key = (g.getAttribute('data-step') || '').split('-').map(Number), src;
      if (res) { branches(res); light(feeds(g), [+res]); src = box.querySelector('.rpanel [data-result="' + res + '"]'); }
      else { lightRoute(key[0]); src = all('#rp-' + key[0] + ' .chain>li', box)[key[1] - 1]; }
      mark(g);
      card.hidden = true; card.textContent = src.querySelector('p').textContent; card.style.left = card.style.top = '0'; card.hidden = false;
      // centred under the step's own label, or over its icon if there is no room below; kept inside the map's width
      var b = card.offsetParent.getBoundingClientRect(), icon = g.querySelector('circle').getBoundingClientRect(), label = all('text', g).pop().getBoundingClientRect(), w = card.offsetWidth, h = card.offsetHeight;
      var mid = icon.left + icon.width / 2 - b.left, x = Math.max(0, Math.min(mid - w / 2, b.width - w)), up = label.bottom + 20 + h > innerHeight && icon.top - 20 - h > 90;
      card.classList.toggle('up', up);
      card.style.setProperty('--ox', (mid - x) + 'px'); card.style.left = x + 'px';
      card.style.top = (up ? icon.top - b.top - h - 12 : label.bottom - b.top + 9) + 'px';
    }
    function mouse(e) { return e.pointerType === 'mouse' || e.pointerType === 'pen'; }
    routes.forEach(function (g) {
      var n = +g.getAttribute('data-route');
      g.addEventListener('click', function (e) { if (!e.target.closest('.step')) { clearTimeout(timer); mark(null); card.hidden = true; lightRoute(n); } });
      g.addEventListener('pointerover', function (e) {
        if (!mouse(e) || e.target.closest('.step')) return;
        clearTimeout(timer); mark(null); card.hidden = true; lightRoute(n);
      });
      g.addEventListener('pointerleave', function (e) { if (mouse(e)) later(); });
    });
    steps.forEach(function (g) {
      g.addEventListener('pointerenter', function (e) { if (mouse(e)) { clearTimeout(timer); timer = setTimeout(function () { show(g); }, 70); } });
      g.addEventListener('pointerleave', function (e) { if (mouse(e)) later(); });
      g.addEventListener('focus', function () { show(g); });
      g.addEventListener('blur', function (e) { if (e.relatedTarget) later(); });
      g.addEventListener('click', function () { show(g); });   // touch screens
      g.addEventListener('keydown', function (e) {
        if (e.key !== 'Enter' && e.key !== ' ') return;
        e.preventDefault(); show(g);
      });
    });
    document.addEventListener('keydown', function (e) {
      if (e.key === 'Escape') close();
    });
    document.addEventListener('pointerdown', function (e) { if (box.classList.contains('picked') && !e.target.closest('.route,.step')) close(); });
  });

  var bar = document.querySelector('[data-story-filter]');
  if (bar) {
    var chips = all('.chip', bar), filter = function (r) {
      chips.forEach(function (c) { c.setAttribute('aria-pressed', c.getAttribute('data-result') === r); });
      all('.spot').forEach(function (s) { s.hidden = !!r && s.getAttribute('data-result') !== r; });
    };
    var fromHash = function () {
      var r = location.hash.slice(1);
      if (!r || !chips.some(function (c) { return c.getAttribute('data-result') === r; })) return;
      filter(r); document.getElementById('spotlights').scrollIntoView();
    };
    bar.hidden = false;
    chips.forEach(function (c) { c.addEventListener('click', function () {
      var r = c.getAttribute('data-result'); filter(r);
      history.replaceState(null, '', r ? '#' + r : location.pathname + location.search);
    }); });
    addEventListener('hashchange', fromHash); fromHash();
  }
})();
