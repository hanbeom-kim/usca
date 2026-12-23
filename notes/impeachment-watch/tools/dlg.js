// 학교 상세 화면을 하나씩 열어 찍고, 넘침·작은 글자를 본다. node dlg.js <html> <out> <ids> [w] [scheme] [at]
const {chromium}=require('playwright');const fs=require('fs');
(async()=>{const [,,html,out,ids,W='375',scheme='light',at='now']=process.argv;fs.mkdirSync(out,{recursive:true});
const b=await chromium.launch(),w=+W,c=await b.newContext({viewport:{width:w,height:w<700?812:900},deviceScaleFactor:1,colorScheme:scheme,isMobile:w<700,hasTouch:w<700,timezoneId:'Asia/Seoul',locale:'ko-KR'});
const p=await c.newPage(),err=[];p.on('pageerror',e=>err.push(e.message));if(at!=='now')await p.clock.setFixedTime(new Date(at+'+09:00'));
await p.goto('file://'+html);await p.waitForTimeout(500);
const all=ids==='all'?await p.evaluate(()=>JSON.parse(document.getElementById('data').textContent).schools.map(s=>s.id)):ids.split(',');
let bad=0;for(const id of all){await p.evaluate(i=>location.hash=i,id);await p.waitForTimeout(ids==='all'?60:420);
const r=await p.evaluate(()=>{const d=document.getElementById('dg');if(!d.open)return {closed:1};const W=d.getBoundingClientRect(),o=[],s=new Set;d.querySelectorAll('*').forEach(e=>{const r=e.getBoundingClientRect();if(!r.width)return;if(r.right>W.right+1||r.left<W.left-1)if(!e.closest('svg'))o.push(e.tagName+'.'+(e.className.baseVal??e.className)+Math.round(r.right));if(e.childNodes.length&&[...e.childNodes].some(n=>n.nodeType===3&&n.textContent.trim())&&parseFloat(getComputedStyle(e).fontSize)<13)s.add(e.className)});return {h:d.scrollHeight,sw:d.scrollWidth,o:o.slice(0,4),s:[...s]}});
if(ids!=='all'||r.closed||r.o.length||r.s.length||r.sw>w){console.log(id,JSON.stringify(r));bad++}
if(ids!=='all'){await p.evaluate(()=>{const d=document.getElementById('dg');d.style.height=d.scrollHeight+'px';d.style.position='absolute';});await p.setViewportSize({width:w,height:Math.min(4200,r.h||812)});await p.waitForTimeout(250);await p.screenshot({path:`${out}/${id}.png`});await p.setViewportSize({width:w,height:w<700?812:900});await p.evaluate(()=>{const d=document.getElementById('dg');d.style.height='';d.style.position=''})}}
console.log('학교',all.length,'문제',ids==='all'?bad:'-','오류',err.length,err.slice(0,4));await b.close()})()
