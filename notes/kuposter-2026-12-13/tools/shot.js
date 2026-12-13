const { chromium } = require('playwright');
const [,, html, out] = process.argv;
(async () => {
  const b = await chromium.launch();
  for (const scheme of ['light', 'dark']) {
    const p = await b.newPage({ viewport: { width: 375, height: 812 }, deviceScaleFactor: 1, colorScheme: scheme });
    await p.goto('file://' + html);
    await p.waitForTimeout(400);
    const m = await p.evaluate(() => ({ sw: document.documentElement.scrollWidth, cw: document.documentElement.clientWidth, h: document.documentElement.scrollHeight, font: document.fonts.check("16px Pretendard") }));
    console.log(scheme, JSON.stringify(m));
    await p.screenshot({ path: `${out}/m-${scheme}-top.png` });
    if (scheme === 'light') {
      await p.evaluate(() => document.getElementById('s-1211').scrollIntoView());
      await p.waitForTimeout(300);
      await p.click('#tbb'); await p.waitForTimeout(200);
      await p.screenshot({ path: `${out}/m-light-toc.png` });
    }
    await p.close();
  }
  await b.close();
})();
