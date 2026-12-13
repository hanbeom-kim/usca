const { chromium } = require('playwright');
const fs = require('fs');
const OUT = process.argv[2];
const BASE = 'https://kuposterarchive.studentgovernance.com/2026%ED%97%8C%EB%82%981/';
(async () => {
  const b = await chromium.launch();
  const p = await b.newPage({ viewport: { width: 1280, height: 900 }, deviceScaleFactor: 1 });
  await p.goto(BASE, { waitUntil: 'networkidle' });
  await p.selectOption('#size', '50');
  await p.waitForTimeout(800);
  const count = await p.textContent('#count');
  await p.screenshot({ path: OUT + '/list.png', fullPage: false });
  const ids = await p.evaluate(() => window.ARCHIVE_DATA.docs.map(d => d.id));
  const res = [];
  for (const id of ids) {
    await p.goto(BASE + '#doc=' + encodeURIComponent(id), { waitUntil: 'networkidle' });
    await p.waitForSelector('#detail-view h1');
    const r = await p.evaluate(() => {
      const imgs = [...document.querySelectorAll('#photos img[data-zoom]')];
      return { title: document.querySelector('#detail-view h1').textContent,
        imgs: imgs.length, loaded: imgs.filter(i => i.complete && i.naturalWidth > 0).length,
        sizes: imgs.map(i => i.naturalWidth + 'x' + i.naturalHeight),
        textLen: (document.querySelector('.transcription')||{}).textContent?.length || 0 };
    });
    res.push({ id, ...r });
  }
  await p.goto(BASE + '#doc=' + encodeURIComponent(ids[0]), { waitUntil: 'networkidle' });
  await p.screenshot({ path: OUT + '/detail_first.png', fullPage: false });
  fs.writeFileSync(OUT + '/visit.json', JSON.stringify({ count, res }, null, 1));
  console.log(count, res.length, 'pages; images', res.reduce((a, r) => a + r.imgs, 0), 'loaded', res.reduce((a, r) => a + r.loaded, 0));
  await b.close();
})();
