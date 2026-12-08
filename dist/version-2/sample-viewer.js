// Report pages presented as a paper stack, without page bending or flipping.
(()=>{
 const dialog=document.querySelector('#sample-modal');if(!dialog)return;
 const pages=[['assets/sample/report-front.png','Cover'],['assets/sample/report-page-2.png','Odometer reading'],['assets/sample/report-page-3.png','Pending challans'],['assets/sample/report-page-4.png','Ownership details']];
 const current=dialog.querySelector('[data-book-current]'),button=dialog.querySelector('[data-turn-page]');
 const sheet=dialog.querySelector('[data-book-sheet]'),sheetImage=dialog.querySelector('[data-book-turning]');
 const prev=dialog.querySelector('[data-book-prev]'),next=dialog.querySelector('[data-book-next]'),status=dialog.querySelector('[data-book-status]');
 const book=dialog.querySelector('.report-book'),reduced=matchMedia('(prefers-reduced-motion: reduce)');
 const backs=[1,2].map(depth=>{const img=document.createElement('img');img.className=`report-stack-back report-stack-back-${depth}`;img.alt='';img.setAttribute('aria-hidden','true');book.prepend(img);return img});
 pages.forEach(([src])=>{const preload=new Image();preload.src=src});
 let index=0,busy=false,trigger=null,run=0,animations=[],swipeStart=null,suppressClick=false;
 function update(){
  current.src=pages[index][0];current.alt=`Sample report page ${index+1}: ${pages[index][1]}`;
  backs.forEach((img,i)=>img.src=pages[(index+i+1)%pages.length][0]);
  status.textContent=`${index+1} / ${pages.length}`;
  prev.disabled=busy||index===0;next.disabled=busy||index===pages.length-1;
  button.setAttribute('aria-busy',String(busy));button.setAttribute('aria-label',`Sample report page ${index+1} of ${pages.length}: ${pages[index][1]}. Show ${index===pages.length-1?'first':'next'} page.`);
 }
 function cancel(){run++;animations.forEach(a=>a.cancel());animations=[];sheet.hidden=true;busy=false}
 async function turn(target){
  if(busy||!dialog.open||target<0||target>=pages.length||target===index)return;
  const token=++run,forward=target>index;busy=true;update();
  const incoming=new Image();incoming.src=pages[target][0];
  try{await incoming.decode()}catch{}
  if(token!==run||!dialog.open)return;
  if(reduced.matches){index=target;busy=false;update();return}
  sheetImage.src=pages[forward?index:target][0];sheet.hidden=false;
  if(forward){index=target;update()}
  const away={transform:'translate(-24%, -3%) rotate(-5deg) scale(.98)',opacity:0};
  const resting={transform:'translate(0, 0) rotate(0deg) scale(1)',opacity:1};
  const moving=sheet.animate(forward?[resting,away]:[away,resting],{duration:560,easing:'cubic-bezier(.22,1,.36,1)',fill:'forwards'});
  const lift=forward?button.animate([{transform:'translateY(12px) scale(.97)'},{transform:'translateY(0) scale(1)'}],{duration:560,easing:'cubic-bezier(.22,1,.36,1)'}):null;
  animations=[moving,...(lift?[lift]:[])];
  try{await moving.finished}catch{return}
  if(token!==run)return;
  if(!forward)index=target;
  sheet.hidden=true;animations.forEach(a=>a.cancel());animations=[];busy=false;update();
 }
 document.querySelectorAll('[data-sample]').forEach(opener=>opener.addEventListener('click',()=>{
  trigger=opener;cancel();index=0;update();dialog.showModal();dialog.scrollTop=0;dialog.querySelector('[data-close-sample]').focus({preventScroll:true});
 }));
 button.addEventListener('click',()=>{if(suppressClick){suppressClick=false;return}turn(index===pages.length-1?0:index+1)});
 prev.addEventListener('click',()=>turn(index-1));next.addEventListener('click',()=>turn(index+1));
 button.addEventListener('pointerdown',e=>{swipeStart={x:e.clientX,y:e.clientY};suppressClick=false});
 button.addEventListener('pointerup',e=>{if(!swipeStart)return;const dx=e.clientX-swipeStart.x,dy=e.clientY-swipeStart.y;swipeStart=null;if(Math.abs(dx)>35&&Math.abs(dx)>Math.abs(dy)){suppressClick=true;turn(index+(dx<0?1:-1))}});
 button.addEventListener('pointercancel',()=>swipeStart=null);
 document.addEventListener('keydown',e=>{if(!dialog.open||!['ArrowLeft','ArrowRight','Home','End'].includes(e.key))return;e.preventDefault();turn(e.key==='Home'?0:e.key==='End'?pages.length-1:index+(e.key==='ArrowRight'?1:-1))});
 dialog.querySelector('[data-close-sample]').addEventListener('click',()=>dialog.close());
 dialog.addEventListener('close',()=>{cancel();update();trigger?.focus({preventScroll:true})});
 dialog.addEventListener('click',e=>{if(e.target===dialog||e.target.classList.contains('report-book-viewport'))dialog.close()});
 update();
})();
