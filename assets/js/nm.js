/* NM Francy's · nm.js — intro, menú, animaciones, reserva integrada con Booksy, buscador, calculadora, galería */
(function () {
  'use strict';
  var LANG = (document.documentElement.lang || 'es').slice(0, 2);
  var TXT = {
    es: { abierto: 'Abierto ahora · hasta las ', cerrado: 'Cerrado ahora · reserva online 24 h', reserva: 'Reserva tu cita', abierta: 'Agenda abierta directamente en este servicio', elige: 'Elige servicio, profesional, día y hora', serv1: ' servicio', servN: ' servicios', agenda: 'agenda abierta en este servicio', iframe: 'Agenda de reservas de NM Francy’s en Booksy' },
    gl: { abierto: 'Aberto agora · ata as ', cerrado: 'Pechado agora · reserva en liña 24 h', reserva: 'Reserva a túa cita', abierta: 'Axenda aberta directamente neste servizo', elige: 'Escolle servizo, profesional, día e hora', serv1: ' servizo', servN: ' servizos', agenda: 'axenda aberta neste servizo', iframe: 'Axenda de reservas de NM Francy’s en Booksy' },
    pt: { abierto: 'Aberto agora · até as ', cerrado: 'Fechado agora · agenda online 24 h', reserva: 'Agende seu horário', abierta: 'Agenda aberta direto neste serviço', elige: 'Escolha serviço, profissional, dia e hora', serv1: ' serviço', servN: ' serviços', agenda: 'agenda aberta neste serviço', iframe: 'Agenda de horários do NM Francy’s no Booksy' }
  }[LANG] || null;
  if (!TXT) TXT = { abierto: 'Abierto ahora · hasta las ', cerrado: 'Cerrado ahora · reserva online 24 h', reserva: 'Reserva tu cita', abierta: 'Agenda abierta directamente en este servicio', elige: 'Elige servicio, profesional, día y hora', serv1: ' servicio', servN: ' servicios', agenda: 'agenda abierta en este servicio', iframe: 'Agenda de reservas de NM Francy’s en Booksy' };
  var d = document, w = window, html = d.documentElement;
  var $ = function (s, c) { return (c || d).querySelector(s); };
  var $$ = function (s, c) { return Array.prototype.slice.call((c || d).querySelectorAll(s)); };
  var reduce = w.matchMedia('(prefers-reduced-motion: reduce)').matches;

  /* ---------- intro (solo la primera visita de la sesión) ---------- */
  var sp = $('.splash');
  if (sp) {
    var seen = false; try { seen = sessionStorage.getItem('nm-intro') === '1'; sessionStorage.setItem('nm-intro', '1'); } catch (e) {}
    if (seen || reduce) sp.classList.add('done');
    else setTimeout(function () { sp.classList.add('done'); }, 2100);
    sp.addEventListener('click', function () { sp.classList.add('done'); });
  }

  /* ---------- cabecera ---------- */
  var hdr = $('.hdr'), bar = $('.m-bar');
  function onScroll() {
    var y = w.scrollY;
    if (hdr) hdr.classList.toggle('scrolled', y > 10);
    if (bar) bar.classList.toggle('show', y > 520 && (w.innerHeight + y) < d.body.scrollHeight - 280);
  }
  w.addEventListener('scroll', onScroll, { passive: true }); onScroll();

  $$('.dd > button').forEach(function (b) {
    b.addEventListener('click', function () { var p = b.parentNode, o = !p.classList.contains('open'); $$('.dd.open').forEach(function (x) { x.classList.remove('open'); }); p.classList.toggle('open', o); b.setAttribute('aria-expanded', o); });
  });
  d.addEventListener('click', function (e) { if (!e.target.closest('.dd')) $$('.dd.open').forEach(function (x) { x.classList.remove('open'); }); });

  var burger = $('.burger');
  if (burger) burger.addEventListener('click', function () {
    var o = !html.classList.contains('menu-open');
    html.classList.toggle('menu-open', o); burger.setAttribute('aria-expanded', o);
  });
  $$('.m-menu a').forEach(function (a) { a.addEventListener('click', function () { html.classList.remove('menu-open'); }); });

  /* ---------- aparición al hacer scroll ---------- */
  if ('IntersectionObserver' in w && !reduce) {
    var io = new IntersectionObserver(function (es) { es.forEach(function (e) { if (e.isIntersecting) { e.target.classList.add('in'); io.unobserve(e.target); } }); }, { rootMargin: '0px 0px -8% 0px' });
    $$('.rv').forEach(function (el) { io.observe(el); });
  } else $$('.rv').forEach(function (el) { el.classList.add('in'); });

  /* ---------- palabra rotatoria de la portada ---------- */
  var rot = $('[data-rot]');
  if (rot && !reduce) {
    var words = rot.getAttribute('data-rot').split('|'), k = 0;
    setInterval(function () { k = (k + 1) % words.length; rot.innerHTML = '<span>' + words[k] + '</span>'; }, 2600);
  }

  /* ---------- abierto / cerrado ahora (horario publicado) ---------- */
  var H = { 0: [12, 17], 1: [10, 20], 2: [10, 20], 3: [10, 20], 4: [10, 20], 5: [10, 20], 6: [10, 17] };
  var now = new Date(), day = now.getDay(), h = now.getHours() + now.getMinutes() / 60, t = H[day];
  var open = t && h >= t[0] && h < t[1];
  $$('[data-status]').forEach(function (s) {
    s.classList.toggle('open', !!open);
    var lbl = $('span', s);
    if (lbl) lbl.textContent = open ? TXT.abierto + t[1] + ':00' : TXT.cerrado;
  });
  $$('.hours tr[data-d]').forEach(function (tr) { if (+tr.dataset.d === day) tr.classList.add('today'); });

  /* ---------- Booksy: mensajes del widget oficial (mismo protocolo que su code.js) ---------- */
  var sizers = {};
  w.addEventListener('message', function (e) {
    if (!/^https:\/\/([a-z0-9-]+\.)*booksy\.(com|net)$/.test(e.origin || '')) return;
    var m = e.data || {};
    if (!m.uniqueId || !m.events) return;
    var ev = m.events;
    if (ev.resize && sizers[m.uniqueId]) sizers[m.uniqueId](ev.resize.height);
    if (ev.close && m.uniqueId === 'nm-modal') closeModal();
    if (ev.goToUrl && ev.goToUrl.url) w.open(ev.goToUrl.url, '_blank', 'noopener');
    if (ev.sendPost) {
      var f = d.createElement('form'); f.method = 'post'; f.action = ev.sendPost.action; f.target = '_blank';
      Object.keys(ev.sendPost.data || {}).forEach(function (k) { var i = d.createElement('input'); i.type = 'hidden'; i.name = k; i.value = ev.sendPost.data[k]; f.appendChild(i); });
      d.body.appendChild(f); f.submit(); f.remove();
    }
  });

  /* ---------- ventana de reserva ---------- */
  var modal = $('#bk-modal'), lastFocus = null, cur = null;
  function openModal(serv, v, info) {
    if (!modal) return false;
    var fr = $('iframe', modal), load = $('.bk-load', modal);
    v = v || '';
    if (!fr.dataset.bound) { fr.dataset.bound = 1; fr.addEventListener('load', function () { setTimeout(function () { load.style.display = 'none'; }, 250); }); }
    if (!fr.src || cur !== v) {
      load.style.display = '';
      fr.src = fr.dataset.src + (v ? '&variantId=' + v : '') + '&uniqueId=nm-modal';
      cur = v;
    }
    $('[data-bk-serv]', modal).textContent = serv || TXT.reserva;
    $('[data-bk-info]', modal).textContent = info || (v ? TXT.abierta : TXT.elige);
    lastFocus = d.activeElement;
    modal.hidden = false; html.classList.add('bk-open');
    $('.bk-modal__x', modal).focus();
    return true;
  }
  function closeModal() {
    if (!modal || modal.hidden) return;
    modal.hidden = true; html.classList.remove('bk-open');
    if (lastFocus && lastFocus.focus) lastFocus.focus();
  }
  if (modal) {
    $$('[data-bk-close]', modal).forEach(function (b) { b.addEventListener('click', closeModal); });
    d.addEventListener('keydown', function (e) { if (e.key === 'Escape') { closeModal(); closeLb(); } });
  }
  d.addEventListener('click', function (e) {
    var a = e.target.closest('[data-bk]');
    if (!a) return;
    if (openModal(a.dataset.serv, a.dataset.var, a.dataset.info)) { e.preventDefault(); html.classList.remove('menu-open'); }
  });
  if (/[?&]reservar=1/.test(location.search)) openModal();

  /* agenda incrustada (reservar.html) */
  $$('[data-booksy-inline]').forEach(function (box, i) {
    var id = 'nm-inline-' + i, fr = d.createElement('iframe');
    fr.title = TXT.iframe;
    fr.height = 680; fr.loading = 'lazy';
    fr.src = box.dataset.src + '&uniqueId=' + id;
    sizers[id] = function (hh) { if (hh > 200) fr.style.height = hh + 'px'; };
    box.appendChild(fr);
  });

  /* ---------- buscador de la carta ---------- */
  $$('[data-finder]').forEach(function (fd) {
    var q = $('input', fd), rows = $$('.row', fd), groups = $$('.cat', fd), n = $('[data-n]', fd), empty = $('.empty', fd), chips = $$('.chip', fd), f = 'all';
    var norm = function (s) { return (s || '').toLowerCase().normalize('NFD').replace(/[̀-ͯ]/g, ''); };
    rows.forEach(function (r) { r._t = norm(r.textContent + ' ' + (r.dataset.k || '')); });
    function apply() {
      var v = norm(q ? q.value.trim() : ''), shown = 0;
      groups.forEach(function (g) {
        var any = 0, okCat = f === 'all' || g.dataset.cat === f;
        $$('.row', g).forEach(function (r) { var ok = okCat && (!v || r._t.indexOf(v) > -1); r.hidden = !ok; r.classList.toggle('is-hit', !!v && ok); if (ok) any++; });
        g.hidden = !any; shown += any;
      });
      if (n) n.textContent = shown + (shown === 1 ? TXT.serv1 : TXT.servN);
      if (empty) empty.hidden = shown > 0;
    }
    if (q) q.addEventListener('input', apply);
    chips.forEach(function (c) { c.addEventListener('click', function () { f = c.dataset.f; chips.forEach(function (x) { x.classList.toggle('on', x === c); }); apply(); }); });
    var hint = new URLSearchParams(location.search).get('q');
    if (hint && q) { q.value = hint; }
    apply();
  });

  /* ---------- calculadora de alisado ---------- */
  $$('[data-calc]').forEach(function (c) {
    var data = JSON.parse($('script', c).textContent), tipo = 0, largo = 1;
    var big = $('[data-c-price]', c), dur = $('[data-c-dur]', c), btn = $('[data-c-btn]', c), name = $('[data-c-name]', c), meter = $$('.hair-meter i', c), img = $('.calc-img img', c);
    function paint() {
      var s = data[tipo], v = s.v[largo];
      big.innerHTML = v.p + '<sup>€</sup>'; dur.textContent = v.d; name.textContent = s.n + ' · ' + v.l;
      btn.dataset['var'] = v.id; btn.dataset.serv = s.n + ' · ' + v.l; btn.dataset.info = v.p + ' € · ' + v.d + ' · ' + TXT.agenda;
      meter.forEach(function (m, i) { m.classList.toggle('on', i <= (largo + 1) * 3 - 1); m.style.height = (24 + i * 7) + 'px'; });
      if (img && s.img && img.getAttribute('src') !== s.img) { img.style.opacity = 0; setTimeout(function () { img.src = s.img; img.style.opacity = 1; }, 250); }
    }
    $$('[data-tipo] button', c).forEach(function (b, i) { b.addEventListener('click', function () { tipo = i; $$('[data-tipo] button', c).forEach(function (x, j) { x.classList.toggle('on', j === i); }); paint(); }); });
    $$('[data-largo] button', c).forEach(function (b, i) { b.addEventListener('click', function () { largo = i; $$('[data-largo] button', c).forEach(function (x, j) { x.classList.toggle('on', j === i); }); paint(); }); });
    paint();
  });

  /* ---------- carrusel de reseñas ---------- */
  $$('.rv-wrap').forEach(function (wr) {
    var tr = $('.rv-track', wr);
    $$('[data-dir]', wr).forEach(function (b) { b.addEventListener('click', function () { tr.scrollBy({ left: (+b.dataset.dir) * Math.min(400, tr.clientWidth * .9), behavior: 'smooth' }); }); });
  });
  /* filtro de opiniones */
  $$('[data-rv-filter]').forEach(function (fl) {
    var chips = $$('.chip', fl), items = $$('[data-rv-list] .review');
    chips.forEach(function (c) { c.addEventListener('click', function () {
      chips.forEach(function (x) { x.classList.toggle('on', x === c); });
      items.forEach(function (it) { it.hidden = !(c.dataset.f === 'all' || it.dataset.tag === c.dataset.f || it.dataset.src === c.dataset.f); });
    }); });
  });

  /* ---------- galería: filtro + visor ---------- */
  $$('[data-gal-filter]').forEach(function (fl) {
    var chips = $$('.chip', fl), items = $$('[data-gal] a');
    chips.forEach(function (c) { c.addEventListener('click', function () {
      chips.forEach(function (x) { x.classList.toggle('on', x === c); });
      items.forEach(function (it) { it.hidden = !(c.dataset.f === 'all' || it.dataset.cat === c.dataset.f); });
    }); });
  });
  var lb = $('#lb'), lbList = [], lbI = 0;
  function showLb() { var it = lbList[lbI]; $('img', lb).src = it.href; $('img', lb).alt = it.alt; $('p', lb).textContent = it.alt; }
  function closeLb() { if (lb && !lb.hidden) { lb.hidden = true; html.classList.remove('lb-open'); } }
  d.addEventListener('click', function (e) {
    var a = e.target.closest('[data-lb]');
    if (!a || !lb) return;
    e.preventDefault();
    var grp = a.closest('[data-lb-group]') || d;
    lbList = $$('[data-lb]', grp).filter(function (x) { return !x.hidden; }).map(function (x) { var i = $('img', x); return { href: x.getAttribute('href') || (i && i.src), alt: (i && i.alt) || '' }; });
    lbI = $$('[data-lb]', grp).filter(function (x) { return !x.hidden; }).indexOf(a);
    showLb(); lb.hidden = false; html.classList.add('lb-open');
  });
  if (lb) {
    $('.x', lb).addEventListener('click', closeLb);
    $('.pv', lb).addEventListener('click', function () { lbI = (lbI - 1 + lbList.length) % lbList.length; showLb(); });
    $('.nx', lb).addEventListener('click', function () { lbI = (lbI + 1) % lbList.length; showLb(); });
    lb.addEventListener('click', function (e) { if (e.target === lb) closeLb(); });
    d.addEventListener('keydown', function (e) { if (lb.hidden) return; if (e.key === 'ArrowLeft') $('.pv', lb).click(); if (e.key === 'ArrowRight') $('.nx', lb).click(); });
  }

  /* ---------- burbuja de WhatsApp ---------- */
  var bub = $('.fab .bubble');
  if (bub) setTimeout(function () { bub.classList.add('show'); setTimeout(function () { bub.classList.remove('show'); }, 5000); }, 6000);

  /* ---------- contadores ---------- */
  if ('IntersectionObserver' in w) {
    var co = new IntersectionObserver(function (es) { es.forEach(function (e) {
      if (!e.isIntersecting) return; co.unobserve(e.target);
      var el = e.target, to = parseFloat(el.dataset.count), dec = (el.dataset.count.split('.')[1] || '').length, t0 = null;
      function step(ts) { if (!t0) t0 = ts; var p = Math.min(1, (ts - t0) / 1400), v = to * (1 - Math.pow(1 - p, 3)); el.textContent = v.toFixed(dec).replace('.', ','); if (p < 1) requestAnimationFrame(step); }
      var fin = function () { el.textContent = (+el.dataset.count).toFixed(dec).replace('.', ','); };
      if (reduce || d.hidden) fin(); else { requestAnimationFrame(step); setTimeout(fin, 1700); }
    }); }, { threshold: .6 });
    $$('[data-count]').forEach(function (el) { co.observe(el); });
  }

  /* ---------- vida: progreso, parallax de marcas de agua y relieve 3D ---------- */
  var prog = $('.hdr-prog'), pars = $$('[data-par]'), ticking = false, noPar = w.matchMedia('(max-width: 860px), (pointer: coarse)').matches;
  function vivo() {
    ticking = false;
    var y = w.scrollY, h = d.documentElement.scrollHeight - w.innerHeight;
    if (prog) prog.style.setProperty('--p', h > 0 ? Math.min(1, y / h).toFixed(4) : 0);
    if (reduce) return;
    var vh = w.innerHeight;
    if (noPar) return;
    var out = pars.map(function (el) {   /* primero se lee todo y luego se escribe: sin recálculos forzados */
      var r = el.parentNode.getBoundingClientRect();
      if (r.bottom < -200 || r.top > vh + 200) return null;
      return (r.top + r.height / 2 - vh / 2) * -parseFloat(el.dataset.par || .15);
    });
    pars.forEach(function (el, i) { if (out[i] !== null) el.style.translate = '0 ' + out[i].toFixed(1) + 'px'; });
  }
  w.addEventListener('scroll', function () { if (!ticking) { ticking = true; requestAnimationFrame(vivo); } }, { passive: true });
  w.addEventListener('resize', vivo); vivo();

  if (!reduce && w.matchMedia('(hover: hover) and (pointer: fine)').matches) {
    $$('[data-tilt], .card, .member, .spec').forEach(function (el) {
      var k = el.hasAttribute('data-tilt') ? 7 : 5;
      el.addEventListener('pointermove', function (e) {
        var r = el.getBoundingClientRect(), x = (e.clientX - r.left) / r.width - .5, yy = (e.clientY - r.top) / r.height - .5;
        el.style.setProperty('--rx', (-yy * k).toFixed(2) + 'deg'); el.style.setProperty('--ry', (x * k).toFixed(2) + 'deg');
      });
      el.addEventListener('pointerleave', function () { el.style.setProperty('--rx', '0deg'); el.style.setProperty('--ry', '0deg'); });
    });
  }
  /* ---------- paso a paso: avanza solo del 1 al 5, y al pasar el ratón o tocar ---------- */
  $$('[data-steps]').forEach(function (box) {
    var st = $$('.step', box), n = st.length, a = -1, timer = null, hold = false;
    function set(i) {
      a = i;
      st.forEach(function (s, k) { s.classList.toggle('done', k < i); s.classList.toggle('cur', k === i); });
      box.style.setProperty('--p', n > 1 ? (i / (n - 1)).toFixed(3) : 1);
    }
    function tick() { if (hold) return; if (a >= n - 1) { clearInterval(timer); setTimeout(function () { if (!hold) { set(0); timer = setInterval(tick, 2400); } }, 3200); return; } set(a + 1); }
    function start() { box.classList.add('go'); if (reduce) { set(n - 1); return; } setTimeout(function () { set(0); timer = setInterval(tick, 2400); }, 500); }
    st.forEach(function (s, k) {
      function pick() { hold = true; clearInterval(timer); set(k); clearTimeout(box._r); box._r = setTimeout(function () { hold = false; clearInterval(timer); timer = setInterval(tick, 2400); }, 6000); }
      s.addEventListener('mouseenter', pick); s.addEventListener('focus', pick); s.addEventListener('click', pick);
      s.addEventListener('mouseleave', function () { hold = false; clearInterval(timer); timer = setInterval(tick, 2400); });
    });
    if ('IntersectionObserver' in w) {
      var so = new IntersectionObserver(function (es) { if (es[0].isIntersecting) { so.disconnect(); start(); } }, { threshold: .35 });
      so.observe(box);
    } else start();
  });

  /* ---------- pausar animaciones de las secciones que no se ven ---------- */
  if ('IntersectionObserver' in w) {
    var ao = new IntersectionObserver(function (es) { es.forEach(function (e) { e.target.classList.toggle('anim-off', !e.isIntersecting); }); }, { rootMargin: '150px 0px' });
    $$('.hero, .ph, .sec, .cta, .ftr, .marquee, .top-bar').forEach(function (el) { ao.observe(el); });
  }
})();
