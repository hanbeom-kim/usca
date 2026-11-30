// 로그인 없이 인스타그램 공개 임베드로 계정·게시물을 읽는다.
// node ig.js profile <handle>            → 계정 이름·최근 게시물(작성일·주소) JSON
// node ig.js post <shortcode> <outdir>   → 캡션·첫 이미지 저장 JSON
const { chromium } = require('playwright');
const fs = require('fs'); const path = require('path');
const A = 'ABCDEFGHIJKLMNOPQRSTUVWXYZabcdefghijklmnopqrstuvwxyz0123456789-_';
const sc = n => { let s = ''; n = BigInt(n); while (n > 0n) { s = A[Number(n % 64n)] + s; n /= 64n; } return s; };
const kst = mid => new Date(Number((BigInt(mid) >> 23n) + 1314220021721n) + 9 * 3600e3).toISOString().slice(0, 16).replace('T', ' ');
(async () => {
  const [mode, arg, outdir] = process.argv.slice(2);
  const b = await chromium.launch();
  const p = await b.newPage({ viewport: { width: 540, height: 1400 }, locale: 'ko-KR' });
  const out = { mode, arg };
  try {
    const url = mode === 'profile' ? `https://www.instagram.com/${arg}/embed/` : `https://www.instagram.com/p/${arg}/embed/captioned/`;
    const r = await p.goto(url, { waitUntil: 'networkidle', timeout: 45000 }).catch(() => null);
    await p.waitForTimeout(1500);
    out.status = r ? r.status() : 0; out.final_url = p.url();
    const text = await p.evaluate(() => document.body.innerText);
    const imgs = await p.$$eval('img', is => is.map(i => ({ src: i.src, w: i.naturalWidth, h: i.naturalHeight, alt: i.alt || '' })));
    if (mode === 'profile') {
      const lines = text.split('\n').map(s => s.trim()).filter(Boolean);
      out.header = lines.slice(0, 8).join(' | ');
      const seen = new Set(); out.recent = [];
      for (const im of imgs) {
        const m = im.src.match(/ig_cache_key=([^&.]+)/); if (!m || /t51\.\d+-19\//.test(im.src)) continue;
        let d; try { d = Buffer.from(decodeURIComponent(m[1]), 'base64').toString(); } catch { continue; }
        const mid = (d.match(/^\d{19}/) || [])[0]; if (!mid || seen.has(mid)) continue; seen.add(mid);
        const code = sc(mid);
        out.recent.push({ taken_kst: kst(mid), shortcode: code, url: `https://www.instagram.com/p/${code}/` });
      }
      out.recent.sort((a, b) => b.taken_kst.localeCompare(a.taken_kst));
      out.exists = !/Page Not Found|페이지를 사용할 수 없습니다|잘못되었거나|삭제되었습니다|isn't available|may be broken/i.test(text) && out.status === 200;
    } else {
      const t = text.split('\n').map(s => s.trim()).filter(Boolean);
      out.owner = t[0] || ''; out.text = t.join(' | ').slice(0, 4000);
      const media = imgs.filter(i => /t51\.\d+-15\//.test(i.src) && i.w >= 300).sort((a, b) => b.w * b.h - a.w * a.h);
      out.images = [];
      if (outdir && media.length) {
        fs.mkdirSync(outdir, { recursive: true });
        const res = await p.request.get(media[0].src); const f = path.join(outdir, `${arg}.jpg`);
        fs.writeFileSync(f, await res.body()); out.images.push({ file: f, w: media[0].w, h: media[0].h, alt: media[0].alt.slice(0, 300) });
      }
    }
  } catch (e) { out.error = String(e).slice(0, 300); }
  console.log(JSON.stringify(out, null, 1));
  await b.close();
})();
