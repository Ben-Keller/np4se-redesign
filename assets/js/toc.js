/* What we do: the theory of change lights up and opens pathway by pathway. Impact: stories filter by the country result they contribute to. Without this file everything shows. */
(function () {
  function all(s, el) { return Array.prototype.slice.call((el || document).querySelectorAll(s)); }

  all('[data-toc]').forEach(function (box) {
    var btns = all('[data-open]', box), routes = all('.route', box), nodes = all('.rnode', box), now = -1;
    function open(i) {   // -1 shows the whole map with nothing opened
      now = i;
      btns.concat(routes).forEach(function (b) {
        var on = i > -1 && b.getAttribute('aria-controls') === 'rp-' + (i + 1);
        b.setAttribute('aria-expanded', on); document.getElementById(b.getAttribute('aria-controls')).hidden = !on;
      });
      box.classList.toggle('picked', i > -1);
      routes.forEach(function (g, j) { g.classList.toggle('on', j === i); g.querySelector('.pl').textContent = j === i ? '\u2212' : '+'; });
      nodes.forEach(function (g) { g.classList.toggle('on', g.getAttribute('data-feeds').split(' ').indexOf(String(i + 1)) > -1); });
    }
    function toggle(i) { open(now === i ? -1 : i); }
    box.classList.add('live');
    btns.forEach(function (b, i) { b.addEventListener('click', function () {   // the rows, on phones: the one you tap stays where it is
      var y = b.getBoundingClientRect().top; toggle(i); scrollBy({ top: b.getBoundingClientRect().top - y, behavior: 'instant' });
    }); });
    routes.forEach(function (g, i) {   // the lines of the map
      g.addEventListener('click', function () { toggle(i); });
      g.addEventListener('keydown', function (e) { if (e.key === 'Enter' || e.key === ' ') { e.preventDefault(); toggle(i); } });
    });
    open(-1);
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
