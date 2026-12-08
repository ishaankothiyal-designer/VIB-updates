// Draw the service timeline chronologically when its story card becomes readable.
(()=>{
 const card=document.querySelector('#deck .c-service');if(!card)return;
 const lines=[...card.querySelectorAll('svg polyline')];
 const points=[...card.querySelectorAll('svg circle')];
 const years=[...card.querySelectorAll('.days span')];
 const chip=card.querySelector('.chip');let shown=false,animations=[];
 function clear(){animations.forEach(a=>a.cancel());animations=[]}
 function reset(){
  clear();const reduced=matchMedia('(prefers-reduced-motion: reduce)').matches;
  lines.forEach(line=>{const length=line.getTotalLength();line.style.strokeDasharray=length;line.style.strokeDashoffset=reduced?'0':length});
  [...points,...years,chip].forEach(e=>e.style.opacity=reduced?'1':'0');
 }
 function animate(el,frames,options){const a=el.animate(frames,{fill:'forwards',...options});animations.push(a)}
 function play(){
  reset();
  if(matchMedia('(prefers-reduced-motion: reduce)').matches)return;
  lines.forEach((line,i)=>animate(line,[{strokeDashoffset:line.getTotalLength()},{strokeDashoffset:0}],{duration:i?700:1200,delay:i?1200:0,easing:'linear'}));
  const at=x=>x<=136?(x-8)/128*1200:1200+(x-136)/64*700;
  points.forEach(point=>animate(point,[{opacity:0},{opacity:1}],{duration:180,delay:Math.max(0,at(Number(point.getAttribute('cx')))-70),easing:'ease-out'}));
  years.forEach((year,i)=>animate(year,[{opacity:0},{opacity:1}],{duration:180,delay:Math.max(0,at(8+i*32)-70),easing:'ease-out'}));
  animate(chip,[{opacity:0,transform:'translateY(4px)'},{opacity:1,transform:'translateY(0)'}],{duration:300,delay:1900,easing:'ease-out'});
 }
 function sync(){const presented=card.getAttribute('aria-hidden')==='false';if(presented&&Number(card.style.opacity)>.5&&!shown){shown=true;play()}if(!presented&&shown){shown=false;reset()}}
 new MutationObserver(sync).observe(card,{attributes:true,attributeFilter:['style','aria-hidden']});
 document.addEventListener('visibilitychange',()=>animations.filter(a=>a.playState!=='finished').forEach(a=>document.hidden?a.pause():a.play()));reset();sync();
})();
