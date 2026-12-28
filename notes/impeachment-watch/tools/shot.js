// node shot.js <html> <outdir> [now|2026-12-23T13:20:00] [w] [light|dark] [보기 목록]
// 보기는 "주소" 또는 "주소@누를 것"이고 ;로 잇는다. 예: "days;schools@#cb [data-v=b]". 안 적으면 모든 보기를 본다
const {chromium}=require('playwright');const fs=require('fs');
const ALL='now;days;day-22;day-28;schools;schools@#gb [data-g=a];schools@#cb [data-v=a];schools@#cb [data-v=b];schools@#cb [data-v=c];schools@#cb [data-v=d];news;news@#th [data-t=gov];issues;issues@#ib [data-s=a];issues@#ib [data-s=c];issues@#ib [data-s=k]';
(async()=>{const [,,html,out,at='now',W='375',scheme='light',tabs=ALL]=process.argv;fs.mkdirSync(out,{recursive:true});
const b=await chromium.launch(),w=+W,c=await b.newContext({viewport:{width:w,height:w<700?812:900},deviceScaleFactor:1,colorScheme:scheme,isMobile:w<700,hasTouch:w<700,timezoneId:'Asia/Seoul',locale:'ko-KR'});
if(at!=='now')await c.clock.setFixedTime(new Date(at+'+09:00')); // 시계는 쪽마다가 아니라 한 번만 맞춘다. 네 쪽이 함께 맞추면 가끔 깨진다
const err=[],todo=tabs.split(';').map((t,i)=>[i,t]),out2=[];
/* 네 쪽을 나란히 연다. 하나씩 열면 다 보는 데 네 배 걸린다 */
await Promise.all([1,2,3,4].map(async()=>{const p=await c.newPage();p.on('pageerror',e=>err.push(e.message));p.on('console',m=>m.type()==='error'&&!/ERR_|Failed to load|Access to font/.test(m.text())&&err.push(m.text()));
while(todo.length){const [no,t]=todo.shift(),[h,sel]=t.split('@'),name=h+(sel?'_'+(sel.match(/data-(\w+=\w+)/)||[0,'x'])[1].replace('=',''):'');
await p.goto('about:blank');await p.goto('file://'+html+'#'+h);await p.waitForTimeout(500);
if(sel){if(sel.startsWith('#cb')&&w<1000)await p.click('#sb [data-s=c]');await p.click(sel);await p.waitForTimeout(700);await p.evaluate(()=>scrollTo(0,0));await p.waitForTimeout(200)}
const r=await p.evaluate(()=>{const W=document.documentElement.clientWidth,o=[];
 const vis=e=>{const r=e.getBoundingClientRect();return r.width&&r.height&&getComputedStyle(e).visibility!=='hidden'};
 const sc=e=>{while(e=e.parentElement){const s=getComputedStyle(e);if(/(auto|scroll)/.test(s.overflowX))return true}return false};
 document.querySelectorAll('body *').forEach(e=>{if(!vis(e)||e.closest('dialog:not([open])'))return;const r=e.getBoundingClientRect();if((r.right>W+1||r.left<-1)&&!sc(e)&&!e.closest('svg')&&!e.closest('.vh'))o.push(e.tagName+'.'+(e.className.baseVal??e.className)+' '+Math.round(r.left)+'~'+Math.round(r.right))});
 const texts=skip=>{const l=[],k=document.createTreeWalker(document.body,NodeFilter.SHOW_TEXT);while(k.nextNode()){const q=k.currentNode.parentElement;if(k.currentNode.textContent.trim()&&vis(q)&&!q.closest(skip))l.push([k.currentNode,q])}return l};
 const small=new Map;texts('script,style,noscript,svg,.vh,dialog:not([open])').forEach(([n,q])=>{const f=parseFloat(getComputedStyle(q).fontSize);if(f<13)small.set(q.className||q.tagName,f)});
 /* 글자와 바탕의 명암비. 3 아래면 읽히지 않는 글자다(이름이 겹친 스타일이 다른 칸을 덮은 적이 있다) */
 const rgb=v=>{const m=(v.match(/[\d.]+/g)||[0,0,0,0]).map(Number);return [m[0],m[1],m[2],m[3]??1]},mix=(f,b)=>[0,1,2].map(i=>f[i]*f[3]+b[i]*(1-f[3])).concat(1);
 const lum=c=>{const [r,g,b]=c.map(v=>{v/=255;return v<=.03928?v/12.92:((v+.055)/1.055)**2.4});return .2126*r+.7152*g+.0722*b},cr=(x,y)=>{const [p,q]=[lum(x),lum(y)].sort((m,n)=>n-m);return (p+.05)/(q+.05)};
 const under=e=>{const st=[];for(;e;e=e.parentElement){const c=rgb(getComputedStyle(e).backgroundColor);if(c[3]>0)st.push(c);if(c[3]===1)break}let b=matchMedia('(prefers-color-scheme:dark)').matches?[7,17,31,1]:[255,255,255,1];st.reverse().forEach(f=>{b=mix(f,b)});return b};
 const low=new Map;texts('script,style,noscript,svg,.vh,dialog:not([open]),[aria-hidden=true]').forEach(([n,q])=>{const f=rgb(getComputedStyle(q).color),b=under(q),r=cr(mix(f,b),b),k=q.tagName+'.'+q.className;if(r<3&&!low.has(k))low.set(k,k+' '+r.toFixed(1)+' '+n.textContent.trim().slice(0,14))});
 /* 자리를 따로 잡은 이름표끼리 겹치는 곳 */
 const hit=[],ab=[...document.querySelectorAll('.tc p,.hr span,.vx span,.tx i')].filter(vis).map(e=>[e,e.getBoundingClientRect()]);
 ab.forEach(([a,r],i)=>ab.slice(i+1).forEach(([b,q])=>{if(a.parentElement===b.parentElement&&r.left<q.right-1&&q.left<r.right-1)hit.push(a.textContent.trim().slice(0,12)+'×'+b.textContent.trim().slice(0,12))}));
 /* 날짜 그림: 숫자가 두 줄로 쪼개지거나 칸이 옆 날짜를 넘는지 */
 document.querySelectorAll('.hg a').forEach(a=>{const w=a.getBoundingClientRect(),q=a.querySelector('.sq').getBoundingClientRect(),t=a.querySelector('.n').getBoundingClientRect();if(!w.width)return;if(q.width>w.width+1)hit.push('날짜 칸 넘침 '+Math.round(q.width)+'>'+Math.round(w.width));if(t.height>30)hit.push('숫자 줄바꿈')});
 const nan=/NaN|undefined|Infinity/.test(document.querySelector('main').innerText+[...document.querySelectorAll('main svg path,main [style]')].map(e=>(e.getAttribute('d')||'')+(e.getAttribute('style')||'')).join(''))?['있음']:[];
 const tap=[...document.querySelectorAll('a,button,summary')].filter(e=>vis(e)&&!e.closest('dialog:not([open])')&&!e.closest('svg')).map(e=>[e,e.getBoundingClientRect()]).filter(([e,r])=>r.height<34).map(([e,r])=>(e.className||e.tagName)+':'+Math.round(r.height));
 return {low:[...low.values()].slice(0,8),sw:document.documentElement.scrollWidth,h:document.body.scrollHeight,over:o.slice(0,6),small:[...small].slice(0,6),hit:hit.slice(0,6),nan,tap:[...new Set(tap)].slice(0,8)}});
const bad=['low','over','small','hit','nan'].filter(k=>r[k].length);
out2[no]=[bad.length||r.sw>w?'!!':'ok',name,r.h+'px',bad.map(k=>k+' '+JSON.stringify(r[k])).join(' '),r.tap.length?'작은 누를 곳 '+r.tap.join(' '):''].join(' ');
await p.screenshot({path:`${out}/${name}.png`,fullPage:true})}}));
console.log(out2.join('\n'));console.log('오류',err.length,err.slice(0,5));await b.close()})()
