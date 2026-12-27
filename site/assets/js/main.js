/* Soul meets Heide: Interaktion. Kein Framework, keine Fremdserver.
   Bausteine: Zustand, Sprache, Animationen anhalten, Messen, Hero-Portal, Kopfzeile, Zeitstrahl-Uhr,
              Lichtflecken, Film, Galerie, Menü, Bescheid-Fenster, Teilen, Tickets, Kleinigkeiten.
   Die Seite ist deutsch. Englisch gibt es nur, wenn jemand es über den Schalter „EN“ (oder ?lang=en) wählt. */
(() => {
  'use strict';
  const doc = document, root = doc.documentElement;
  root.classList.remove('no-js');
  const $ = (s, c = doc) => c.querySelector(s);
  const $$ = (s, c = doc) => Array.from(c.querySelectorAll(s));
  const clamp = (v, a = 0, b = 1) => Math.min(b, Math.max(a, v));
  const lerp = (a, b, t) => a + (b - a) * t;
  const easeIO = t => (t < .5 ? 4 * t * t * t : 1 - Math.pow(-2 * t + 2, 3) / 2);
  const store = {
    get(k) { try { return localStorage.getItem(k); } catch (e) { return null; } },
    set(k, v) { try { localStorage.setItem(k, v); } catch (e) { /* privater Modus */ } }
  };
  const params = new URLSearchParams(location.search);
  const RMQ = matchMedia('(prefers-reduced-motion: reduce)');
  const FINE = matchMedia('(hover: hover) and (pointer: fine)').matches;
  const BASE = location.origin + location.pathname.replace(/index\.html$/, '');

  /* ---------- Zustand der Ausgabe (noch kein Termin / Vorverkauf / ausverkauft) ---------- */
  const CFG = JSON.parse($('#smh-config').textContent);
  let ev = CFG.event;
  if (params.get('preview') === 'onsale') { ev = Object.assign({}, CFG.event, CFG.preview); root.dataset.preview = '1'; }
  root.dataset.state = ev.state;

  /* ---------- Elemente ---------- */
  const head = $('.head'), menu = $('#menu'), toastEl = $('.toast');
  const hero = $('.hero'), stage = $('.hero__stage'), rec = $('.hero__record'), film = $('.film'), heroUi = [$('.hero__content')];
  const heroPoster = $('.hero__portal .slide--base'), heroVideo = $('.hero__portal video');
  const cine = $('#cine'), cineVideo = $('video', cine), lb = $('#lb'), sheet = $('#alarm');
  const dialogs = [sheet, lb, cine, menu];
  const openDialog = () => dialogs.find(d => d.open) || null;
  const themed = $$('[data-theme]');
  const navLinks = $$('.head__nav a[href^="#"]');
  const zoneEls = $$('main > section, main > .dawn');
  const night = $('.night'), hud = $('.hud'), hudClock = $('.hud__clock'), hudH = $('.hud__h'), hudM = $('.hud__m'), hudChapter = $('.hud__chapter'), needle = $('.hud__needle');
  const moments = $$('.m[data-t]').map(el => ({ el, t: +el.dataset.t, ch: el.dataset.ch, chEn: el.dataset.chEn, c1: el.style.getPropertyValue('--c1'), c2: el.style.getPropertyValue('--c2'), y: 0, tm: 0 }));
  const quietEls = $$('.glance, .expect, .lineup, .night, .vol2');
  const dawn = $('.dawn'), sun = $('.dawn__sun'), ticket = $('.ticket');

  let lang = params.get('lang') || store.get('smh-lang') || 'de';      /* Deutsch, solange niemand Englisch gewählt hat (die Browsersprache entscheidet nicht) */
  if (lang !== 'en') lang = 'de';
  if (params.get('lang') === 'en') store.set('smh-lang', 'en');
  if (!/^de\b/i.test(navigator.language || 'de')) root.classList.add('intl');      /* Browser nicht deutsch: der Sprachknopf heißt auf dem Handy „English“ */
  const LQ = first => (lang === 'en' ? (first ? '?' : '&') + 'lang=en' : '');      /* hängt die Sprache an geteilte Links */
  const savedCalm = store.get('smh-calm');
  let calm = params.get('calm') === '1' || savedCalm === '1' || (savedCalm === null && RMQ.matches);
  let vw = innerWidth, vh = innerHeight, needsMeasure = true, dirty = true;
  const L = (de, en) => (lang === 'en' ? en : de);

  /* ---------- Hinweis (Toast) – auch über geöffneten Dialogen sichtbar ---------- */
  let toastT;
  function toast(msg) {
    const host = openDialog() || doc.body;
    if (toastEl.parentElement !== host) host.append(toastEl);
    toastEl.textContent = String(msg).replace(/E-Mail/g, 'E\u2011Mail'); void toastEl.offsetWidth; toastEl.classList.add('is-on');
    clearTimeout(toastT); toastT = setTimeout(() => toastEl.classList.remove('is-on'), 3400);
  }

  /* ---------- Sprache ---------- */
  const ATTRS = ['aria-label', 'alt', 'title', 'href', 'content', 'data-copy', 'data-copy-msg'];
  const i18nEls = $$('[data-en]');
  i18nEls.forEach(el => { el.dataset.de = el.innerHTML; });
  const i18nAttr = [];
  ATTRS.forEach(a => $$('[data-en-' + a + ']').forEach(el => i18nAttr.push([el, a, el.getAttribute(a), el.getAttribute('data-en-' + a)])));

  function fmtDate(iso, style) {
    if (!iso) return '';
    const d = new Date(iso + 'T12:00:00');
    const loc = lang === 'en' ? 'en-GB' : 'de-DE';
    if (style === 'short') return new Intl.DateTimeFormat(loc, { day: 'numeric', month: 'short', year: 'numeric' }).format(d);
    return new Intl.DateTimeFormat(loc, { weekday: 'long', day: 'numeric', month: 'long', year: 'numeric' }).format(d);
  }
  const ROMAN = { I: 1, II: 2, III: 3, IV: 4, V: 5, VI: 6, VII: 7, VIII: 8, IX: 9, X: 10 };
  function bind() {
    const m = /([IVX]+)\s*$/.exec(ev.edition || '');
    const n = String((m && ROMAN[m[1]]) || 3).padStart(3, '0');
    const lu = ev.lineup || {};
    const map = {
      edition: ev.edition, cat: 'SMH-' + n, num: n,
      'date-long': ev.date ? fmtDate(ev.date) : L('noch kein Termin', 'no date yet'),
      'date-short': ev.date ? fmtDate(ev.date, 'short') : L('offen', 'TBC'),
      venue: ev.venue || L('offen', 'TBC'),
      city: ev.city || '',
      doors: ev.doors ? L(ev.doors + ' Uhr', ev.doors) : (ev.state === 'tba' ? '' : L('Uhrzeit folgt', 'time to follow')),
      price: ev.priceFrom ? L('ab ' + ev.priceFrom + ' €', 'from €' + ev.priceFrom) : '',
      'tix-cta': ev.priceFrom ? L('Tickets ab ' + ev.priceFrom + ' €', 'Tickets from €' + ev.priceFrom) : L('Tickets kaufen', 'Buy tickets'),
      live: (ev.lineup && ev.lineup.live || []).join(' · '),
      djs: (ev.lineup && ev.lineup.djs || []).join(' · '),
      motto: ev.motto || '',
      'motto-dot': ev.motto ? ' · ' + ev.motto : '',
      'live-full': (lu.live || []).join(' · ') + ((lu.feat || []).length && (lu.live || []).length ? L(' mit ', ' with ') + lu.feat.join(', ') : ''),
      about: (lang === 'en' ? lu.about_en : lu.about_de) || ''
    };
    $$('[data-bind]').forEach(el => {
      const v = map[el.dataset.bind]; if (v === undefined) return;
      el.textContent = v; (el.closest('[data-row]') || el).hidden = v === '';
    });
    const pn = lang === 'en' ? ev.priceNote_en : ev.priceNote_de;
    $$('[data-bind="price-full"]').forEach(el => { const v = map.price ? map.price + (pn ? ' · ' + pn : '') : ''; el.textContent = v; (el.closest('[data-row]') || el).hidden = v === ''; });
    const listen = $('[data-bind-listen]');
    if (listen) {
      listen.textContent = '';
      (lu.listen || []).forEach(x => {
        const a = doc.createElement('a'); a.className = 'listen'; a.target = '_blank'; a.rel = 'noopener';
        a.href = 'https://www.youtube.com/results?search_query=' + encodeURIComponent(x.q);
        a.textContent = L('„' + x.t + '“', '“' + x.t + '”') + (x.by ? ' (' + x.by + ')' : ''); listen.append(a);
      });
      listen.hidden = !(lu.listen && lu.listen.length);
    }
    const cover = $('[data-bind-cover]');
    if (cover) {
      const on = !!lu.cover && ev.state !== 'tba';
      cover.hidden = !on; if (on && cover.getAttribute('src') !== lu.cover) cover.src = lu.cover;
      if (on && lu.coverPos) cover.style.setProperty('--pos', lu.coverPos);
      const sl = cover.closest('.sleeve'); if (sl) sl.classList.toggle('sleeve--white', !on);
    }
  }
  function applyLang(first) {
    root.lang = lang;
    i18nEls.forEach(el => {
      el.innerHTML = lang === 'en' ? el.dataset.en : el.dataset.de;
      /* Was in einem übersetzten Block steckt (Fotos, Songtitel), wird mit übersetzt */
      if (lang === 'en' && el.firstElementChild) {
        $$('[data-en]', el).forEach(x => { x.innerHTML = x.dataset.en; });
        ATTRS.forEach(a => $$('[data-en-' + a + ']', el).forEach(x => x.setAttribute(a, x.getAttribute('data-en-' + a))));
      }
    });
    i18nAttr.forEach(([el, a, de, en]) => el.setAttribute(a, lang === 'en' ? en : de));
    $$('.lang button').forEach(b => b.setAttribute('aria-pressed', String(b.dataset.lang === lang)));
    bind();
    if (!first) { store.set('smh-lang', lang); needsMeasure = true; clockState.minute = -1; setTracks(); trvInit(); howInit(); if (lb.open) { buildAlbum(); showPhoto(gi); } }
  }
  doc.addEventListener('click', e => {
    const b = e.target.closest('.lang button');
    if (b && b.dataset.lang !== lang) { lang = b.dataset.lang; applyLang(false); }
  });

  /* ---------- Messen ---------- */
  const M = { sh: 1, r0: 1, cy: 0, Rc: 1, dispW: 1, dispH: 1, heroTop: 0, heroLen: 1, themes: [], zones: [], night: [0, 0], dawn: [0, 1], quiet: [], pts: [] };
  const pageY = el => el.getBoundingClientRect().top + scrollY;
  function fitHead() {
    let lv = 0; head.dataset.fit = '0';
    while (lv < 4 && head.scrollWidth > head.clientWidth + 1) { lv++; head.dataset.fit = String(lv); }
  }
  function measure() {
    vw = root.clientWidth; vh = innerHeight;
    fitHead();
    const ui = heroUi[0];
    M.flow = !!ui && ui.offsetHeight + head.offsetHeight + 96 > vh;
    root.classList.toggle('hero-flow', M.flow);
    const sh = stage.clientHeight;
    M.sh = sh; M.r0 = rec.offsetWidth / 2; M.cy = rec.offsetTop;
    M.Rc = Math.hypot(vw / 2, Math.max(M.cy, sh - M.cy)) + 6;
    M.dispW = heroPoster.offsetWidth || vw; M.dispH = heroPoster.offsetHeight || sh;
    M.heroTop = pageY(hero); M.heroLen = Math.max(1, hero.offsetHeight - sh);
    M.themes = themed.map(el => ({ y: pageY(el), h: el.offsetHeight, t: el.dataset.theme }));
    M.zones = zoneEls.filter(el => el.offsetHeight > 0).map(el => ({ y: pageY(el), id: el.classList.contains('filmstatic') ? 'film' : (el.id || '') }));
    M.pts = moments.filter(m => m.el.offsetParent !== null);
    /* Lage der Fotos ohne die Einblend-Verschiebung (offsetTop statt getBoundingClientRect) */
    M.pts.forEach(p => {
      const pic = p.el.querySelector('.m__pic'), cap = p.el.querySelector('figcaption');
      let t = 0, e = pic; while (e) { t += e.offsetTop; e = e.offsetParent; }
      p.top = t; p.bot = t + pic.offsetHeight; p.w = pic.offsetWidth;
      let c = 0; e = cap; while (e) { c += e.offsetTop; e = e.offsetParent; }
      p.cap = cap ? c + Math.min(cap.offsetHeight, 30) / 2 : p.bot;          /* Mitte der Zeile mit der Uhrzeit */
    });
    M.bandMode = vw < 1000;                                       /* Handy und Tablet: die Uhr liegt als Leiste über den Fotos */
    M.band = head.offsetHeight + (vw < 1000 && hud ? hud.offsetHeight : 0);
    if (night) M.night = [pageY(night), pageY(night) + night.offsetHeight];
    if (ticket && ticket.offsetHeight) { const stub = $('.ticket__stub', ticket); if (stub) ticket.style.setProperty('--cut', (stub.offsetTop / ticket.offsetHeight * 100).toFixed(2) + '%'); }
    if (dawn) M.dawn = [pageY(dawn), dawn.offsetHeight];
    M.quiet = quietEls.map(el => [pageY(el), pageY(el) + el.offsetHeight]);
    needsMeasure = false; dirty = true;
  }

  /* ---------- Hero: die Platte öffnet sich zur Film-Bühne (im Hintergrund Fotos der Premiere) ---------- */
  let heroP = 0, heroPe = 0;
  function updateHero(y) {
    const p = calm || M.flow ? 0 : clamp((y - M.heroTop) / M.heroLen);
    const pe = easeIO(clamp((p - .03) / .55));
    heroP = p; heroPe = pe;
    const r = lerp(M.r0, M.Rc, pe), sh = M.sh, s = stage.style;
    s.setProperty('--p', p.toFixed(4));
    s.setProperty('--pe', pe.toFixed(4));
    s.setProperty('--r', r.toFixed(1) + 'px');
    s.setProperty('--rs', (r / M.r0).toFixed(4));
    /* Das Bild füllt die Platte immer ganz aus: so groß wie nötig, mittig im sichtbaren Teil der Scheibe */
    const top = Math.max(0, M.cy - r), bot = Math.min(sh, M.cy + r), k = 1 - .14 * (1 - pe);
    const vs = Math.min(1, Math.max((bot - top) * 1.05 / (M.dispH * k), Math.min(2 * r, vw) * 1.05 / M.dispW));
    const half = vs * M.dispH / 2;
    const vcy = clamp((top + bot) / 2 + .07 * vs * M.dispH * (1 - pe), bot - half, top + half);
    s.setProperty('--vs', vs.toFixed(4));
    s.setProperty('--vy', (vcy - sh / 2).toFixed(1) + 'px');
    s.setProperty('--night-o', clamp(pe * 1.6).toFixed(3));
    s.setProperty('--ui-o', clamp(1 - pe * 2.6).toFixed(3));
    const fo = clamp((p - .42) / .12);
    s.setProperty('--film-o', fo.toFixed(3));
    const hid = pe > .4;
    if (stage._hid !== hid) { stage._hid = hid; heroUi.forEach(el => { if (el) { el.style.visibility = hid ? 'hidden' : 'visible'; el.inert = hid; } }); }
    const live = fo >= .55;
    if (film._live !== live) { film._live = live; film.classList.toggle('is-live', live); film.setAttribute('aria-hidden', String(!live)); film.inert = !live; }
  }

  const saveData = !!(navigator.connection && navigator.connection.saveData);

  /* ---------- Film in der Platte: ein stummer Ausschnitt, der startet, wenn die Seite geladen ist. Er läuft nicht bei angehaltenen
     Animationen, im Datensparmodus, wenn das Startbild mit dem Text wächst, bei geöffnetem Film-Fenster oder wenn das Startbild
     nicht zu sehen ist. Darunter liegt immer das Foto der Tanzfläche. ---------- */
  const portraitMQ = matchMedia('not all and (min-aspect-ratio: 4/5)');
  let heroVisible = true, heroMayLoad = false;          // heroMayLoad: erst wenn die Seite fertig geladen ist, darf die Filmdatei geholt werden
  function playHero() {
    if (!heroVideo || !heroMayLoad || calm || M.flow || saveData || !heroVisible || cine.open || doc.hidden) return;
    const want = heroVideo.dataset[portraitMQ.matches ? 'port' : 'land'];
    if (heroVideo.dataset.cur !== want) { heroVideo.dataset.cur = want; heroVideo.classList.remove('is-on'); heroVideo.src = want; }
    const p = heroVideo.play(); if (p && p.catch) p.catch(() => {});
  }
  function pauseHero() { if (heroVideo && !heroVideo.paused) heroVideo.pause(); }
  if (heroVideo) {
    heroVideo.addEventListener('playing', () => { heroVideo.classList.add('is-on'); stage.classList.add('has-film'); });
    portraitMQ.addEventListener('change', () => { needsMeasure = true; playHero(); });
    if ('IntersectionObserver' in window) new IntersectionObserver(es => es.forEach(e => { heroVisible = e.isIntersecting; if (heroVisible) playHero(); else pauseHero(); }), { threshold: 0 }).observe(hero);
    doc.addEventListener('visibilitychange', () => { if (doc.hidden) pauseHero(); else playHero(); });
    const arm = () => setTimeout(() => { heroMayLoad = true; playHero(); }, 600);
    if (doc.readyState === 'complete') arm(); else addEventListener('load', arm);
  }

  /* ---------- Animationen anhalten (ruhige Darstellung) ---------- */
  function setCalm(on, silent, quiet) {
    /* Stelle auf der Seite halten: der Hero ist in der ruhigen Ansicht kürzer */
    const ref = zoneEls.find(el => el !== hero && el.offsetHeight > 0 && el.getBoundingClientRect().bottom > 80);
    const inHero = hero.getBoundingClientRect().bottom > vh * .6;
    const before = ref ? ref.getBoundingClientRect().top : 0;
    calm = on; root.classList.toggle('calm', calm);
    if (calm) { pauseHero(); if (heroVideo) { heroVideo.classList.remove('is-on'); stage.classList.remove('has-film'); } } else setTimeout(playHero, 200);
    if (calm) {
      if (sun) sun.style.transform = '';
      stage.style.setProperty('--mx', '0'); stage.style.setProperty('--my', '0');
      if (ticket) ['--rx', '--ry'].forEach(k => ticket.style.setProperty(k, '0deg'));
    }
    measure();
    if (!silent) {
      root.classList.remove('calm-auto');
      if (inHero) scrollTo({ top: 0, behavior: 'instant' });
      else if (ref) scrollTo({ top: scrollY + ref.getBoundingClientRect().top - before, behavior: 'instant' });
      store.set('smh-calm', calm ? '1' : '0');
      if (!quiet) toast(calm ? L('Die Animationen sind angehalten.', 'Animations are paused.') : L('Die Animationen laufen wieder.', 'Animations are back on.'));
    }
    clockState.minute = -1; dirty = true;
  }
  /* Am Schalter auf dem Startbild wechselt die Beschriftung an Ort und Stelle; ein Hinweis läge dort über den Knöpfen */
  doc.addEventListener('click', e => { const b = e.target.closest('[data-calm-toggle]'); if (b) setCalm(!calm, false, b.classList.contains('hero__calm')); });

  /* ---------- Kopfzeile ---------- */
  let curNav = null;
  const NAVMAP = { erwartet: 'ueberblick' };
  function updateHead(y) {
    head.classList.toggle('is-stuck', y > 24);
    root.classList.toggle('at-top', y < vh * .45);
    const probe = y + 34;
    let t = 'night';
    for (const s of M.themes) if (probe >= s.y && probe < s.y + s.h) t = s.t;
    if (head.dataset.on !== t) head.dataset.on = t;
    const line = y + vh * .42;
    let id = '';
    for (const z of M.zones) if (line >= z.y) id = z.id;
    if (id === 'top') id = heroP > .52 ? 'film' : '';
    id = NAVMAP[id] || id;
    if (id !== curNav) {
      curNav = id;
      navLinks.forEach(a => { if (a.hash === '#' + id) a.setAttribute('aria-current', 'true'); else a.removeAttribute('aria-current'); });
    }
  }

  /* ---------- Zeitstrahl: die Uhr läuft mit dem Scrollen ---------- */
  const clockState = { minute: -1, idx: -1, lang: '' };
  const T0 = 18 * 60, T1 = 25 * 60;
  /* Handy und Tablet (die Uhr liegt als Leiste über den Fotos): Die Uhr zeigt die Zeit, die als Nächste unter ihr zu lesen ist,
     also die Uhrzeit unter dem obersten Foto, die noch nicht hinter der Leiste verschwunden ist. So stimmen die Uhr und die erste
     Bildunterschrift darunter immer überein, und beim Scrollen nach unten läuft die Zeit nur vorwärts.
     Rechner (die Uhr steht neben den Fotos): Sie zeigt die Zeit des obersten Fotos, das noch gut zur Hälfte zu sehen ist.
     Stehen mehrere nebeneinander, wandert sie beim Scrollen von links nach rechts durch die Reihe.
     Beim Wechsel läuft die Uhr kurz von der alten zur neuen Zeit (in frame()). */
  function updateClock(y) {
    const P = M.pts; if (!P.length || !hud || calm) return;
    if (y + vh < M.night[0] - 200 || y > M.night[1] + 200) return;
    const top = y + M.band, bot = y + vh, full = [];
    let idx = -1, best = 0;
    if (M.bandMode) {
      idx = P.length - 1;
      for (let i = 0; i < P.length; i++) { if (P[i].cap > top) { idx = i; break; } }
    } else {
    for (let i = 0; i < P.length; i++) {
      const hgt = P[i].bot - P[i].top, vis = Math.max(0, Math.min(P[i].bot, bot) - Math.max(P[i].top, top));
      if (vis <= 0) continue;
      if (vis >= hgt * .55) full.push(i);
      const a = vis * P[i].w; if (a >= best * .98) { idx = i; best = Math.max(best, a); }
    }
    if (full.length) {
      const t0 = P[full[0]].top, row = full.filter(i => Math.abs(P[i].top - t0) < 60);
      const hmax = Math.max.apply(null, row.map(i => P[i].bot - P[i].top)), room = Math.max(1, bot - top - hmax);
      idx = row[Math.min(row.length - 1, Math.floor(clamp(1 - (t0 - top) / room) * row.length))];
    }
    }
    if (idx < 0) idx = clockState.idx >= 0 ? clockState.idx : 0;
    clockState.target = P[idx].t;
    if (clockState.minute < 0) setClock(clockState.target);
    if (idx !== clockState.idx || clockState.lang !== lang) {
      clockState.idx = idx; clockState.lang = lang;
      const m = P[idx];
      hudChapter.textContent = lang === 'en' ? m.chEn : m.ch;
      night.style.setProperty('--amb1', m.c1); night.style.setProperty('--amb2', m.c2);
    }
  }
  function setClock(minute) {
    clockState.minute = minute;
    const hh = Math.floor(minute / 60) % 24, mm = minute % 60;
    hudH.textContent = String(hh).padStart(2, '0'); hudM.textContent = String(mm).padStart(2, '0');
    if (needle) needle.style.top = (clamp((minute - T0) / (T1 - T0)) * 100).toFixed(2) + '%';
    hud.classList.toggle('is-next', minute >= 1440);
  }
  function tickClock() {
    const d = clockState.target - clockState.minute;
    if (clockState.target === undefined || clockState.minute < 0 || !d) return;
    setClock(clockState.minute + Math.sign(d) * Math.max(1, Math.ceil(Math.abs(d) / 7)));
  }

  /* ---------- Morgen: die Sonne steigt ---------- */
  function updateDawn(y) {
    if (!dawn || calm) return;
    const f = clamp((y + vh - M.dawn[0]) / (M.dawn[1] + vh));
    sun.style.transform = 'translate3d(0,' + (lerp(34, -46, f)).toFixed(2) + '%,0)';
  }

  /* ---------- Lichtflecken der Spiegelkugel ---------- */
  const cv = $('.flecks'); let ctx = null, spots = [], sprites = [], fleckOn = false, fleckAlpha = 0, spin = 0, lastTs = 0, vel = 0;
  function makeSprite(rgb) {
    const c = doc.createElement('canvas'); c.width = c.height = 128; const g = c.getContext('2d');
    const grd = g.createRadialGradient(64, 64, 0, 64, 64, 64);
    grd.addColorStop(0, 'rgba(' + rgb + ',1)'); grd.addColorStop(.45, 'rgba(' + rgb + ',.55)'); grd.addColorStop(1, 'rgba(' + rgb + ',0)');
    g.fillStyle = grd; g.fillRect(0, 0, 128, 128); return c;
  }
  function initFlecks() {
    if (!cv || RMQ.matches) return;
    ctx = cv.getContext('2d');
    sprites = ['255,244,214', '253,120,190', '170,120,255', '120,170,255'].map(makeSprite);
    sizeFlecks();
  }
  function sizeFlecks() {
    if (!ctx) return;
    const dpr = vw < 720 ? 1 : Math.min(devicePixelRatio || 1, 1.5);
    cv.width = Math.round(vw * dpr); cv.height = Math.round(vh * dpr);
    ctx.setTransform(dpr, 0, 0, dpr, 0, 0);
    const n = vw < 720 ? 14 : 28; let seed = 7;
    const rnd = () => (seed = (seed * 16807) % 2147483647) / 2147483647;
    spots = Array.from({ length: n }, (_, i) => ({ a: rnd() * Math.PI * 2, rad: .28 + rnd() * 1.1, size: (vw < 720 ? 22 : 30) + rnd() * (vw < 720 ? 40 : 70), sp: .6 + rnd() * .9, al: .1 + rnd() * .18, k: i % sprites.length }));
  }
  function drawFlecks(ts) {
    if (!ctx) return;
    const dt = Math.min(.05, (ts - lastTs) / 1000 || 0); lastTs = ts;
    fleckAlpha += ((fleckOn ? 1 : 0) - fleckAlpha) * Math.min(1, dt * 2.2);
    if (fleckAlpha < .01 && !fleckOn) { if (cv.dataset.clean !== '1') { ctx.clearRect(0, 0, vw, vh); cv.dataset.clean = '1'; } return; }
    cv.dataset.clean = '0';
    vel *= Math.pow(.02, dt);
    spin += dt * (.05 + Math.min(1.2, Math.abs(vel) * .0012)) * (vel < 0 ? -1 : 1);
    ctx.clearRect(0, 0, vw, vh);
    ctx.globalCompositeOperation = 'lighter';
    const ox = vw * .5, oy = -vh * .32, Lx = Math.max(vw, 700) * .62, Ly = vh * 1.12;
    for (const s of spots) {
      const a = s.a + spin * s.sp;
      const x = ox + Math.cos(a) * s.rad * Lx, yy = oy + Math.abs(Math.sin(a)) * s.rad * Ly + s.rad * vh * .18;
      if (x < -120 || x > vw + 120 || yy > vh + 120) continue;
      ctx.globalAlpha = s.al * fleckAlpha;
      ctx.save(); ctx.translate(x, yy); ctx.rotate(Math.atan2(yy - oy, x - ox)); ctx.scale(1.55, 1);
      ctx.drawImage(sprites[s.k], -s.size / 2, -s.size / 2, s.size, s.size); ctx.restore();
    }
    ctx.globalAlpha = 1;
  }
  function updateFlecks(y) {
    if (!cv) return;
    const probe = y + vh * .5; let t = 'night';
    for (const s of M.themes) if (probe >= s.y && probe < s.y + s.h) t = s.t;
    const inHero = y < M.heroTop + M.heroLen + vh * .2;
    let quiet = false;                                   /* über den Fotos bleibt es ruhig */
    for (const z of M.quiet) if (y + vh * .8 > z[0] && y + vh * .2 < z[1]) quiet = true;
    const on = !calm && t === 'night' && !quiet && (!inHero || heroPe > .5) && !doc.hidden;
    if (on !== fleckOn) { fleckOn = on; cv.classList.toggle('is-on', on); }
  }

  /* ---------- Schleife ---------- */
  let lastY = -1;
  function frame(ts) {
    if (needsMeasure) measure();
    const y = scrollY;
    if (y !== lastY || dirty) {
      if (lastY >= 0) vel += (y - lastY) * 6;
      lastY = y; dirty = false;
      updateHero(y); updateHead(y); updateClock(y); updateDawn(y); updateFlecks(y);
    }
    tickClock(); drawFlecks(ts);
    requestAnimationFrame(frame);
  }
  addEventListener('resize', () => { needsMeasure = true; clearTimeout(sizeFlecks._t); sizeFlecks._t = setTimeout(() => { vw = root.clientWidth; vh = innerHeight; sizeFlecks(); }, 150); }, { passive: true });
  addEventListener('load', () => { needsMeasure = true; });
  if (doc.fonts && doc.fonts.ready) doc.fonts.ready.then(() => { needsMeasure = true; });
  if ('ResizeObserver' in window) new ResizeObserver(() => { needsMeasure = true; }).observe(doc.body);

  /* ---------- Bilder weich einblenden ---------- */
  $$('.m__pic img').forEach(img => {
    const done = () => img.classList.add('is-loaded');
    if (img.complete && img.naturalWidth) done(); else { img.addEventListener('load', done, { once: true }); img.addEventListener('error', done, { once: true }); }
  });

  /* ---------- Einblenden beim Scrollen ---------- */
  if ('IntersectionObserver' in window) {
    const io = new IntersectionObserver(es => es.forEach(e => { if (e.isIntersecting) { e.target.classList.add('is-in'); io.unobserve(e.target); } }), { rootMargin: '0px 0px 10% 0px', threshold: .01 });
    $$('.reveal, .origins, .route').forEach(el => io.observe(el));
    /* Plattenhüllen: auf Touch-Geräten fährt die Platte heraus, sobald die Hülle im Bild ist */
    if (!FINE) { const io2 = new IntersectionObserver(es => es.forEach(e => e.target.classList.toggle('is-play', e.isIntersecting)), { threshold: .75 }); $$('.sleeve').forEach(el => io2.observe(el)); }
  } else $$('.reveal').forEach(el => el.classList.add('is-in'));
  doc.addEventListener('visibilitychange', () => { dirty = true; });

  /* ---------- „Mehr Stimmen lesen“ auf dem Handy ---------- */
  doc.addEventListener('click', e => {
    const b = e.target.closest('[data-more]'); if (!b) return;
    root.classList.add('more-' + b.dataset.more); measure(); dirty = true;
  });

  /* ---------- Fragen und Wege: auf dem Handy zum Aufklappen, sonst offen ---------- */
  const faqMq = matchMedia('(max-width:720px)'), trvMq = matchMedia('(max-width:640px)');
  function faqInit() {
    $$('.faq>div').forEach((row, i) => {
      const b = $('button', row), open = !faqMq.matches || i < 3;
      row.classList.toggle('is-open', open);
      if (faqMq.matches) { b.setAttribute('aria-expanded', String(open)); b.removeAttribute('tabindex'); }
      else { b.removeAttribute('aria-expanded'); b.tabIndex = -1; }
    });
  }
  function trvInit() { $$('details[data-trv]').forEach(d => { d.open = !trvMq.matches || (lang === 'en' && /trv--(plane|hotel)/.test(d.className)); const sm = $('summary', d); if (trvMq.matches) sm.removeAttribute('tabindex'); else sm.tabIndex = -1; }); }
  const how = $('details[data-how]');
  function howInit() { if (how) how.open = !(faqMq.matches && ev.state === 'tba') || lang === 'en'; }
  faqInit(); trvInit(); howInit();
  faqMq.addEventListener('change', () => { faqInit(); howInit(); measure(); dirty = true; });
  trvMq.addEventListener('change', () => { trvInit(); measure(); dirty = true; });
  doc.addEventListener('click', e => {
    const b = e.target.closest('[data-faq]'); if (!b || !faqMq.matches) return;
    const row = b.closest('div'), open = !row.classList.contains('is-open');
    row.classList.toggle('is-open', open); b.setAttribute('aria-expanded', String(open)); measure(); dirty = true;
  });
  $$('details[data-trv]').forEach(d => d.addEventListener('toggle', () => { measure(); dirty = true; }));
  addEventListener('beforeprint', () => { $$('details[data-trv]').forEach(d => { d.open = true; }); if (how) how.open = true; });
  addEventListener('afterprint', () => { trvInit(); howInit(); });
  if (how) { how.addEventListener('toggle', () => { measure(); dirty = true; }); doc.addEventListener('click', e => { if (e.target.closest('a[href="#kartenkauf"]')) how.open = true; }); if (location.hash === '#kartenkauf') how.open = true; }

  /* ---------- Dialoge allgemein ----------
     Die Zurück-Taste (am iPhone das Wischen vom linken Rand) schließt ein offenes Fenster, statt die Seite zu verlassen:
     Beim Öffnen kommt ein Eintrag in den Verlauf, beim Schließen wird er wieder herausgenommen. */
  let histOn = false, histSkip = false, histWant = false, histAfter = null;
  const histPush = () => { try { history.pushState({ smh: 'fenster' }, ''); histOn = true; } catch (e) { /* Verlauf nicht verfügbar */ } };
  function show(d) {
    if (!d.open) d.showModal();
    if (histOn) return;
    if (histSkip) histWant = true; else histPush();
  }
  dialogs.forEach(d => d.addEventListener('close', () => setTimeout(() => {
    if (openDialog()) return;                                   /* es wurde nur zu einem anderen Fenster gewechselt */
    if (histOn) { histOn = false; histSkip = true; history.back(); }
    else if (!histSkip && histAfter) { const f = histAfter; histAfter = null; f(); }
  }, 0)));
  addEventListener('popstate', () => {
    if (histSkip) {                                             /* unser eigener Schritt zurück nach dem Schließen */
      histSkip = false;
      if (histWant && openDialog()) histPush();
      histWant = false;
      /* erst springen, wenn der Browser die alte Stelle wiederhergestellt hat (sonst bricht er den Sprung ab) */
      const f = histAfter; histAfter = null; if (f) setTimeout(f, 80);
      return;
    }
    if (histOn) { histOn = false; const od = openDialog(); if (od) od.close(); }
  });
  if (history.state && history.state.smh === 'fenster') { try { history.replaceState(null, ''); } catch (e) { /* egal */ } }
  /* Fenster schließen und danach zu einer Stelle auf der Seite springen (Menüpunkte, „Tickets“ im Film) */
  function goHash(href) {
    const t = doc.getElementById(href.slice(1)); if (!t) return;
    if (location.hash === href) t.scrollIntoView(); else location.hash = href;
  }
  function closeThen(d, fn) { histAfter = fn; d.close(); }
  doc.addEventListener('click', e => {
    const b = e.target.closest('[data-close]'); if (!b) return;
    const d = b.closest('dialog'), href = b.getAttribute('href') || '';
    if (href.charAt(0) === '#' && href.length > 1) { e.preventDefault(); closeThen(d, () => goHash(href)); } else d.close();
  });

  /* ---------- Film ---------- */
  function setTracks() {
    Array.from(cineVideo.textTracks || []).forEach(t => { t.mode = (lang === 'en' && t.language === 'en') ? 'showing' : 'disabled'; });
  }
  const cineWarn = $('.cine__warn', cine);
  function startFilm() { cineWarn.hidden = true; const p = cineVideo.play(); if (p && p.catch) p.catch(() => {}); }
  /* ask = erst fragen: bei angehaltenen Animationen und bei Direktlinks startet der Film nicht von selbst */
  function openFilm(ask, at) {
    /* „Film ansehen“ beginnt immer vorn, „Kerstin im Film sehen“ kurz vor ihrer Stelle */
    const to = at > 0 ? at : 0;
    const seek = () => { try { if (Math.abs(cineVideo.currentTime - to) > .4) cineVideo.currentTime = to; } catch (e) { /* noch nicht bereit */ } };
    if (cineVideo.readyState >= 1) seek(); else if (to) cineVideo.addEventListener('loadedmetadata', seek, { once: true });
    if (!cineVideo.getAttribute('src')) {
      /* Handys und Datensparmodus: kleine Fassung (rund 13 MB); große Bildschirme: 1080p; sonst 720p */
      const side = Math.min(screen.width, screen.height);
      cineVideo.src = cineVideo.dataset[side <= 520 || saveData ? 'xs' : side * (devicePixelRatio || 1) >= 1400 ? 'hd' : 'sd'];
    }
    const od = openDialog(); if (od && od !== cine) od.close();
    pauseHero(); setTracks();
    show(cine);
    if (ask || calm) { cineWarn.hidden = false; $('[data-film-play]', cine).focus(); } else startFilm();
  }
  function filmFull() {
    const v = cineVideo;
    const go = () => {
      try {
        if (v.requestFullscreen) v.requestFullscreen().then(() => { if (screen.orientation && screen.orientation.lock) screen.orientation.lock('landscape').catch(() => {}); }).catch(() => {});
        else if (v.webkitEnterFullscreen) v.webkitEnterFullscreen();
      } catch (e) { /* Vollbild nicht verfügbar */ }
    };
    if (v.readyState >= 1) go(); else { v.addEventListener('loadedmetadata', go, { once: true }); startFilm(); }
  }
  doc.addEventListener('click', e => { const b = e.target.closest('[data-film]'); if (b) { e.preventDefault(); openFilm(false, +b.dataset.filmAt || 0); } });
  $('[data-film-play]', cine).addEventListener('click', startFilm);
  $('[data-film-full]', cine).addEventListener('click', filmFull);
  cineVideo.addEventListener('play', () => { cineWarn.hidden = true; });
  cine.addEventListener('close', () => { cineVideo.pause(); playHero(); });

  /* ---------- Galerie: die Fotos der Premiere. Übersicht, Wischen, Zoomen, Teilen ---------- */
  const lbImg = $('.lb__stage img', lb), lbStage = $('.lb__stage', lb), lbCap = $('.lb__cap', lb), lbCount = $('.lb__count', lb), lbStrip = $('.lb__strip', lb), lbGrid = $('.lb__grid', lb), lbGridBtn = $('[data-lb-grid]', lb), lbSave = $('[data-lb-save]', lb);
  const G = JSON.parse($('#smh-gallery').textContent);
  const lbSay = $('.lb__say', lb);
  let gi = 0, built = '';
  const gsrc = (it, w) => G.dir + it.id + '-' + w + '.webp';
  const gcap = it => (lang === 'en' ? it.en : it.de);
  function buildAlbum() {
    built = lang;
    lbStrip.textContent = ''; lbGrid.textContent = '';
    G.items.forEach((it, k) => {
      const mk = () => { const b = doc.createElement('button'); b.type = 'button'; b.setAttribute('aria-label', it.t + ', ' + L(it.ad, it.ae)); b.innerHTML = '<img loading="lazy" decoding="async" alt="" width="420" height="315" src="' + gsrc(it, 420) + '">'; return b; };
      const s = mk(); s.addEventListener('click', () => showPhoto(k)); lbStrip.append(s);
      const g = mk(); const sp = doc.createElement('span'); sp.textContent = it.t; g.append(sp);
      if (it.h > it.w) g.classList.add('is-tall');
      g.addEventListener('click', () => { setGrid(false); showPhoto(k); const nx = $('.lb__nav--n', lb); if (nx) nx.focus({ preventScroll: true }); }); lbGrid.append(g);
    });
  }
  let lbTok = 0;
  function showPhoto(i) {
    const items = G.items; gi = (i + items.length) % items.length; const it = items[gi];
    const tok = ++lbTok, shown = () => { if (tok === lbTok) lbImg.classList.remove('is-wait'); };
    lbImg.classList.add('is-wait');
    lbImg.addEventListener('load', shown, { once: true }); lbImg.addEventListener('error', shown, { once: true }); setTimeout(shown, 2500);
    lbImg.removeAttribute('srcset');
    lbImg.width = it.w; lbImg.height = it.h;
    lbImg.sizes = '100vw';
    lbImg.srcset = it.s.map(w => gsrc(it, w) + ' ' + w + 'w').join(', ');
    lbImg.src = gsrc(it, it.s[Math.min(1, it.s.length - 1)]);
    lbImg.alt = L(it.ad, it.ae);
    if (lbImg.complete && lbImg.naturalWidth) shown();
    lbCap.textContent = '';
    const tm = doc.createElement('time'); tm.textContent = it.t; lbCap.append(tm);
    if (gcap(it)) lbCap.append(gcap(it));
    lbCount.textContent = (gi + 1) + ' / ' + items.length;
    if (lbSay) lbSay.textContent = L('Foto ' + (gi + 1) + ' von ' + items.length + ', ' + it.t + ' Uhr. ' + it.ad, 'Photo ' + (gi + 1) + ' of ' + items.length + ', ' + it.t + '. ' + it.ae);
    [lbStrip, lbGrid].forEach(box => Array.from(box.children).forEach((b, k) => { if (k === gi) b.setAttribute('aria-current', 'true'); else b.removeAttribute('aria-current'); }));
    const cur = lbStrip.children[gi]; if (cur && lbStrip.offsetWidth) lbStrip.scrollTo({ left: cur.offsetLeft - lbStrip.clientWidth / 2 + cur.offsetWidth / 2, behavior: 'instant' });
    const nx = items[(gi + 1) % items.length]; new Image().src = gsrc(nx, nx.s[Math.min(1, nx.s.length - 1)]);
    prepShare();
  }
  /* Das Foto selbst teilen und speichern: als JPEG, im Browser aus dem angezeigten Bild erzeugt */
  let shareFile = null, shareKey = '', prepT = 0;
  function jpegOf(it) {
    return new Promise((res, rej) => {
      const im = new Image();
      im.onload = () => {
        try {
          const c = doc.createElement('canvas'); c.width = im.naturalWidth; c.height = im.naturalHeight;
          c.getContext('2d').drawImage(im, 0, 0);
          c.toBlob(b => (b ? res(new File([b], 'soul-meets-heide-' + it.id + '.jpg', { type: 'image/jpeg' })) : rej(new Error('blob'))), 'image/jpeg', .9);
        } catch (e) { rej(e); }
      };
      im.onerror = rej; im.src = gsrc(it, it.s[0]);
    });
  }
  function prepShare() {
    clearTimeout(prepT); shareFile = null;
    if (FINE || !navigator.canShare || !lbSave) return;
    const it = G.items[gi], key = it.id; shareKey = key;
    prepT = setTimeout(() => jpegOf(it).then(f => { if (shareKey === key) shareFile = f; }, () => {}), 700);
  }
  function setGrid(on) {
    lb.classList.toggle('is-grid', on); lbGrid.hidden = !on; lbGridBtn.setAttribute('aria-pressed', String(on));
    if (on) { const cur = lbGrid.children[gi]; if (cur) { cur.scrollIntoView({ block: 'center', behavior: 'instant' }); cur.focus({ preventScroll: true }); } }
  }
  function openLb(id, grid) {
    if (built !== lang) buildAlbum();
    show(lb);
    showPhoto(Math.max(0, G.items.findIndex(g => g.id === id)));
    setGrid(!!grid);
  }
  doc.addEventListener('click', e => { const b = e.target.closest('[data-lb]'); if (b) openLb(b.dataset.lb, b.hasAttribute('data-lb-grid-open')); });
  lbGridBtn.addEventListener('click', () => setGrid(!lb.classList.contains('is-grid')));
  $('.lb__nav--p', lb).addEventListener('click', () => showPhoto(gi - 1));
  $('.lb__nav--n', lb).addEventListener('click', () => showPhoto(gi + 1));
  lb.addEventListener('keydown', e => { if (lb.classList.contains('is-grid')) return; if (e.key === 'ArrowLeft') showPhoto(gi - 1); if (e.key === 'ArrowRight') showPhoto(gi + 1); });
  lbStage.addEventListener('click', e => { if (e.target === lbStage) lb.close(); });
  $('[data-lb-share]', lb).addEventListener('click', () => {
    const it = G.items[gi], data = { title: 'Soul meets Heide', text: L('Foto von der Premiere, ' + it.t + ' Uhr. ', 'Photo from Vol. I, ' + it.t + '. ') + (gcap(it) ? gcap(it) + ' ' : '') + 'Soul meets Heide', url: BASE + '?bild=' + it.id + LQ(false) };
    if (shareFile && shareKey === it.id && navigator.canShare({ files: [shareFile] }))
      navigator.share({ files: [shareFile], title: data.title, text: data.text + ' ' + data.url }).catch(e => { if (!e || e.name !== 'AbortError') shareIt(data); });
    else shareIt(data);
  });
  if (lbSave) lbSave.addEventListener('click', () => {
    jpegOf(G.items[gi]).then(f => {
      const a = doc.createElement('a'), u = URL.createObjectURL(f); a.href = u; a.download = f.name; lb.append(a); a.click(); a.remove();
      setTimeout(() => URL.revokeObjectURL(u), 5000);
      toast(L('Das Foto ist gespeichert und liegt bei euren Downloads.', 'The photo is saved. You will find it in your downloads.'));
    }, () => toast(L('Das Speichern hat nicht geklappt. Haltet das Foto stattdessen lange gedrückt.', 'Saving did not work. Press and hold the photo instead.')));
  });
  /* Wischen (ein Finger, nicht gezoomt) */
  const touches = new Set(); let sx = null, sy = 0, multi = false;
  const zoomed = () => !!(window.visualViewport && visualViewport.scale > 1.02);
  lbStage.addEventListener('pointerdown', e => { touches.add(e.pointerId); if (touches.size > 1) multi = true; else { multi = false; sx = e.clientX; sy = e.clientY; } });
  lbStage.addEventListener('pointerup', e => {
    touches.delete(e.pointerId); if (touches.size) return;
    if (sx === null || multi || zoomed()) { sx = null; return; }
    const dx = e.clientX - sx, dy = e.clientY - sy; sx = null;
    if (Math.abs(dx) > 50 && Math.abs(dx) > Math.abs(dy) * 1.4) showPhoto(gi + (dx < 0 ? 1 : -1));
  });
  lbStage.addEventListener('pointercancel', e => { touches.delete(e.pointerId); sx = null; });
  if (window.visualViewport) visualViewport.addEventListener('resize', () => lb.classList.toggle('is-zoomed', zoomed()));

  /* ---------- Menü ---------- */
  const menuLinks = $$('.menu__list a', menu);
  $('.head__menu').addEventListener('click', () => {
    /* markiert den Abschnitt, in dem man gerade ist */
    const probe = scrollY + vh * .35; let cur = '';
    menuLinks.forEach(a => { const t = doc.getElementById(a.hash.slice(1)); if (t && t.offsetParent !== null && pageY(t) <= probe) cur = a.hash; });
    menuLinks.forEach(a => { if (a.hash === cur) a.setAttribute('aria-current', 'true'); else a.removeAttribute('aria-current'); });
    show(menu);
    const c = cur && menuLinks.find(a => a.hash === cur); if (c) c.focus({ preventScroll: false });
  });
  $$('a', menu).forEach(a => a.addEventListener('click', e => {
    if (a.hasAttribute('data-film')) return;                    /* der Film schließt das Menü selbst */
    const href = a.getAttribute('href') || '';
    if (href.charAt(0) === '#' && href.length > 1) { e.preventDefault(); closeThen(menu, () => goHash(href)); } else menu.close();
  }));

  /* ---------- Bescheid-Fenster ---------- */
  const aForm = $('[data-alarm-form]', sheet), aMail = $('[data-alarm-ways]', sheet), aDone = $('[data-alarm-done]', sheet);
  const endpoint = CFG.alert && CFG.alert.endpoint;
  const demoForm = !endpoint && params.get('preview') === 'signup';     /* zeigt das Eingabefeld, ohne etwas zu senden */
  const useForm = !!endpoint || demoForm;
  function openAlarm() {
    const od = openDialog(); if (od && od !== sheet) od.close();
    aDone.hidden = true; aForm.hidden = !useForm; aMail.hidden = useForm;
    const err = $('.sheet__err', aForm); if (err) err.hidden = true;
    show(sheet);
    sheet.scrollTop = 0; const card = $('.sheet__card', sheet); if (card) card.scrollTop = 0;
  }
  doc.addEventListener('click', e => { const b = e.target.closest('[data-alarm]'); if (b) { e.preventDefault(); openAlarm(); } });
  sheet.addEventListener('click', e => { if (e.target === sheet) sheet.close(); });
  const sheetMore = $('.sheet__more', sheet);
  if (sheetMore) sheetMore.addEventListener('toggle', () => { if (sheetMore.open) $('summary', sheetMore).scrollIntoView({ block: 'start', behavior: calm ? 'auto' : 'smooth' }); });
  $$('[data-alarm-sent]', sheet).forEach(a => a.addEventListener('click', () => setTimeout(() => { aDone.hidden = false; }, 600)));
  /* Kalender-Abo: Android-Geräte öffnen Google Kalender, alle anderen das Kalenderprogramm des Geräts */
  const calBtn = $('[data-cal]', sheet);
  if (calBtn && /Android/i.test(navigator.userAgent)) { calBtn.href = calBtn.dataset.gcal; calBtn.target = '_blank'; calBtn.rel = 'noopener'; const n = $('[data-cal-android]', sheet); if (n) n.hidden = false; }
  /* Die E-Mail steht auf jedem Gerät zuerst: Sie ist der Weg, der wirklich Bescheid gibt. Der Kalender folgt als stille Ergänzung. */
  aForm.addEventListener('submit', e => {
    e.preventDefault();
    const input = $('input', aForm), err = $('.sheet__err', aForm), btn = $('.sheet__send', aForm), v = input.value.trim();
    if (!/^[^\s@]+@[^\s@]+\.[^\s@]+$/.test(v)) { err.textContent = L('Bitte seht euch die E-Mail-Adresse noch einmal an.', 'Please check the email address.'); err.hidden = false; input.focus(); return; }
    err.hidden = true;
    const done = () => { $('.sheet__row', aForm).hidden = true; btn.hidden = true; $$('label', aForm).forEach(l => { l.hidden = true; l.style.display = 'none'; }); $('.sheet__fine', aForm).hidden = true; $('.sheet__ok2', aForm).hidden = false; $('.sheet__demo', aForm).hidden = !demoForm; };
    if (demoForm) { done(); return; }
    btn.disabled = true;
    fetch(endpoint, { method: 'POST', headers: { 'Content-Type': 'application/json', Accept: 'application/json' }, body: JSON.stringify(Object.assign({ email: v, lang, future: !!(aForm.elements.future && aForm.elements.future.checked), subject: 'Bitte Bescheid geben: Soul meets Heide' }, CFG.alert.extraFields || {})) })
      .then(r => { if (!r.ok) throw new Error(String(r.status)); done(); })
      .catch(() => { err.textContent = L('Das hat gerade nicht geklappt. Bitte nehmt die E-Mail hier unten.', 'That did not work just now. Please use the email below.'); err.hidden = false; aMail.hidden = false; })
      .then(() => { btn.disabled = false; });
  });

  /* ---------- Teilen, Kopieren, Kalender ---------- */
  function copyText(text, msg) {
    const ok = () => toast(msg);
    const old = () => {
      const ta = doc.createElement('textarea'); ta.value = text; ta.setAttribute('readonly', ''); ta.style.cssText = 'position:fixed;left:-999px;top:0;opacity:0';
      (openDialog() || doc.body).append(ta); ta.select(); let done = false;
      try { done = doc.execCommand('copy'); } catch (e) { /* nicht erlaubt */ }
      ta.remove(); if (done) ok(); else toast(text);
    };
    if (navigator.clipboard && navigator.clipboard.writeText) navigator.clipboard.writeText(text).then(ok, old); else old();
  }
  function shareIt(data) {
    const sep = data.text && data.text.indexOf('\n') >= 0 ? '\n' : ' ';
    const copy = () => copyText((data.text ? data.text + sep : '') + data.url, L('Text und Link sind kopiert. Ihr könnt sie jetzt in WhatsApp oder eine E-Mail einfügen.', 'Text and link are copied. You can now paste them into WhatsApp or an email.'));
    /* Handy und Tablet: Teilen-Menü des Geräts. Am Rechner (und wenn das Menü fehlt): Text und Link kopieren */
    if (navigator.share && !FINE) navigator.share(data).catch(e => { if (!e || e.name !== 'AbortError') copy(); }); else copy();
  }
  /* Infos für Freunde: kurze Zeilen, damit sie in WhatsApp gut lesbar sind */
  function infoText() {
    const where = [ev.venue, ev.city].filter(Boolean).join(', ');
    const lu = ev.lineup || {}, live = (lu.live || []).join(' · ') + ((lu.feat || []).length && (lu.live || []).length ? L(' mit ', ' with ') + lu.feat.join(', ') : '');
    const eb = CFG.history && CFG.history.vol2EarlyBird;
    const hotel = L('• Hotel: Heide Hotel Reinstorf, Stichwort „Soul meets Heide“, Tel. 04137 8090', '• Hotel: Heide Hotel Reinstorf, keyword “Soul meets Heide”, phone +49 4137 8090');
    const bus = L('• Bus ab Hotel: 20 Uhr hin, 2 Uhr zurück, 10 € pro Person für beide Fahrten', '• Bus from the hotel: out at 8 pm, back at 2 am, €10 per person, there and back');
    const btix = L('• Bustickets: zwischen 19 und 20 Uhr in der Hotellobby', '• Bus tickets: between 7 and 8 pm in the hotel lobby');
    let lines;
    if (ev.state !== 'tba' && ev.date) {
      const pn = lang === 'en' ? ev.priceNote_en : ev.priceNote_de;
      lines = [
        'Soul meets Heide ' + ev.edition,
        fmtDate(ev.date) + (where ? ' · ' + where : ''),
        live ? 'Live: ' + live : '',
        L('Tickets gibt es nur im Vorverkauf, nicht an der Abendkasse', 'Tickets are only sold in advance, not on the door') + (ev.priceFrom ? L(' · ab ' + ev.priceFrom + ' €', ' · from €' + ev.priceFrom) + (pn ? ' (' + pn + ')' : '') : ''),
        '',
        L('So war es 2026:', 'How it was in 2026:'), hotel, bus, btix,
        '',
        L('Tickets und alles Weitere:', 'Tickets and everything else:')
      ].filter((l, i, a) => l !== '' || (i > 0 && a[i - 1] !== ''));
    } else lines = [
      L('Soul meets Heide, Lüneburgs Soul Night: ein Abend zum Tanzen mit Soul, Funk und Disco, mit Live-Act und DJs.', 'Soul meets Heide, Lüneburg’s Soul Night near Hamburg: a night of dancing to soul, funk and disco, with a live act and DJs.'),
      L('Bisher live: D-Train (2025), The British Collective (2026)', 'Live so far: D-Train (2025), The British Collective (2026)'),
      L('Der Film vom letzten Mal (knapp zwei Minuten): ', 'The film of the last one (just under two minutes): ') + BASE + '?film=1' + LQ(false),
      '',
      L('Der dritte Abend (Vol. III) hat noch keinen Termin, bucht also bitte noch nichts. Bisher war es ein Freitag oder Samstag im Oktober. So war es 2026:', 'The third night (Vol. III) has no date yet, so please do not book anything yet. So far it has been a Friday or Saturday in October. This is how it was in 2026:'),
      L('• Ort: Event-Fabrik Bardowick bei Lüneburg', '• Venue: Event-Fabrik Bardowick near Lüneburg'),
      L('• Tickets: nur im Vorverkauf, nicht an der Abendkasse', '• Tickets: only in advance, not on the door') + (eb ? L(' (Early Bird 2026: ' + eb + ' €)', ' (early bird 2026: €' + eb + ')') : ''),
      hotel, bus, btix,
      '',
      L('Alles Weitere steht hier:', 'Everything else is here:')
    ];
    return lines.join('\n').replace(/\u2011/g, '-');
  }
  doc.addEventListener('click', e => {
    const b = e.target.closest('[data-share]'); if (!b) return;
    const kind = b.dataset.share;
    if (kind === 'film') shareIt({ title: 'Soul meets Heide', text: L('Der Film von Soul meets Heide Vol. II (knapp zwei Minuten):', 'The film of Soul meets Heide Vol. II (just under two minutes):'), url: BASE + '?film=1' + LQ(false) });
    else if (kind === 'infos') shareIt({ title: 'Soul meets Heide', text: infoText(), url: BASE + LQ(true) + (ev.state !== 'tba' && ev.date ? '#tickets' : '') });
    else shareIt({ title: 'Soul meets Heide', text: L('Soul meets Heide, Lüneburgs Soul Night. Schaut mal:', 'Soul meets Heide, Lüneburg’s Soul Night. Have a look:'), url: BASE + LQ(true) });
  });
  doc.addEventListener('click', e => { const b = e.target.closest('[data-copy]'); if (b) copyText(b.dataset.copy, b.dataset.copyMsg || L('Adresse kopiert.', 'Address copied.')); });
  doc.addEventListener('click', e => { if (e.target.closest('[data-print]')) print(); });
  /* Story-Bilder: auf Handy und Tablet über das Teilen-Menü (so landen sie in der Fotos-App), sonst als Download */
  doc.addEventListener('click', e => {
    const a = e.target.closest('[data-story]'); if (!a || FINE || !navigator.canShare || !window.File) return;
    e.preventDefault();
    fetch(a.href).then(r => r.blob()).then(b => {
      const f = new File([b], a.getAttribute('download') || 'soul-meets-heide.jpg', { type: 'image/jpeg' });
      if (!navigator.canShare({ files: [f] })) throw new Error('share');
      return navigator.share({ files: [f] });
    }).catch(err => { if (!err || err.name !== 'AbortError') location.href = a.href; });
  });
  $$('[data-ics]').forEach(b => b.addEventListener('click', () => {
    if (!ev.date) return;
    const d = ev.date.replace(/-/g, ''), nx = new Date(ev.date + 'T12:00:00'); nx.setDate(nx.getDate() + 1);
    const d2 = nx.toISOString().slice(0, 10).replace(/-/g, '');
    const esc = t => String(t || '').replace(/[,;]/g, m => '\\' + m);
    const ics = ['BEGIN:VCALENDAR', 'VERSION:2.0', 'PRODID:-//Soul meets Heide//DE', 'BEGIN:VEVENT', 'UID:smh-' + d + '@soulmeetsheide.com', 'DTSTAMP:' + new Date().toISOString().replace(/[-:]/g, '').slice(0, 15) + 'Z',
      'DTSTART;VALUE=DATE:' + d, 'DTEND;VALUE=DATE:' + d2, 'SUMMARY:' + esc('Soul meets Heide ' + ev.edition), 'LOCATION:' + esc([ev.venue, ev.city].filter(Boolean).join(', ').replace(/\u2011/g, '-')), 'URL:' + BASE, 'END:VEVENT', 'END:VCALENDAR'].join('\r\n');
    const a = doc.createElement('a'); a.href = URL.createObjectURL(new Blob([ics], { type: 'text/calendar' })); a.download = 'soul-meets-heide.ics'; doc.body.append(a); a.click(); a.remove();
    toast(L('Der Kalendereintrag ist geladen.', 'The calendar entry has been downloaded.'));
  }));

  /* ---------- Ticket: Kippen + Schimmer ---------- */
  if (ticket && FINE) {
    const host = ticket.parentElement;
    host.addEventListener('pointermove', e => {
      if (calm) return;
      const r = ticket.getBoundingClientRect(), x = (e.clientX - r.left) / r.width, yy = (e.clientY - r.top) / r.height;
      ticket.style.setProperty('--ry', ((x - .5) * 16).toFixed(2) + 'deg'); ticket.style.setProperty('--rx', ((.5 - yy) * 12).toFixed(2) + 'deg');
      ticket.style.setProperty('--mx', (x * 100).toFixed(1) + '%'); ticket.style.setProperty('--my', (yy * 100).toFixed(1) + '%');
    });
    host.addEventListener('pointerleave', () => { ['--rx', '--ry'].forEach(k => ticket.style.setProperty(k, '0deg')); ticket.style.setProperty('--mx', '50%'); ticket.style.setProperty('--my', '50%'); });
  }

  /* ---------- Ticketshop (Eventim Light): lädt bei jedem Besuch erst nach Klick ---------- */
  const shop = $('.shop');
  function loadShop() {
    if (!shop || shop.classList.contains('is-open')) return;
    const acc = ev.eventim.account, fr = $('.shop__frame', shop);
    const f = doc.createElement('iframe');
    f.id = f.name = 'eventim-light-iframe-v2-' + acc;
    f.src = 'https://www.eventim-light.com/de/a/' + acc + '/iframe/';
    f.title = 'Eventim Light Ticketshop'; f.width = '100%';
    f.setAttribute('scrolling', 'no'); f.setAttribute('frameborder', '0'); f.dataset.scroll = 'true'; f.dataset.scrollOffsetY = '0';
    fr.append(f);
    const s = doc.createElement('script'); s.src = 'https://www.eventim-light.com/de/a/' + acc + '/public/iframe/el-shop.js'; fr.append(s);
    shop.classList.add('is-open'); needsMeasure = true;
  }
  $$('[data-shop-load]').forEach(b => b.addEventListener('click', loadShop));

  /* ---------- News: lange Beiträge aufklappen ---------- */
  $$('.post__more').forEach(b => b.addEventListener('click', () => {
    const body = b.previousElementSibling; const open = body.classList.toggle('is-clamped') === false;
    b.textContent = open ? L('Weniger', 'Less') : L('Weiterlesen', 'Read more'); b.setAttribute('aria-expanded', String(open)); needsMeasure = true;
  }));
  function fitPosts() { $$('.post__body.is-clamped').forEach(el => { const more = el.nextElementSibling; if (more && more.classList.contains('post__more')) more.hidden = el.scrollHeight <= el.clientHeight + 2; }); }

  /* ---------- Hero: leichte Tiefe unter dem Mauszeiger ---------- */
  if (FINE) {
    let tx = 0, ty = 0, mx = 0, my = 0, raf = 0;
    const step = () => { mx += (tx - mx) * .08; my += (ty - my) * .08; stage.style.setProperty('--mx', mx.toFixed(3)); stage.style.setProperty('--my', my.toFixed(3)); raf = Math.abs(tx - mx) + Math.abs(ty - my) > .002 ? requestAnimationFrame(step) : 0; };
    stage.addEventListener('pointermove', e => { if (calm) return; tx = (e.clientX / vw - .5) * 2; ty = (e.clientY / vh - .5) * 2; if (!raf) raf = requestAnimationFrame(step); }, { passive: true });
  }

  /* ---------- Start ---------- */
  const flag = $('.preview-flag:not(.preview-flag--signup)'); if (flag) flag.hidden = root.dataset.preview !== '1';
  const flag2 = $('.preview-flag--signup'); if (flag2) flag2.hidden = !demoForm;
  applyLang(true);
  if (calm) { setCalm(true, true); if (savedCalm === null && params.get('calm') !== '1') root.classList.add('calm-auto'); }
  initFlecks();
  measure();
  updateHero(scrollY);
  stage.classList.add('is-ready');
  fitPosts();
  requestAnimationFrame(frame);
  /* Direktlinks: ?film=1, ?bild=2119b (ältere Links mit „a-“ davor gehen weiter), ?alarm=1 */
  if (params.get('film') === '1') openFilm(true);
  const deep = (params.get('bild') || '').replace(/^a-/, '');
  if (deep && G.items.some(x => x.id === deep)) openLb(deep);
  if ((params.get('alarm') === '1' || demoForm) && ev.state === 'tba') openAlarm();
})();
