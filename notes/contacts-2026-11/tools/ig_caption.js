// 인스타 게시물 본문(캡션)을 로그인 없이 읽는다: node ig_caption.js <shortcode> [...]
// 게시물 상세 임베드는 연속 요청에 429가 나므로 6~9초 간격. 결과: [{shortcode,status,owner,text}]
const { chromium } = require('playwright');
(async () => {
  const codes = process.argv.slice(2).map(s => s.replace(/.*\/(p|reel)\//, '').replace(/\/.*/, ''));
  const b = await chromium.launch(); const p = await b.newPage({ viewport: { width: 540, height: 1400 }, locale: 'ko-KR' });
  const out = [];
  for (const sc of codes) {
    const r = await p.goto(`https://www.instagram.com/p/${sc}/embed/captioned/`, { waitUntil: 'networkidle', timeout: 45000 }).catch(e => null);
    await p.waitForTimeout(1200);
    const t = (await p.evaluate(() => document.body.innerText)).split('\n').map(s => s.trim()).filter(Boolean);
    out.push({ shortcode: sc, url: `https://www.instagram.com/p/${sc}/`, status: r ? r.status() : 0, blocked: /accounts\/login/.test(p.url()), owner: t[0] || '', text: t.join(' | ').slice(0, 3000) });
    await p.waitForTimeout(6000 + Math.random() * 3000);
  }
  console.log(JSON.stringify(out));
  await b.close();
})();
