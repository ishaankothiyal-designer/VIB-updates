// Draw the service timeline chronologically when its story card becomes readable.
(()=>{
 const card=document.querySelector('#deck .c-service');if(!card)return;
 const lines=[...card.querySelectorAll('svg polyline')];
 const points=[...card.querySelectorAll('svg circle')];
 const years=[...card.querySelectorAll('.days span')];
 const chip=card.querySelector('.record-alert'),mobile=matchMedia('(max-width:820px)'),stage=document.querySelector('#stage');let shown=false,animations=[];
 function clear(){animations.forEach(a=>a.cancel());animations=[]}
 function reset(){
  clear();const reduced=matchMedia('(prefers-reduced-motion: reduce)').matches;
  lines.forEach(line=>{const length=line.getTotalLength();line.style.strokeDasharray=length;line.style.strokeDashoffset=reduced?'0':length});
  [...points,...years].forEach(e=>e.style.opacity=reduced?'1':'0');
  chip.style.opacity=reduced||mobile.matches?'1':'0';
 }
 function animate(el,frames,options){const a=el.animate(frames,{fill:'forwards',...options});animations.push(a)}
 function play(){
  reset();
  if(matchMedia('(prefers-reduced-motion: reduce)').matches)return;
  lines.forEach((line,i)=>animate(line,[{strokeDashoffset:line.getTotalLength()},{strokeDashoffset:0}],{duration:i?700:1200,delay:i?1200:0,easing:'linear'}));
  const at=x=>x<=123.2?(x-8)/115.2*1200:1200+(x-123.2)/76.8*700;
  points.forEach(point=>animate(point,[{opacity:0},{opacity:1}],{duration:180,delay:Math.max(0,at(Number(point.getAttribute('cx')))-70),easing:'ease-out'}));
  years.forEach((year,i)=>animate(year,[{opacity:0},{opacity:1}],{duration:180,delay:Math.max(0,at(8+i*38.4)-70),easing:'ease-out'}));
  if(!mobile.matches)animate(chip,[{opacity:0,transform:'translateY(4px)'},{opacity:1,transform:'translateY(0)'}],{duration:300,delay:1900,easing:'ease-out'});
 }
 function sync(){const presented=mobile.matches?stage.dataset.mobileCardsVisible==='true'&&card.classList.contains('mobile-check-active'):card.getAttribute('aria-hidden')==='false'&&Number(card.style.opacity)>.5;if(presented&&!shown){shown=true;play()}if(!presented&&shown){shown=false;reset()}}
 new MutationObserver(sync).observe(card,{attributes:true,attributeFilter:['style','aria-hidden','class']});
 new MutationObserver(sync).observe(stage,{attributes:true,attributeFilter:['data-mobile-cards-visible']});mobile.addEventListener('change',sync);
 document.addEventListener('visibilitychange',()=>animations.filter(a=>a.playState!=='finished').forEach(a=>document.hidden?a.pause():a.play()));reset();sync();
})();
