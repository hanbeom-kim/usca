{
const secs=[...document.querySelectorAll('main section')],links=[...document.querySelectorAll('#toc a')];
const cur=document.getElementById('cur'),pos=document.getElementById('pos'),prog=document.getElementById('prog'),btn=document.getElementById('tbb'),toc=document.getElementById('toc');
let idx=0;
const set=i=>{idx=i;cur.textContent=secs[i].dataset.t;pos.textContent=(i+1)+' / '+secs.length;links.forEach((a,k)=>a.classList.toggle('on',k===i))};
const io=new IntersectionObserver(es=>{for(const en of es){if(en.isIntersecting)set(secs.indexOf(en.target))}},{rootMargin:'-60px 0px -65% 0px'});
secs.forEach(s=>io.observe(s));
const onScroll=()=>{const h=document.documentElement;prog.style.width=Math.min(100,h.scrollTop/Math.max(1,h.scrollHeight-h.clientHeight)*100)+'%'};
addEventListener('scroll',onScroll,{passive:true});onScroll();
const open=v=>{toc.hidden=!v;btn.setAttribute('aria-expanded',v)};
btn.addEventListener('click',()=>open(toc.hidden));
links.forEach(a=>a.addEventListener('click',()=>open(false)));
addEventListener('keydown',e=>{if(e.key==='Escape')open(false)});
set(0);
}
