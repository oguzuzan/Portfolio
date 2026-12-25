{
const $=id=>document.getElementById(id),still=matchMedia('(prefers-reduced-motion:reduce)').matches;
const cards=[...document.querySelectorAll('.card')];

/* cards slide open as they arrive, and tilt under the pointer */
if(!still){
 const seen=new IntersectionObserver(es=>es.forEach(e=>{if(e.isIntersecting){e.target.classList.remove('wait');seen.unobserve(e.target)}}),{rootMargin:'0px 0px -8% 0px'});
 cards.forEach(c=>{if(c.getBoundingClientRect().top>innerHeight){c.classList.add('wait');seen.observe(c)}
  c.addEventListener('pointermove',e=>{const b=c.querySelector('.cover').getBoundingClientRect();c.style.setProperty('--x',((e.clientX-b.left)/b.width-.5)*2);c.style.setProperty('--y',Math.max(-1,Math.min(1,((e.clientY-b.top)/b.height-.5)*2)))})});
}

/* drawings only move while on screen */
const live=new IntersectionObserver(es=>es.forEach(e=>e.target.classList.toggle('off',!e.isIntersecting)),{rootMargin:'60px'});
document.querySelectorAll('.cover').forEach(c=>live.observe(c));

/* filters */
const bar=$('filters');
if(bar){bar.hidden=false;let filter='all';
 const show=()=>{$('grid').className=filter==='all'?'':'flat';cards.forEach(c=>{c.style.display=filter==='all'||c.dataset.g===filter?'':'none';c.classList.remove('wait')});bar.querySelectorAll('button').forEach(b=>b.setAttribute('aria-pressed',b.dataset.f===filter))};
 bar.onclick=e=>{const b=e.target.closest('button');if(!b||b.dataset.f===filter)return;filter=b.dataset.f;document.startViewTransition&&!still?document.startViewTransition(show):show()};
}

/* hero: the real notebook rank history */
const data=$('rank');
if(data){const K=JSON.parse(data.textContent);
const day=d=>new Date(d+'T12:00').toLocaleDateString(K.locale,{day:'numeric',month:'long',year:'numeric'});
const H=K.history,hero=$('hero'),svg=$('climb'),tag=$('tag'),num=tag.querySelector('b'),cap=tag.querySelector('span');
const lo=Math.min(...H.map(d=>d[1])),hi=Math.max(...H.map(d=>d[1]));
let pts=[],pos=still?1:0,free=still;
const measure=()=>{const w=svg.clientWidth,h=svg.clientHeight,edge=Math.max(30,w*.045),low=h*.86,top=Math.min(h*.5,Math.max(130,h*.36));pts=H.map((d,i)=>[i/(H.length-1)*(w-edge),low-(hi-d[1])/(hi-lo||1)*(low-top)]);pts.w=w;pts.h=h;hike()};
const hike=()=>{const f=pos*(H.length-1),i=Math.min(H.length-2,Math.floor(f)),u=f-i,a=pts[i],b=pts[i+1],x=a[0]+(b[0]-a[0])*u,y=a[1]+(b[1]-a[1])*u;
 const path=pts.slice(0,i+1).concat([[x,y]]).map((q,j)=>(j?'L':'M')+q[0].toFixed(1)+' '+q[1].toFixed(1)).join(''),all=pts.map((q,j)=>(j?'L':'M')+q[0].toFixed(1)+' '+q[1].toFixed(1)).join('');
 $('ridge').setAttribute('d',path);$('land').setAttribute('d',all+`H${pts.w}V${pts.h}H0Z`);
 for(const id of['dot','halo']){$(id).setAttribute('cx',x);$(id).setAttribute('cy',y)}
 const k=u>.5?i+1:i;num.textContent=Math.round(H[i][1]+(H[i+1][1]-H[i][1])*u);cap.textContent=k===H.length-1?K.label:day(H[k][0]);
 const end=pts[pts.length-1];tag.style.transform=`translate(${Math.min(pts.w-18,end[0]+14)-tag.offsetWidth}px,${hero.clientHeight-pts.h+end[1]-tag.offsetHeight-30}px)`};
let goal=1,run=0;const glide=()=>{pos+=(goal-pos)*.16;if(Math.abs(goal-pos)<.0008){pos=goal;run=0}else requestAnimationFrame(glide);hike()};
const go=g=>{goal=g;if(still){pos=g;hike()}else if(!run){run=1;requestAnimationFrame(glide)}};
const intro=t0=>{const step=t=>{const u=Math.max(0,Math.min(1,(t-t0)/2300));pos=u<.5?4*u*u*u:1-Math.pow(-2*u+2,3)/2;hike();u<1?requestAnimationFrame(step):free=true};requestAnimationFrame(step)};
hero.addEventListener('pointermove',e=>{if(!free||e.target.closest('a,button'))return;const b=svg.getBoundingClientRect();if(e.clientY<b.top){if(goal!==1)go(1);return}go(Math.max(0,Math.min(1,(e.clientX-b.left)/pts[pts.length-1][0])))});
for(const ev of['pointerleave','pointercancel'])hero.addEventListener(ev,()=>free&&go(1));


const heroSize=new ResizeObserver(measure);heroSize.observe(svg);measure();
document.fonts&&document.fonts.ready.then(hike);
if(!still)intro(performance.now()+350);
}
}
