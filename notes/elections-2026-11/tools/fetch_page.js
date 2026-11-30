// 스크립트 접속을 막는 기사 페이지를 실제 브라우저로 열어 본문을 그대로 출력: node fetch_page.js <url> [최대글자]
const { chromium } = require('playwright');
(async () => {
  const [url, lim] = process.argv.slice(2); const max = Number(lim) || 6000;
  const b = await chromium.launch(); const p = await b.newPage({ locale: 'ko-KR' });
  const r = await p.goto(url, { waitUntil: 'domcontentloaded', timeout: 45000 }).catch(e => null);
  await p.waitForTimeout(2500);
  const out = await p.evaluate(() => {
    const q = s => document.querySelector(s);
    const meta = k => (document.querySelector(`meta[property="${k}"],meta[name="${k}"]`) || {}).content || '';
    const el = q('#article-view-content-div') || q('[itemprop=articleBody]') || q('article') || q('.view_con, .view-content, .article_txt, .board_view, .bbs_view, .artclView, .view_cont') || document.body;
    const info = (q('.info-text, .article-head-info, .byline, .infomation, .date') || {}).innerText || '';
    return { title: meta('og:title') || document.title, date: meta('article:published_time') || '', info: info.slice(0, 200), body: el.innerText };
  });
  console.log('URL:', url, 'status', r && r.status()); console.log('TITLE:', out.title); console.log('DATE:', out.date, '|', out.info.replace(/\s+/g, ' '));
  console.log('BODY:'); console.log(out.body.replace(/\n\s*\n+/g, '\n').slice(0, max));
  await b.close();
})();
