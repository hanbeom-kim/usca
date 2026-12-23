// node shot.js <html> <outdir> [now|2026-12-23T13:20:00] [w] [scheme]
const {chromium}=require('playwright');const fs=require('fs');
(async()=>{const [,,html,out,at='now',W='375',scheme='light',tabs='now,news,schools,schedule,background']=process.argv;fs.mkdirSync(out,{recursive:true});
const b=await chromium.launch(),w=+W,c=await b.newContext({viewport:{width:w,height:w<700?812:900},deviceScaleFactor:1,colorScheme:scheme,isMobile:w<700,hasTouch:w<700,timezoneId:'Asia/Seoul',locale:'ko-KR'});
const p=await c.newPage(),err=[];p.on('pageerror',e=>err.push(e.message));p.on('console',m=>m.type()==='error'&&!/ERR_|Failed to load/.test(m.text())&&err.push(m.text()));
if(at!=='now')await p.clock.setFixedTime(new Date(at+'+09:00'));
for(const t of tabs.split(',')){await p.goto('file://'+html+'#'+t);await p.waitForTimeout(700);
const r=await p.evaluate(()=>{const W=document.documentElement.clientWidth,o=[];const vis=e=>{const r=e.getBoundingClientRect();return r.width&&r.height&&getComputedStyle(e).visibility!=='hidden'};
 const sc=e=>{while(e=e.parentElement){const s=getComputedStyle(e);if(/(auto|scroll)/.test(s.overflowX))return true}return false};
 document.querySelectorAll('body *').forEach(e=>{if(!vis(e)||e.closest('dialog:not([open])'))return;const r=e.getBoundingClientRect();if((r.right>W+1||r.left<-1)&&!sc(e)&&!e.closest('svg')&&!e.closest('.vh'))o.push(e.tagName+'.'+(e.className.baseVal??e.className)+' '+Math.round(r.left)+'~'+Math.round(r.right))});
 const small=new Map;const tw=document.createTreeWalker(document.body,NodeFilter.SHOW_TEXT);while(tw.nextNode()){const n=tw.currentNode,q=n.parentElement;if(!n.textContent.trim()||!vis(q)||q.closest('script,style,noscript,.vh,dialog:not([open])'))continue;const f=parseFloat(getComputedStyle(q).fontSize);if(f<13&&!q.closest('svg'))small.set(q.className||q.tagName,f)}
 const tap=[...document.querySelectorAll('a,button,summary,input')].filter(e=>vis(e)&&!e.closest('dialog:not([open])')).map(e=>[e,e.getBoundingClientRect()]).filter(([e,r])=>r.height<34&&!e.closest('svg')).map(([e,r])=>(e.className||e.tagName)+':'+Math.round(r.height));
 return {sw:document.documentElement.scrollWidth,h:document.body.scrollHeight,over:o.slice(0,6),small:[...small].slice(0,6),tap:[...new Set(tap)].slice(0,8)}});
console.log(t,JSON.stringify(r));await p.screenshot({path:`${out}/${t}.png`,fullPage:true})}
console.log('오류',err.length,err.slice(0,5));await b.close()})()
