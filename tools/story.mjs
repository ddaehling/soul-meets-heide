// Drei Hochkant-Bilder (1080 x 1920) für den Block „Für eure Story“, jeweils mit @soulmeetsheide, und das Vorschaubild
// für geteilte Links (og.jpg, 1200 x 630). Alle zeigen nur Fotos aus Kerstins Auswahl.
// Bewusst ohne deutschen oder englischen Fließtext und ohne Nahaufnahmen einzelner Gäste, damit sie jede und jeder posten kann.
// Aufruf, während die Seite lokal läuft (siehe README): node tools/story.mjs http://localhost:8765/ site/assets/img/brand
// Danach die Vorschaubilder story-N-thumb.jpg (216 x 384) aus den drei Bildern erzeugen.
import { chromium } from 'playwright-core';
const [,, base, outDir] = process.argv;
const browser = await chromium.launch({ channel: 'chrome', headless: true });
const ctx = await browser.newContext({ viewport: { width: 540, height: 960 }, deviceScaleFactor: 2, isMobile: true, hasTouch: true, locale: 'de-DE' });
const page = await ctx.newPage();
const shot = n => page.screenshot({ path: `${outDir}/story-${n}.jpg`, type: 'jpeg', quality: 90, clip: { x: 0, y: 0, width: 540, height: 960 } });
const LINE = 'Lüneburg · Soul · Funk · Disco';

// 1: das Logo über der Heide (der Hero ohne Knöpfe, Sonne etwas tiefer, damit kein Strahl angeschnitten ist)
await page.goto(base + '?calm=1&lang=de', { waitUntil: 'load' });
await page.addStyleTag({ content: `.head,.hero__ctas,.hero__calm,.hero__row,.hero__live,.hero__sub,.preview-flag,.skip,.toast{display:none!important}
.hero__stage{--cy:39svh!important;--r0:186px!important}
.hero__hills g[fill="#2B0745"]{display:none}
.hero__content{padding-bottom:214px!important}.hero__content::before{display:none}
.hero__content::after{content:"${LINE}\\A @soulmeetsheide";white-space:pre;position:absolute;left:0;right:0;bottom:62px;text-align:center;font:650 .98rem/2.5 Archivo,system-ui,sans-serif;letter-spacing:.16em;text-transform:uppercase;color:#FBF1E4}` });
// im runden Fenster steht hier der Blick vom DJ-Pult in den Saal (das Neonschild ist schon Bild 3)
await page.evaluate(() => new Promise(done => {
  const im = document.querySelector('.hero__portal .slide--first');
  im.onload = done; im.onerror = done; im.removeAttribute('srcset');
  im.style.setProperty('--pos', '50% 50%'); im.style.setProperty('--dx', '0%');
  im.src = 'assets/img/photos/p0057b-1100.webp';
}));
await page.evaluate(() => window.dispatchEvent(new Event('resize')));
await page.waitForTimeout(1800);
await shot(1);

const css = `@font-face{font-family:Fraunces;src:url(${base}assets/fonts/fraunces-var.woff2) format("woff2");font-weight:300 900}
@font-face{font-family:Archivo;src:url(${base}assets/fonts/archivo-var.woff2) format("woff2");font-weight:400 900;font-stretch:62% 125%}
*{box-sizing:border-box;margin:0}html,body{width:540px;height:960px;overflow:hidden;background:#1A032C;color:#FBF1E4;font-family:Archivo,system-ui,sans-serif;-webkit-font-smoothing:antialiased}
.s{position:relative;width:540px;height:960px;overflow:hidden;display:flex;flex-direction:column;align-items:center}
.mark{display:block}
.at{font-weight:650;font-size:.98rem;letter-spacing:.16em;text-transform:uppercase;color:#FDD174}
.time{font-family:Fraunces,serif;font-weight:700;font-variation-settings:"SOFT" 100,"opsz" 144;color:#FDD174;font-size:4.2rem;line-height:1;letter-spacing:-.02em;font-variant-numeric:tabular-nums lining-nums}
.sub{font-size:.98rem;font-weight:650;letter-spacing:.16em;text-transform:uppercase;color:#FBF1E4}`;

// 2: die volle Tanzfläche um 22:12 Uhr als Abzug auf der Nacht
await page.setContent(`<style>${css}
.s2{background:radial-gradient(90% 46% at 50% 42%,#6b2385 0%,transparent 70%),linear-gradient(180deg,#100119,#1A032C 40%,#2B0B47);padding:74px 34px 62px}
.s2 .mark{width:250px}
.print{margin-top:46px;width:448px;height:520px;border-radius:22px;overflow:hidden;rotate:-2.2deg;box-shadow:0 0 0 9px #FFF9F0,0 50px 90px -30px rgba(0,0,0,.95);background:#333}
.print img{width:100%;height:100%;object-fit:cover;object-position:50% 50%}
.s2 .time{margin-top:48px}
.s2 .sub{margin-top:auto}.s2 .at{margin-top:16px}</style>
<div class="s s2"><img class="mark" src="${base}assets/img/brand/wordmark-peach.svg" alt="">
<div class="print"><img src="${base}assets/img/photos/p2212-1600.webp" alt=""></div>
<p class="time">22:12</p>
<p class="sub">${LINE}</p><p class="at">@soulmeetsheide</p></div>`, { waitUntil: 'load' });
await page.evaluate(() => document.fonts.ready);
await page.waitForTimeout(700);
await shot(2);

// 3: das Neonschild, randlos
await page.setContent(`<style>${css}
.s3>img.bg{position:absolute;inset:0;width:100%;height:100%;object-fit:cover;object-position:50% 34%}
.s3::after{content:"";position:absolute;inset:0;background:linear-gradient(180deg,rgba(16,1,25,.3) 0%,rgba(16,1,25,0) 22%,rgba(16,1,25,0) 52%,rgba(16,1,25,.92) 88%)}
.s3>*:not(.bg){position:relative;z-index:2}
.s3{padding:74px 34px 62px}
.s3 .mark{margin-top:auto;width:330px}
.s3 .sub{margin-top:28px}.s3 .at{margin-top:16px}</style>
<div class="s s3"><img class="bg" src="${base}assets/img/photos/p1816-1014.webp" alt=""><img class="mark" src="${base}assets/img/brand/wordmark-peach.svg" alt="">
<p class="sub">${LINE}</p><p class="at">@soulmeetsheide</p></div>`, { waitUntil: 'load' });
await page.evaluate(() => document.fonts.ready);
await page.waitForTimeout(700);
await shot(3);

// Vorschaubild für geteilte Links: Logo über der Heide, im runden Fenster die Tanzfläche um 22:12 Uhr
const og = await browser.newContext({ viewport: { width: 1200, height: 630 }, deviceScaleFactor: 1 });
const op = await og.newPage();
await op.setContent(`<style>
@font-face{font-family:Archivo;src:url(${base}assets/fonts/archivo-var.woff2) format("woff2");font-weight:400 900;font-stretch:62% 125%}
html,body{margin:0}
.c{position:relative;width:1200px;height:630px;overflow:hidden;background:linear-gradient(180deg,#170431 0%,#330D5E 22%,#6F278A 46%,#B8438F 66%,#EE7F83 84%,#FBBE78 100%);font-family:Archivo,sans-serif}
.ball{position:absolute;right:-60px;top:-40px;width:760px;height:760px;border-radius:50%;overflow:hidden;box-shadow:0 0 0 3px rgba(253,209,116,.7),0 0 120px 30px rgba(253,13,145,.35)}
.ball img{width:100%;height:100%;object-fit:cover;object-position:46% 50%}
.hill{position:absolute;left:-40px;bottom:-10px;width:1280px;height:300px}
.logo{position:absolute;left:64px;top:70px;width:470px}
.t{position:absolute;left:70px;bottom:54px;color:#FBF1E4;font-size:30px;font-weight:600;letter-spacing:.01em;text-shadow:0 2px 20px rgba(26,3,44,.8)}
.t b{color:#FDD174;font-weight:750}
</style><div class="c">
<div class="ball"><img src="${base}assets/img/photos/p2212-1600.webp" alt=""></div>
<svg class="hill" viewBox="0 60 1600 500" preserveAspectRatio="none"><path fill="#A63A9B" d="M-40,210C120,150 300,118 480,150C660,182 760,214 940,150C1100,94 1300,60 1440,84C1520,98 1590,120 1640,140V560H-40Z"/><path fill="#75208A" d="M-40,262C140,204 320,212 520,266C700,314 860,304 1040,252C1220,200 1420,212 1640,266V560H-40Z"/><path fill="#4A0D66" d="M-40,356C200,298 420,340 660,368C900,396 1160,322 1640,350V560H-40Z"/></svg>
<img class="logo" src="${base}assets/img/brand/logo-primary.svg" alt="">
<div class="t"><b>Lüneburgs Soul Night.</b> Soul, Funk und Disco bei Lüneburg.</div>
</div>`, { waitUntil: 'load' });
await op.evaluate(() => document.fonts.ready);
await op.waitForTimeout(700);
await op.screenshot({ path: `${outDir}/og.jpg`, type: 'jpeg', quality: 88 });
await browser.close(); console.log('saved 3 stories and og.jpg to', outDir);
