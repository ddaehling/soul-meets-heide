// Drei Hochkant-Bilder (1080 x 1920) für den Block „Für deine Story“, jeweils mit @soulmeetsheide.
// Aufruf, während die Seite lokal läuft (siehe README): node tools/story.mjs http://localhost:8765/ site/assets/img/brand
// Danach die Vorschaubilder story-N-thumb.jpg (216 x 384) aus den drei Bildern erzeugen.
import { chromium } from 'playwright-core';
const [,, base, outDir] = process.argv;
const browser = await chromium.launch({ channel: 'chrome', headless: true });
const ctx = await browser.newContext({ viewport: { width: 540, height: 960 }, deviceScaleFactor: 2, isMobile: true, hasTouch: true, locale: 'de-DE' });
const page = await ctx.newPage();
const shot = n => page.screenshot({ path: `${outDir}/story-${n}.jpg`, type: 'jpeg', quality: 90, clip: { x: 0, y: 0, width: 540, height: 960 } });

// 1: the logo over the heath (the hero without buttons)
await page.goto(base + '?calm=1&lang=de', { waitUntil: 'load' });
await page.addStyleTag({ content: `.head,.hero__ctas,.hero__calm,.hero__row,.hero__live,.preview-flag,.skip,.toast{display:none!important}
.hero__content{padding-bottom:150px!important}.hero__sub{font-size:1.3rem!important;max-width:24ch!important}
.hero__content::after{content:"@soulmeetsheide";position:absolute;left:0;right:0;bottom:58px;text-align:center;font:650 1.05rem/1 Archivo,system-ui,sans-serif;letter-spacing:.08em;color:#FDD174}` });
await page.waitForTimeout(1800);
await shot(1);

const css = `@font-face{font-family:Fraunces;src:url(${base}assets/fonts/fraunces-var.woff2) format("woff2");font-weight:300 900}
@font-face{font-family:Fraunces;src:url(${base}assets/fonts/fraunces-italic-var.woff2) format("woff2");font-weight:300 900;font-style:italic}
@font-face{font-family:Archivo;src:url(${base}assets/fonts/archivo-var.woff2) format("woff2");font-weight:400 900;font-stretch:62% 125%}
*{box-sizing:border-box;margin:0}html,body{width:540px;height:960px;overflow:hidden;background:#1A032C;color:#FBF1E4;font-family:Archivo,system-ui,sans-serif;-webkit-font-smoothing:antialiased}
.s{position:relative;width:540px;height:960px;overflow:hidden;display:flex;flex-direction:column;align-items:center}
.mark{width:230px;display:block}
.at{font-weight:650;font-size:1.05rem;letter-spacing:.08em;color:#FDD174}
.cap{font-family:Fraunces,serif;font-style:italic;font-weight:560;font-variation-settings:"SOFT" 100,"WONK" 1,"opsz" 144;line-height:1.08;letter-spacing:-.015em;text-align:center;text-wrap:balance}
.time{font-family:Fraunces,serif;font-weight:700;font-variation-settings:"SOFT" 100,"opsz" 60;color:#FDD174;font-size:1.5rem;font-variant-numeric:tabular-nums lining-nums}
.sub{font-size:.86rem;font-weight:650;letter-spacing:.2em;text-transform:uppercase;color:rgba(251,241,228,.86)}`;

// 2: the hug at 21:19 as a print on the night
await page.setContent(`<style>${css}
.s2{background:radial-gradient(90% 46% at 50% 44%,#5f216a 0%,transparent 70%),linear-gradient(180deg,#100119,#1A032C 40%,#2B0B47);padding:74px 34px 58px;gap:0}
.print{margin-top:46px;width:440px;height:512px;border-radius:22px;overflow:hidden;rotate:-2.2deg;box-shadow:0 0 0 9px #FFF9F0,0 50px 90px -30px rgba(0,0,0,.95);background:#333}
.print img{width:100%;height:100%;object-fit:cover;object-position:44% 50%}
.s2 .time{margin-top:46px}.s2 .cap{margin-top:10px;font-size:2.05rem;max-width:440px}
.s2 .sub{margin-top:auto;padding-top:22px}.s2 .at{margin-top:12px}</style>
<div class="s s2"><img class="mark" src="${base}assets/img/brand/wordmark-peach.svg" alt="">
<div class="print"><img src="${base}assets/img/photos/p2119b-1600.webp" alt=""></div>
<p class="time">21:19</p><p class="cap">Manche sehen sich nur einmal im Jahr. Dann aber richtig.</p>
<p class="sub">Lüneburgs Soul Night</p><p class="at">@soulmeetsheide</p></div>`, { waitUntil: 'load' });
await page.evaluate(() => document.fonts.ready);
await page.waitForTimeout(700);
await shot(2);

// 3: the neon sign, full bleed
await page.setContent(`<style>${css}
.s3>img.bg{position:absolute;inset:0;width:100%;height:100%;object-fit:cover;object-position:50% 34%}
.s3::after{content:"";position:absolute;inset:0;background:linear-gradient(180deg,rgba(16,1,25,.5) 0%,rgba(16,1,25,0) 22%,rgba(16,1,25,0) 52%,rgba(16,1,25,.92) 88%)}
.s3>*:not(.bg){position:relative;z-index:2}
.s3{padding:74px 34px 58px}
.s3 .mark{margin-top:auto;width:330px}
.s3 .sub{margin-top:26px}.s3 .at{margin-top:12px}</style>
<div class="s s3"><img class="bg" src="${base}assets/img/photos/p1816-1014.webp" alt=""><img class="mark" src="${base}assets/img/brand/wordmark-peach.svg" alt="">
<p class="sub">Lüneburgs Soul Night · Soul, Funk &amp; Disco</p><p class="at">@soulmeetsheide</p></div>`, { waitUntil: 'load' });
await page.evaluate(() => document.fonts.ready);
await page.waitForTimeout(700);
await shot(3);
await browser.close(); console.log('saved 3 stories to', outDir);
