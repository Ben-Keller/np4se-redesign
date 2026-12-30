/* What we do: the theory of change lights up under the pointer, and on phones opens row by row. Impact: stories filter by the country result they contribute to. Without this file everything shows. */
(function () {
  function all(s, el) { return Array.prototype.slice.call((el || document).querySelectorAll(s)); }

  all('[data-toc]').forEach(function (box) {
    box.classList.add('live');

    // phones: tap a row to open its detail under it; the row you tap stays where it is
    var btns = all('[data-open]', box);
    function open(b) {
      btns.forEach(function (x) { x.setAttribute('aria-expanded', x === b); document.getElementById(x.getAttribute('aria-controls')).hidden = x !== b; });
    }
    btns.forEach(function (b) { b.addEventListener('click', function () {
      var y = b.getBoundingClientRect().top; open(b.getAttribute('aria-expanded') === 'true' ? null : b);
      scrollBy({ top: b.getBoundingClientRect().top - y, behavior: 'instant' });
    }); });
    open(null);

    // the map: pointing at a line lights its pathway; pointing at a step also shows its detail in a card beside it
    var map = box.querySelector('.rmap'), card = box.querySelector('.tcard'), routes = all('.route', map), nodes = all('.rnode', map), steps = all('.step', map), at = null, timer;
    function feeds(g) { return g.getAttribute('data-feeds').trim().split(/\s+/).map(Number); }
    function light(on, results) {   // the pathways and results to light, or nothing for the whole map
      box.classList.toggle('picked', !!on);
      routes.forEach(function (g, i) { g.classList.toggle('on', !!on && on.indexOf(i + 1) > -1); });
      nodes.forEach(function (g, i) { g.classList.toggle('on', !!on && results.indexOf(i + 1) > -1); });
    }
    function branches(res) { all('.br', map).forEach(function (g) { g.classList.toggle('off', !!res && g.getAttribute('data-to') !== res); }); }
    function lightRoute(n) { branches(null); light([n], nodes.map(function (g, i) { return feeds(g).indexOf(n) > -1 ? i + 1 : 0; })); }
    function mark(g) {
      if (at) { at.classList.remove('at'); at.removeAttribute('aria-describedby'); }
      at = g; if (g) { g.classList.add('at'); g.setAttribute('aria-describedby', card.id); }
    }
    function close() { clearTimeout(timer); mark(null); card.hidden = true; branches(null); light(null); }
    function later() { clearTimeout(timer); timer = setTimeout(close, 180); }
    function show(g) {
      clearTimeout(timer);
      if (g === at) return;
      var res = g.getAttribute('data-result'), key = (g.getAttribute('data-step') || '').split('-').map(Number), li, body;
      if (res) { branches(res); light(feeds(g), [+res]); body = box.querySelector('.rpanel [data-result="' + res + '"]'); li = body.closest('li'); }
      else { lightRoute(key[0]); li = all('#rp-' + key[0] + ' .chain>li', box)[key[1] - 1]; }
      mark(g);
      card.className = 'tcard' + (res ? '' : ' p' + key[0]);
      card.innerHTML = li.querySelector('small').outerHTML + (res ? body.innerHTML : li.firstElementChild.innerHTML.replace(li.querySelector('small').outerHTML, ''));
      card.classList.toggle('links', !!card.querySelector('a'));
      card.hidden = true; void card.offsetWidth; card.hidden = false;   // plays its entrance again
      // down and to one side of the step, so the next step in the column stays free to point at; above it if there is no room
      var b = card.offsetParent.getBoundingClientRect(), c = g.querySelector('rect').getBoundingClientRect(), w = card.offsetWidth, h = card.offsetHeight;
      var mid = c.left + c.width / 2 - b.left, gap = c.width * .29, right = mid + gap + w <= b.width, x = right ? mid + gap : Math.max(0, mid - gap - w);
      var up = c.bottom + 8 + h > innerHeight && c.top - 40 - h > 84;
      card.classList.toggle('up', up);
      card.style.setProperty('--ox', right ? '0%' : '100%'); card.style.left = x + 'px';
      card.style.top = (up ? c.top - b.top - h - 34 : c.bottom - b.top) + 'px';
    }
    function mouse(e) { return e.pointerType === 'mouse' || e.pointerType === 'pen'; }
    routes.forEach(function (g, i) {
      g.addEventListener('pointerover', function (e) {
        if (!mouse(e) || e.target.closest('.step')) return;
        clearTimeout(timer);
        var go = function () { mark(null); card.hidden = true; lightRoute(i + 1); };
        if (at) timer = setTimeout(go, 180); else go();   // time to cross a line on the way to a card's links
      });
      g.addEventListener('pointerleave', function (e) { if (mouse(e)) later(); });
    });
    steps.forEach(function (g) {
      g.addEventListener('pointerenter', function (e) { if (mouse(e)) { clearTimeout(timer); timer = setTimeout(function () { show(g); }, 70); } });
      g.addEventListener('pointerleave', function (e) { if (mouse(e)) later(); });
      g.addEventListener('focus', function () { show(g); });
      g.addEventListener('blur', later);
      g.addEventListener('click', function () { show(g); });   // touch screens wide enough for the map
      g.addEventListener('keydown', function (e) {
        if (e.key !== 'Enter' && e.key !== ' ') return;
        e.preventDefault(); show(g); var a = card.querySelector('a'); if (a) a.focus();   // into the card's links
      });
    });
    card.addEventListener('pointerenter', function () { clearTimeout(timer); });
    card.addEventListener('pointerleave', function (e) { if (mouse(e)) later(); });
    card.addEventListener('focusin', function () { clearTimeout(timer); });
    card.addEventListener('focusout', later);
    document.addEventListener('keydown', function (e) {
      if (e.key !== 'Escape' || card.hidden) return;
      var g = at, inside = card.contains(document.activeElement); if (inside) g.focus(); close();
    });
    document.addEventListener('pointerdown', function (e) { if (at && !card.contains(e.target) && !e.target.closest('.step')) close(); });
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
