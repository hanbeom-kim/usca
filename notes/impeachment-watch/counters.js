// 총학생회 실시간 집계 페이지들을 브라우저로 열어 글자를 읽는다(collect.py site 가 주소를 넘긴다)
const {chromium}=require('playwright');(async()=>{const b=await chromium.launch();
await Promise.all(process.argv.slice(2).map(async u=>{let t='';try{const p=await b.newPage();await p.goto(u,{timeout:20000,waitUntil:'domcontentloaded'});
for(let i=0;i<9;i++){await p.waitForTimeout(1000);t=(await p.evaluate(()=>document.body.innerText)).replace(/\s+/g,' ');if(i>=4&&/[1-9]\d{1,3}\s?\/?\s?명?|\d,\d{3}/.test(t)&&!/불러오는 중/.test(t))break}}catch(e){t='실패 '+e.message.slice(0,60)}
console.log(u+' | '+t.slice(0,260))}));await b.close()})()
