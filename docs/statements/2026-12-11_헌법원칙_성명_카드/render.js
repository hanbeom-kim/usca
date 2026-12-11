// 사용: node render.js <html> <out.png> [scale=2] [bodyClass]
const { chromium } = require('playwright');
(async () => {
  const [html, out, scale = '2', cls = ''] = process.argv.slice(2);
  const b = await chromium.launch();
  const p = await b.newPage({ viewport: { width: 1080, height: 1350 }, deviceScaleFactor: Number(scale) });
  await p.goto('file://' + require('path').resolve(html));
  if (cls) await p.evaluate(c => document.body.classList.add(c), cls);
  await p.waitForSelector('body[data-ready="1"]');
  const m = await p.evaluate(() => {
    const c = document.querySelector('.content').getBoundingClientRect();
    const s = document.querySelector('.seal').getBoundingClientRect();
    return { fit: window.__fit, contentTop: Math.round(c.top), contentBottom: Math.round(c.bottom), sealBottom: Math.round(s.bottom), sealRight: Math.round(s.right),
      fonts: [...new Set([...document.querySelectorAll('h1,h2,p,.org')].map(e => getComputedStyle(e).fontFamily))] };
  });
  console.log(JSON.stringify(m));
  await p.screenshot({ path: out, clip: { x: 0, y: 0, width: 1080, height: 1350 } });
  await b.close();
})();
