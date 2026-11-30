// 일괄 수집: node ig_batch.js <jobs.json> <outdir> [간격초=6]
// jobs.json = [{"row":4,"school":"..","handle":"..","role":".."}]
// 계정마다 프로필 임베드 1회 요청 → 최근 게시물 6개의 작성일(미디어 ID에서 계산)·주소·이미지(1080px)를 저장한다.
// 게시물 상세(captioned) 임베드는 이 서버 IP에서 금방 429가 나므로 쓰지 않는다. 재실행하면 받은 계정은 건너뛴다.
const { chromium } = require('playwright');
const fs = require('fs'); const path = require('path');
const A = 'ABCDEFGHIJKLMNOPQRSTUVWXYZabcdefghijklmnopqrstuvwxyz0123456789-_';
const sc = n => { let s = ''; n = BigInt(n); while (n > 0n) { s = A[Number(n % 64n)] + s; n /= 64n; } return s; };
const kst = mid => new Date(Number((BigInt(mid) >> 23n) + 1314220021721n) + 9 * 3600e3).toISOString().slice(0, 16).replace('T', ' ');
const sleep = ms => new Promise(r => setTimeout(r, ms));
(async () => {
  const [jobsFile, outdir, gap] = process.argv.slice(2);
  const wait = (Number(gap) || 6) * 1000;
  const jobs = JSON.parse(fs.readFileSync(jobsFile, 'utf8'));
  const b = await chromium.launch();
  const ctx = await b.newContext({ viewport: { width: 540, height: 1400 }, locale: 'ko-KR' });
  let blocked = 0;
  for (const j of jobs) {
    const hd = path.join(outdir, j.handle); const pf = path.join(hd, 'profile.json');
    if (fs.existsSync(pf) && !JSON.parse(fs.readFileSync(pf, 'utf8')).blocked) continue;
    fs.mkdirSync(hd, { recursive: true });
    const p = await ctx.newPage(); const prof = { ...j, fetched_at: new Date(Date.now() + 9 * 3600e3).toISOString().slice(0, 16) + ' KST' };
    try {
      const r = await p.goto(`https://www.instagram.com/${j.handle}/embed/`, { waitUntil: 'networkidle', timeout: 45000 }).catch(() => null);
      await sleep(1500);
      prof.status = r ? r.status() : 0; prof.final_url = p.url();
      prof.blocked = prof.status === 429 || /accounts\/login/.test(prof.final_url);
      const text = await p.evaluate(() => document.body.innerText);
      prof.header = text.split('\n').map(s => s.trim()).filter(Boolean).slice(0, 8).join(' | ');
      prof.exists = prof.status === 200 && !prof.blocked && !/Page Not Found|사용할 수 없습니다|잘못되었거나|삭제되었습니다|isn't available|may be broken/i.test(text);
      const ims = await p.$$eval('img', is => is.map(i => ({ src: i.src, w: i.naturalWidth, h: i.naturalHeight })));
      const seen = new Set(); prof.recent = [];
      for (const im of ims) {
        const m = im.src.match(/ig_cache_key=([^&.]+)/); if (!m || /t51\.\d+-19\//.test(im.src)) continue;
        let d; try { d = Buffer.from(decodeURIComponent(m[1]), 'base64').toString(); } catch { continue; }
        const mid = (d.match(/^\d{19}/) || [])[0]; if (!mid || seen.has(mid)) continue; seen.add(mid);
        const rec = { taken_kst: kst(mid), shortcode: sc(mid), url: `https://www.instagram.com/p/${sc(mid)}/`, w: im.w, h: im.h, cropped: /c\d+\.\d+\.\d+\.\d+a_/.test(im.src) };
        const f = path.join(hd, `${rec.taken_kst.slice(0, 10)}_${rec.shortcode}.jpg`);
        try { const res = await ctx.request.get(im.src); fs.writeFileSync(f, await res.body()); rec.file = f; } catch (e) { rec.img_error = String(e).slice(0, 100); }
        prof.recent.push(rec);
      }
      prof.recent.sort((a, b) => b.taken_kst.localeCompare(a.taken_kst));
    } catch (e) { prof.error = String(e).slice(0, 200); }
    await p.close();
    fs.writeFileSync(pf, JSON.stringify(prof, null, 1));
    console.log(`${j.row} ${j.school} @${j.handle} [${j.role}] status=${prof.status} posts=${prof.recent.length} latest=${prof.recent[0] ? prof.recent[0].taken_kst : '-'}${prof.blocked ? ' BLOCKED' : ''}`);
    blocked = prof.blocked ? blocked + 1 : 0;
    if (blocked >= 3) { console.log('BLOCKED x3: 중단, 잠시 뒤 재실행'); break; }
    await sleep(wait);
  }
  await b.close();
})();
