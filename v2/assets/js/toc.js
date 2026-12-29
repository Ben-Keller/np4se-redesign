/* What we do: the theory of change lights up and opens pathway by pathway. Impact: stories filter by the country result they contribute to. Without this file everything shows. */
(function () {
  function all(s, el) { return Array.prototype.slice.call((el || document).querySelectorAll(s)); }

  all('[data-toc]').forEach(function (box) {
    var btns = all('[data-open]', box), routes = all('.route', box), nodes = all('.rnode', box), hint = box.querySelector('[data-hint]'), now = -1;
    function open(i) {   // -1 shows the whole map with nothing opened
      now = i;
      btns.forEach(function (b, j) { b.setAttribute('aria-expanded', j === i); document.getElementById(b.getAttribute('aria-controls')).hidden = j !== i; });
      box.classList.toggle('picked', i > -1); hint.hidden = i > -1;
      routes.forEach(function (g, j) { g.classList.toggle('on', j === i); });
      if (i > -1) nodes[0].parentNode.insertBefore(routes[i], nodes[0]);   // the chosen route is drawn on top
      nodes.forEach(function (g) { g.classList.toggle('on', g.getAttribute('data-feeds').split(' ').indexOf(String(i + 1)) > -1); });
    }
    box.classList.add('live');
    btns.forEach(function (b, i) { b.addEventListener('click', function () { open(now === i ? -1 : i); }); });
    routes.forEach(function (g, i) { g.addEventListener('click', function () { open(now === i ? -1 : i); }); });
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
