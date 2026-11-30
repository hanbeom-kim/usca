// 스타트페이지(구글 결과 대행)로 검색해 결과(제목·주소·요약)를 JSON으로: node sp_search.js "<검색어>" [...]
const { chromium } = require('playwright');
(async () => {
  const qs = process.argv.slice(2);
  const b = await chromium.launch();
  const p = await b.newPage({ locale: 'ko-KR', userAgent: 'Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36 (KHTML, like Gecko) Chrome/124.0 Safari/537.36' });
  const out = [];
  for (const q of qs) {
    const r = await p.goto(`https://www.startpage.com/sp/search?query=${encodeURIComponent(q)}&language=korean`, { waitUntil: 'domcontentloaded', timeout: 40000 }).catch(e => null);
    await p.waitForTimeout(3000);
    const res = await p.evaluate(() => {
      const items = [];
      document.querySelectorAll('.result, .w-gl__result, div[class*="result"]').forEach(el => {
        const a = el.querySelector('a[href^="http"]'); if (!a) return;
        const title = (el.querySelector('h2, h3, .wgl-title, .result-title') || a).innerText || '';
        const snip = (el.querySelector('p, .w-gl__description, .description') || {}).innerText || '';
        items.push({ url: a.href, title: title.trim().slice(0, 200), snippet: snip.trim().slice(0, 500) });
      });
      const seen = new Set(); return items.filter(x => !seen.has(x.url) && seen.add(x.url));
    });
    const body = await p.evaluate(() => document.body ? document.body.innerText.slice(0, 400) : '');
    out.push({ q, status: r ? r.status() : 0, blocked: /captcha|unusual|비정상|robot|자동화/i.test(body), results: res.slice(0, 20) });
    await p.waitForTimeout(4000 + Math.random() * 3000);
  }
  console.log(JSON.stringify(out));
  await b.close();
})();
