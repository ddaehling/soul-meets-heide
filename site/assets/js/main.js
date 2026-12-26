/* Soul meets Heide — Interaktion. Kein Framework, keine Fremdserver.
   Bausteine: Sprache · Zustand · Hero-Portal · Kopfzeile · Manifest · Zeitstrahl-Uhr · Lichtflecken ·
              Film · Galerie · Tickets · Kleinigkeiten */
(() => {
  'use strict';
  const doc = document, root = doc.documentElement;
  root.classList.remove('no-js');
  const $ = (s, c = doc) => c.querySelector(s);
  const $$ = (s, c = doc) => Array.from(c.querySelectorAll(s));
  const clamp = (v, a = 0, b = 1) => Math.min(b, Math.max(a, v));
  const lerp = (a, b, t) => a + (b - a) * t;
  const easeIO = t => (t < .5 ? 4 * t * t * t : 1 - Math.pow(-2 * t + 2, 3) / 2);
  const RM = matchMedia('(prefers-reduced-motion: reduce)').matches;
  const store = {
    get(k) { try { return localStorage.getItem(k); } catch (e) { return null; } },
    set(k, v) { try { localStorage.setItem(k, v); } catch (e) { /* privat-Modus */ } }
  };
  const params = new URLSearchParams(location.search);

  /* ---------- Zustand der Ausgabe (Termin folgt / Vorverkauf) ---------- */
  const CFG = JSON.parse($('#smh-config').textContent);
  let ev = CFG.event;
  if (params.get('preview') === 'onsale') { ev = Object.assign({}, CFG.event, CFG.preview); root.dataset.preview = '1'; }
  root.dataset.state = ev.state;

  /* ---------- Sprache ---------- */
  const ATTRS = ['aria-label', 'alt', 'title', 'href', 'content'];
  let lang = params.get('lang') || store.get('smh-lang') || ((navigator.language || 'de').toLowerCase().startsWith('de') ? 'de' : 'en');
  if (lang !== 'en') lang = 'de';
  const i18nEls = $$('[data-en]');
  i18nEls.forEach(el => { el.dataset.de = el.innerHTML; });
  const i18nAttr = [];
  ATTRS.forEach(a => $$('[data-en-' + a + ']').forEach(el => i18nAttr.push([el, a, el.getAttribute(a), el.getAttribute('data-en-' + a)])));
  const L = (de, en) => (lang === 'en' ? en : de);

  function fmtDate(iso, style) {
    if (!iso) return '';
    const d = new Date(iso + 'T12:00:00');
    const loc = lang === 'en' ? 'en-GB' : 'de-DE';
    if (style === 'short') return new Intl.DateTimeFormat(loc, { day: 'numeric', month: 'short', year: 'numeric' }).format(d);
    return new Intl.DateTimeFormat(loc, { weekday: 'long', day: 'numeric', month: 'long', year: 'numeric' }).format(d);
  }
  function bind() {
    const map = {
      edition: ev.edition,
      'date-long': ev.date ? fmtDate(ev.date) : L('Termin folgt', 'Date to be announced'),
      'date-short': ev.date ? fmtDate(ev.date, 'short') : L('Termin folgt', 'Date TBA'),
      venue: ev.venue || L('Ort folgt', 'Venue TBA'),
      city: ev.city || '',
      doors: ev.doors ? L(ev.doors + ' Uhr', ev.doors) : '–',
      price: ev.priceFrom ? L('ab ' + ev.priceFrom + ' €', 'from €' + ev.priceFrom) : L('folgt', 'TBA'),
      live: (ev.lineup && ev.lineup.live || []).join(' · '),
      djs: (ev.lineup && ev.lineup.djs || []).join(' · '),
      motto: ev.motto || ''
    };
    if (ev.date) {
      const days = Math.ceil((new Date(ev.date + 'T20:00:00') - Date.now()) / 864e5);
      map.countdown = days > 1 ? L('Noch ' + days + ' Tage', days + ' days to go') : days === 1 ? L('Morgen!', 'Tomorrow!') : days === 0 ? L('Heute Nacht!', 'Tonight!') : '';
    } else map.countdown = '';
    $$('[data-bind]').forEach(el => { const v = map[el.dataset.bind]; if (v !== undefined) el.textContent = v; el.hidden = v === ''; });
  }
  function splitWords() {
    $$('[data-words]').forEach(el => {
      let i = 0;
      const walk = node => {
        Array.from(node.childNodes).forEach(n => {
          if (n.nodeType === 3) {
            const frag = doc.createDocumentFragment();
            n.textContent.split(/(\s+)/).forEach(part => {
              if (!part) return;
              if (/^\s+$/.test(part)) { frag.append(' '); return; }
              const s = doc.createElement('span'); s.className = 'w'; s.textContent = part; s.dataset.i = i++; frag.append(s);
            });
            n.replaceWith(frag);
          } else if (n.nodeType === 1) walk(n);
        });
      };
      walk(el); el._n = i;
    });
  }
  function applyLang(first) {
    root.lang = lang;
    i18nEls.forEach(el => { el.innerHTML = lang === 'en' ? el.dataset.en : el.dataset.de; });
    i18nAttr.forEach(([el, a, de, en]) => el.setAttribute(a, lang === 'en' ? en : de));
    $$('.lang button').forEach(b => b.setAttribute('aria-pressed', String(b.dataset.lang === lang)));
    bind(); splitWords();
    if (!first) { store.set('smh-lang', lang); needsMeasure = true; clockState.minute = -1; }
  }
  doc.addEventListener('click', e => {
    const b = e.target.closest('.lang button');
    if (b && b.dataset.lang !== lang) { lang = b.dataset.lang; applyLang(false); }
  });

  /* ---------- Messen ---------- */
  let vw = innerWidth, vh = innerHeight, needsMeasure = true, dirty = true;
  const head = $('.head');
  const hero = $('.hero'), stage = $('.hero__stage'), rec = $('.hero__record'), film = $('.film'), heroContent = $('.hero__content');
  const heroVideo = $('.hero__portal video');
  const themed = $$('[data-theme]');
  const navLinks = $$('.head__nav a[href^="#"]');
  const navTargets = navLinks.map(a => $(a.getAttribute('href')));
  const manifest = $('[data-words]');
  const night = $('.night'), hudClock = $('.hud__clock'), hudH = $('.hud__h'), hudM = $('.hud__m'), hudChapter = $('.hud__chapter'), needle = $('.hud__needle');
  const moments = $$('.m[data-t]').map(el => ({ el, t: +el.dataset.t, ch: el.dataset.ch, chEn: el.dataset.chEn, c1: el.style.getPropertyValue('--c1'), c2: el.style.getPropertyValue('--c2'), y: 0 }));
  const dawn = $('.dawn'), sun = $('.dawn__sun');
  let M = { r0: 0, cy: 0, Rc: 0, vs0: 1, vy0: 0, heroTop: 0, heroLen: 1, themes: [], nav: [], man: [0, 1], night: [0, 0], dawn: [0, 1], strip: [0, 1, 0], tix: [0, 1], docH: 0 };
  const pageY = el => el.getBoundingClientRect().top + scrollY;

  function measure() {
    vw = doc.documentElement.clientWidth; vh = innerHeight;
    const sh = stage.clientHeight;
    M.r0 = rec.offsetWidth / 2; M.cy = rec.offsetTop;
    M.Rc = Math.hypot(vw / 2, Math.max(M.cy, sh - M.cy)) + 6;
    const dispH = Math.max(sh, vw * 9 / 16);                 /* dargestellte Videohöhe bei "cover" */
    M.vs0 = Math.min(1, (2.3 * M.r0) / dispH);
    M.vy0 = (M.cy - sh / 2) + dispH * M.vs0 * .07;
    M.heroTop = pageY(hero); M.heroLen = Math.max(1, hero.offsetHeight - sh);
    M.themes = themed.map(el => ({ y: pageY(el), h: el.offsetHeight, t: el.dataset.theme }));
    M.nav = navTargets.map(el => (el ? pageY(el) : 1e9));
    if (manifest) { const y = pageY(manifest); M.man = [y, y + manifest.offsetHeight]; }
    moments.forEach(m => { const r = m.el.getBoundingClientRect(); m.y = r.top + scrollY + r.height / 2; });
    if (night) M.night = [pageY(night), pageY(night) + night.offsetHeight];
    if (dawn) M.dawn = [pageY(dawn), dawn.offsetHeight];
    if (stripEl) M.strip = [pageY(stripEl), stripEl.offsetHeight, Math.max(0, stripTrack.scrollWidth - vw)];
    if (tixEl) M.tix = [pageY(tixEl), tixEl.offsetHeight];
    M.docH = doc.documentElement.scrollHeight;
    needsMeasure = false; dirty = true;
  }

  /* ---------- Hero: die Platte öffnet sich zum Film ---------- */
  let heroP = 0, heroPe = 0;
  function updateHero(y) {
    const p = clamp((y - M.heroTop) / M.heroLen);
    const pe = easeIO(clamp((p - .03) / .64));
    heroP = p; heroPe = pe;
    const r = lerp(M.r0, M.Rc, pe);
    const s = stage.style;
    s.setProperty('--p', p.toFixed(4));
    s.setProperty('--pe', pe.toFixed(4));
    s.setProperty('--r', r.toFixed(1) + 'px');
    s.setProperty('--rs', (r / M.r0).toFixed(4));
    /* Video: in der kleinen Platte ganz zu sehen, wächst beim Öffnen auf Bildschirmgröße */
    const vs = lerp(M.vs0, 1, pe);
    s.setProperty('--vs', vs.toFixed(4));
    s.setProperty('--vy', (M.vy0 * (1 - pe)).toFixed(1) + 'px');
    s.setProperty('--night-o', clamp(pe * 1.6).toFixed(3));
    s.setProperty('--ui-o', clamp(1 - pe * 3.4).toFixed(3));
    const fo = clamp((p - .64) / .14);
    s.setProperty('--film-o', fo.toFixed(3));
    film.classList.toggle('is-live', fo > .55);
    const hid = pe > .32;
    if (heroContent._hid !== hid) { heroContent._hid = hid; heroContent.style.visibility = hid ? 'hidden' : 'visible'; heroContent.inert = hid; }
    const live = fo >= .55;
    if (film._live !== live) { film._live = live; film.setAttribute('aria-hidden', String(!live)); film.inert = !live; }
  }

  /* ---------- Kopfzeile ---------- */
  function updateHead(y) {
    head.classList.toggle('is-stuck', y > 24);
    const probe = y + 34;
    let t = 'night';
    for (const s of M.themes) if (probe >= s.y && probe < s.y + s.h) t = s.t;
    if (head.dataset.on !== t) head.dataset.on = t;
    const line = y + vh * .38;
    let cur = -1;
    M.nav.forEach((ny, i) => { if (line >= ny) cur = i; });
    navLinks.forEach((a, i) => { if ((a.getAttribute('aria-current') === 'true') !== (i === cur)) a.setAttribute('aria-current', String(i === cur)); });
  }

  /* ---------- Manifest: Worte leuchten beim Lesen auf ---------- */
  let manLit = -1;
  function updateManifest(y) {
    if (!manifest || !manifest._n) return;
    const start = M.man[0] - vh * .82, end = M.man[1] - vh * .42;
    const n = Math.round(clamp((y - start) / Math.max(1, end - start)) * manifest._n);
    if (n === manLit) return; manLit = n;
    $$('.w', manifest).forEach(w => w.classList.toggle('on', +w.dataset.i < n));
  }

  /* ---------- Zeitstrahl: die Uhr läuft mit dem Scrollen ---------- */
  const clockState = { minute: -1, idx: -1 };
  const T0 = 18 * 60, T1 = 25 * 60;
  function updateClock(y) {
    if (!moments.length) return;
    if (y + vh < M.night[0] - 200 || y > M.night[1] + 200) return;
    const ref = y + vh * .52;
    let t, idx;
    if (ref <= moments[0].y) { t = moments[0].t; idx = 0; }
    else if (ref >= moments[moments.length - 1].y) { t = moments[moments.length - 1].t; idx = moments.length - 1; }
    else {
      for (let i = 0; i < moments.length - 1; i++) {
        const a = moments[i], b = moments[i + 1];
        if (ref >= a.y && ref < b.y) { const f = b.y === a.y ? 0 : (ref - a.y) / (b.y - a.y); t = lerp(a.t, b.t, f); idx = f < .5 ? i : i + 1; break; }
      }
    }
    const minute = Math.floor(t);
    if (minute !== clockState.minute) {
      clockState.minute = minute;
      const hh = Math.floor(minute / 60) % 24, mm = minute % 60;
      hudH.textContent = String(hh).padStart(2, '0'); hudM.textContent = String(mm).padStart(2, '0');
      hudClock.setAttribute('aria-label', hudH.textContent + ':' + hudM.textContent);
      if (needle) needle.style.top = (clamp((t - T0) / (T1 - T0)) * 100).toFixed(2) + '%';
      hudClock.parentElement.classList.toggle('is-next', minute >= 1440);
    }
    if (idx !== clockState.idx || clockState.lang !== lang) {
      clockState.idx = idx; clockState.lang = lang;
      const m = moments[idx];
      hudChapter.textContent = lang === 'en' ? m.chEn : m.ch;
      night.style.setProperty('--amb1', m.c1); night.style.setProperty('--amb2', m.c2);
    }
  }

  /* ---------- Filmstreifen: wandert beim Scrollen quer ---------- */
  const stripEl = $('.strip'), stripTrack = $('.strip__track');
  function updateStrip(y) {
    if (!stripTrack || RM) return;
    const f = clamp((y + vh - M.strip[0]) / (M.strip[1] + vh));
    stripTrack.style.transform = 'translate3d(' + (-f * M.strip[2]).toFixed(1) + 'px,0,0)';
  }

  /* ---------- Schwebender Knopf auf dem Handy ---------- */
  const dock = $('.dock'), tixEl = $('#tickets');
  function updateDock(y) {
    if (!dock) return;
    const on = y > M.heroTop + M.heroLen + vh * .4 && (y + vh < M.tix[0] + 80 || y > M.tix[0] + M.tix[1]) && y + vh < M.docH - 220;
    if (dock._on !== on) { dock._on = on; dock.classList.toggle('is-on', on); }
  }

  /* ---------- Morgen: die Sonne steigt ---------- */
  function updateDawn(y) {
    if (!dawn || RM) return;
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
    if (!cv || RM) return;
    ctx = cv.getContext('2d');
    sprites = ['255,244,214', '253,120,190', '170,120,255', '120,170,255'].map(makeSprite);
    sizeFlecks();
  }
  function sizeFlecks() {
    if (!ctx) return;
    const dpr = Math.min(devicePixelRatio || 1, 1.5);
    cv.width = Math.round(vw * dpr); cv.height = Math.round(vh * dpr);
    ctx.setTransform(dpr, 0, 0, dpr, 0, 0);
    const n = vw < 720 ? 15 : 30; let seed = 7;
    const rnd = () => (seed = (seed * 16807) % 2147483647) / 2147483647;
    spots = Array.from({ length: n }, (_, i) => ({ a: rnd() * Math.PI * 2, rad: .28 + rnd() * 1.1, size: (vw < 720 ? 22 : 30) + rnd() * (vw < 720 ? 40 : 70), sp: .6 + rnd() * .9, al: .1 + rnd() * .2, k: i % sprites.length }));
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
    const probe = y + vh * .5; let t = 'night';
    for (const s of M.themes) if (probe >= s.y && probe < s.y + s.h) t = s.t;
    const inHero = y < M.heroTop + M.heroLen + vh * .2;
    const on = t === 'night' && (!inHero || heroPe > .5) && !doc.hidden;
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
      updateHero(y); updateHead(y); updateManifest(y); updateClock(y); updateDawn(y); updateFlecks(y); updateStrip(y); updateDock(y);
    }
    drawFlecks(ts);
    requestAnimationFrame(frame);
  }
  addEventListener('resize', () => { needsMeasure = true; clearTimeout(sizeFlecks._t); sizeFlecks._t = setTimeout(() => { vw = doc.documentElement.clientWidth; vh = innerHeight; sizeFlecks(); }, 150); }, { passive: true });
  addEventListener('load', () => { needsMeasure = true; });
  if (doc.fonts && doc.fonts.ready) doc.fonts.ready.then(() => { needsMeasure = true; });
  if ('ResizeObserver' in window) new ResizeObserver(() => { needsMeasure = true; }).observe(doc.body);

  /* ---------- Bilder weich einblenden ---------- */
  $$('.m__pic img, img[data-fade]').forEach(img => {
    const done = () => img.classList.add('is-loaded');
    if (img.complete && img.naturalWidth) done(); else { img.addEventListener('load', done, { once: true }); img.addEventListener('error', done, { once: true }); }
  });

  /* ---------- Einblenden beim Scrollen ---------- */
  if ('IntersectionObserver' in window) {
    const io = new IntersectionObserver(es => es.forEach(e => { if (e.isIntersecting) { e.target.classList.add('is-in'); io.unobserve(e.target); } }), { rootMargin: '0px 0px -8% 0px', threshold: .08 });
    $$('.reveal, .origins, .route').forEach(el => io.observe(el));
    const io2 = new IntersectionObserver(es => es.forEach(e => e.target.classList.toggle('is-in', e.isIntersecting)), { threshold: .7 });
    if (matchMedia('(hover: none)').matches) $$('.sleeve').forEach(el => io2.observe(el));
    /* Hero-Video nur abspielen, wenn sichtbar */
    if (heroVideo) new IntersectionObserver(es => es.forEach(e => { if (e.isIntersecting && !RM && !cine.open) heroVideo.play().catch(() => {}); else heroVideo.pause(); }), { threshold: 0 }).observe(hero);
  } else $$('.reveal').forEach(el => el.classList.add('is-in'));

  /* ---------- Film ---------- */
  const cine = $('#cine'), cineVideo = $('video', cine);
  function openFilm() {
    if (!cineVideo.getAttribute('src')) {
      const big = Math.min(screen.width, screen.height) * (devicePixelRatio || 1) >= 1400 && !(navigator.connection && navigator.connection.saveData);
      cineVideo.src = cineVideo.dataset[big ? 'hd' : 'sd'];
    }
    if (heroVideo) heroVideo.pause();
    cine.showModal();
    cineVideo.play().catch(() => {});
  }
  doc.addEventListener('click', e => { const b = e.target.closest('[data-film]'); if (b) { e.preventDefault(); openFilm(); } });
  cine.addEventListener('close', () => { cineVideo.pause(); if (heroVideo && !RM) heroVideo.play().catch(() => {}); });
  $$('[data-close]').forEach(b => b.addEventListener('click', () => b.closest('dialog').close()));

  /* ---------- Galerie ---------- */
  const lb = $('#lb'), lbImg = $('.lb__stage img', lb), lbCap = $('.lb__cap', lb), lbCount = $('.lb__count', lb), strip = $('.lb__strip', lb);
  const G = JSON.parse($('#smh-gallery').textContent);
  let gi = 0;
  function showPhoto(i) {
    gi = (i + G.length) % G.length; const g = G[gi];
    const w = Math.min(g.max, vw * (devicePixelRatio || 1) > 1200 ? g.max : 1100);
    const pick = g.sizes.filter(s => s <= w)[0] || g.sizes[g.sizes.length - 1];
    lbImg.src = 'assets/img/photos/p' + g.id + '-' + pick + '.webp';
    lbImg.alt = lang === 'en' ? g.en : g.de;
    lbCap.innerHTML = '<time>' + g.time + '</time>' + (lang === 'en' ? g.en : g.de);
    lbCount.textContent = (gi + 1) + ' / ' + G.length;
    $$('button', strip).forEach((b, k) => { b.setAttribute('aria-current', String(k === gi)); if (k === gi) b.scrollIntoView({ block: 'nearest', inline: 'center' }); });
  }
  function openLb(id) {
    if (!strip.childElementCount) G.forEach((g, k) => { const b = doc.createElement('button'); b.type = 'button'; b.setAttribute('aria-label', g.time); b.innerHTML = '<img loading="lazy" alt="" src="assets/img/photos/p' + g.id + '-420.webp">'; b.addEventListener('click', () => showPhoto(k)); strip.append(b); });
    lb.showModal(); showPhoto(Math.max(0, G.findIndex(g => g.id === id)));
  }
  doc.addEventListener('click', e => { const b = e.target.closest('[data-lb]'); if (b) openLb(b.dataset.lb); });
  $('.lb__nav--p', lb).addEventListener('click', () => showPhoto(gi - 1));
  $('.lb__nav--n', lb).addEventListener('click', () => showPhoto(gi + 1));
  lb.addEventListener('keydown', e => { if (e.key === 'ArrowLeft') showPhoto(gi - 1); if (e.key === 'ArrowRight') showPhoto(gi + 1); });
  $('.lb__stage', lb).addEventListener('click', e => { if (e.target === e.currentTarget) lb.close(); });
  let sx = null;
  lb.addEventListener('pointerdown', e => { sx = e.clientX; });
  lb.addEventListener('pointerup', e => { if (sx === null) return; const dx = e.clientX - sx; sx = null; if (Math.abs(dx) > 50) showPhoto(gi + (dx < 0 ? 1 : -1)); });

  /* ---------- Menü ---------- */
  const menu = $('#menu');
  $('.head__menu').addEventListener('click', () => menu.showModal());
  $$('a', menu).forEach(a => a.addEventListener('click', () => menu.close()));

  /* ---------- Ticket: Kippen + Schimmer ---------- */
  const ticket = $('.ticket');
  if (ticket && !RM && matchMedia('(hover: hover)').matches) {
    const host = ticket.parentElement;
    host.addEventListener('pointermove', e => {
      const r = ticket.getBoundingClientRect(), x = (e.clientX - r.left) / r.width, yy = (e.clientY - r.top) / r.height;
      ticket.style.setProperty('--ry', ((x - .5) * 16).toFixed(2) + 'deg'); ticket.style.setProperty('--rx', ((.5 - yy) * 12).toFixed(2) + 'deg');
      ticket.style.setProperty('--mx', (x * 100).toFixed(1) + '%'); ticket.style.setProperty('--my', (yy * 100).toFixed(1) + '%');
    });
    host.addEventListener('pointerleave', () => { ['--rx', '--ry'].forEach(k => ticket.style.setProperty(k, '0deg')); ticket.style.setProperty('--mx', '50%'); ticket.style.setProperty('--my', '50%'); });
  }

  /* ---------- Ticketshop (Eventim Light) erst nach Klick laden ---------- */
  const shop = $('.shop');
  function loadShop() {
    if (!shop || shop.classList.contains('is-open')) return;
    const acc = ev.eventim.account, frame = $('.shop__frame', shop);
    const f = doc.createElement('iframe');
    f.id = f.name = 'eventim-light-iframe-v2-' + acc;
    f.src = 'https://www.eventim-light.com/de/a/' + acc + '/iframe/';
    f.title = 'Eventim Light Ticketshop'; f.width = '100%';
    f.setAttribute('scrolling', 'no'); f.setAttribute('frameborder', '0'); f.dataset.scroll = 'true'; f.dataset.scrollOffsetY = '0';
    frame.append(f);
    const s = doc.createElement('script'); s.src = 'https://www.eventim-light.com/de/a/' + acc + '/public/iframe/el-shop.js'; frame.append(s);
    shop.classList.add('is-open'); store.set('smh-shop', '1'); needsMeasure = true;
  }
  $$('[data-shop-load]').forEach(b => b.addEventListener('click', loadShop));
  if (shop && ev.state === 'onsale' && store.get('smh-shop') === '1' && 'IntersectionObserver' in window) {
    const io3 = new IntersectionObserver(es => { if (es[0].isIntersecting) { loadShop(); io3.disconnect(); } }, { rootMargin: '300px' });
    io3.observe(shop);
  }

  /* ---------- News: lange Beiträge aufklappen ---------- */
  $$('.post__more').forEach(b => b.addEventListener('click', () => {
    const body = b.previousElementSibling; const open = body.classList.toggle('is-clamped') === false;
    b.textContent = open ? L('Weniger', 'Less') : L('Weiterlesen', 'Read more'); b.setAttribute('aria-expanded', String(open)); needsMeasure = true;
  }));
  function fitPosts() { $$('.post__body.is-clamped').forEach(el => { const more = el.nextElementSibling; if (more && more.classList.contains('post__more')) more.hidden = el.scrollHeight <= el.clientHeight + 2; }); }

  /* ---------- Teilen + Kalender ---------- */
  const toastEl = $('.toast'); let toastT;
  function toast(msg) { toastEl.textContent = msg; toastEl.classList.add('is-on'); clearTimeout(toastT); toastT = setTimeout(() => toastEl.classList.remove('is-on'), 2600); }
  $$('[data-share]').forEach(b => b.addEventListener('click', () => {
    const url = location.origin + location.pathname;
    const data = { title: 'Soul meets Heide', text: L('Soul meets Heide – Lüneburgs Soul Night. Schau mal:', 'Soul meets Heide – Lüneburg’s Soul Night. Have a look:'), url };
    if (navigator.share) navigator.share(data).catch(() => {});
    else if (navigator.clipboard) navigator.clipboard.writeText(url).then(() => toast(L('Link kopiert – jetzt einfügen und verschicken', 'Link copied — paste it anywhere')), () => toast(url));
    else toast(url);
  }));
  $$('[data-ics]').forEach(b => b.addEventListener('click', () => {
    if (!ev.date) return;
    const d = ev.date.replace(/-/g, ''), nx = new Date(ev.date + 'T12:00:00'); nx.setDate(nx.getDate() + 1);
    const d2 = nx.toISOString().slice(0, 10).replace(/-/g, '');
    const esc = t => String(t || '').replace(/[,;]/g, m => '\\' + m);
    const ics = ['BEGIN:VCALENDAR', 'VERSION:2.0', 'PRODID:-//Soul meets Heide//DE', 'BEGIN:VEVENT', 'UID:smh-' + d + '@soulmeetsheide.com', 'DTSTAMP:' + new Date().toISOString().replace(/[-:]/g, '').slice(0, 15) + 'Z',
      'DTSTART;VALUE=DATE:' + d, 'DTEND;VALUE=DATE:' + d2, 'SUMMARY:' + esc('Soul meets Heide ' + ev.edition), 'LOCATION:' + esc([ev.venue, ev.city].filter(Boolean).join(', ')), 'URL:' + location.origin + location.pathname, 'END:VEVENT', 'END:VCALENDAR'].join('\r\n');
    const a = doc.createElement('a'); a.href = URL.createObjectURL(new Blob([ics], { type: 'text/calendar' })); a.download = 'soul-meets-heide.ics'; doc.body.append(a); a.click(); a.remove();
    toast(L('Kalendereintrag geladen', 'Calendar entry downloaded'));
  }));

  /* ---------- Vorschau-Hinweis ---------- */
  const flag = $('.preview-flag'); if (flag) flag.hidden = root.dataset.preview !== '1';

  /* ---------- Start ---------- */
  applyLang(true);
  initFlecks();
  measure();
  fitPosts();
  requestAnimationFrame(frame);
  doc.addEventListener('visibilitychange', () => { dirty = true; });
})();
