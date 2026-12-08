(()=>{
 const stage=document.querySelector('#stage'),deck=document.querySelector('#deck');if(!stage||!deck)return;
 const media=matchMedia('(max-width:820px)'),cards=[...deck.children];
 function syncIllustrations(){
  const groups=[['.p-odo','.odometer-scene'],['.c-flood','.flood-visual,.flood-warning-icons'],['.c-service','svg,.days'],['.p-chal','.challan-print-visual'],['.p-legal','.legal-visual']];
  groups.forEach(([selector,visuals])=>{
   const card=deck.querySelector(selector),existing=card.querySelector('.mobile-illustration-slot');
   if(!media.matches){if(existing)existing.replaceWith(...existing.childNodes);return}
   if(existing)return;
   const nodes=[...card.querySelectorAll(visuals)],area=document.createElement('div');area.className='mobile-illustration-slot';
   nodes[0].before(area);area.append(...nodes);
  });
 }

 const intro=stage.querySelector('.car-intro h2'),originalIntro=intro.innerHTML;
 const indicator=document.createElement('div');indicator.className='mobile-card-indicator';indicator.setAttribute('aria-hidden','true');indicator.innerHTML=cards.map(()=>'<i></i>').join('');stage.append(indicator);
 const state=window.VIBMobileStory={index:0,progress:0,vehicleBox:null,fitCards};
 const challan=deck.querySelector('.p-chal'),sum=challan.querySelector('.record-summary'),sumText=sum.firstChild,small=sum.querySelector('small'),alert=challan.querySelector('.record-alert');
 const originalChallan=[sumText.textContent,small.textContent,alert.textContent];
 let fitFrame=0;
 function fitCards(){
  if(!media.matches||fitFrame)return;
  fitFrame=requestAnimationFrame(()=>{
   fitFrame=0;if(!media.matches)return;
   const bodies=cards.map(c=>c.querySelector('.card-body'));if(bodies.some(b=>!b))return;
   const space=Math.min(...cards.map(c=>{const s=getComputedStyle(c);return c.clientHeight-parseFloat(s.paddingTop)-parseFloat(s.paddingBottom)}));
   const heightAt=scale=>{bodies.forEach(b=>b.style.width=`${100/scale}%`);return Math.max(...bodies.map(b=>b.scrollHeight))*scale};
   let low=.35,high=1;if(heightAt(1)<=space)low=1;else for(let i=0;i<12;i++){const mid=(low+high)/2;if(heightAt(mid)<=space)low=mid;else high=mid;}
   bodies.forEach(b=>{b.style.width=`${100/low}%`;b.style.transformOrigin='top left';b.style.transform=`scale(${low})`});state.contentScale=low;
  });
 }
 document.fonts.ready.then(fitCards);
 const slot=document.createElement('div');slot.className='mobile-car-space';slot.setAttribute('aria-hidden','true');stage.append(slot);
 const outline=document.createElementNS('http://www.w3.org/2000/svg','svg');outline.setAttribute('width','0');outline.setAttribute('height','0');outline.setAttribute('aria-hidden','true');outline.style.position='absolute';outline.innerHTML='<defs><filter id="mobile-legal-outline" x="-10%" y="-10%" width="120%" height="120%"><feMorphology in="SourceAlpha" operator="dilate" radius="1.3" result="outline"/><feFlood flood-color="currentColor"/><feComposite in2="outline" operator="in"/><feMerge><feMergeNode/><feMergeNode in="SourceGraphic"/></feMerge></filter></defs>';stage.append(outline);
 const exitBlur=document.createElement('div');exitBlur.className='mobile-exit-blur';exitBlur.setAttribute('aria-hidden','true');stage.append(exitBlur);
 function measure(){fitCards();if(!media.matches){state.vehicleBox=null;return}const a=slot.getBoundingClientRect(),b=stage.getBoundingClientRect();state.vehicleBox={x:a.left-b.left,y:a.top-b.top,width:a.width,height:a.height}}
 function select(){if(!media.matches)return;const position=deck.scrollLeft,step=cards[0].offsetWidth+12;state.progress=Math.max(0,Math.min(cards.length-1,position/step));state.index=Math.round(state.progress);cards.forEach((card,i)=>card.classList.toggle('mobile-check-active',i===state.index));[...indicator.children].forEach((dot,i)=>dot.classList.toggle('active',i===state.index));deck.setAttribute('aria-label',`Vehicle checks, ${state.index+1} of ${cards.length}. Swipe horizontally to explore.`)}
 deck.addEventListener('scroll',select,{passive:true});deck.addEventListener('keydown',event=>{if(!media.matches||!['ArrowLeft','ArrowRight'].includes(event.key))return;event.preventDefault();const next=Math.max(0,Math.min(cards.length-1,state.index+(event.key==='ArrowRight'?1:-1)));deck.scrollTo({left:next*(cards[0].offsetWidth+12),behavior:matchMedia('(prefers-reduced-motion:reduce)').matches?'instant':'smooth'})});
 function apply(){syncIllustrations();if(media.matches){sumText.textContent='₹3,500 ';small.textContent='total outstanding · 2 challans';alert.textContent='2 unpaid challans found in 1 year';intro.innerHTML='<span>Let’s see what a used car</span><span class="mobile-condition-line">condition can look like</span>';deck.tabIndex=0;deck.setAttribute('role','region');select()}else{[sumText.textContent,small.textContent,alert.textContent]=originalChallan;intro.innerHTML=originalIntro;deck.removeAttribute('tabindex');deck.removeAttribute('role');deck.removeAttribute('aria-label');deck.scrollLeft=0}measure()}
 new ResizeObserver(measure).observe(slot);media.addEventListener('change',apply);window.addEventListener('resize',measure);apply();
})();

// Position feedback for the mobile risk carousel; desktop keeps its arrow controls.
(()=>{
 const track=document.querySelector('#risk-track');if(!track)return;
 const media=matchMedia('(max-width:820px)'),cards=[...track.children];
 const dots=document.createElement('div');dots.className='risk-mobile-indicators';dots.hidden=true;dots.setAttribute('aria-hidden','true');dots.innerHTML=cards.map(()=>'<i></i>').join('');track.parentElement.after(dots);
 function sync(){dots.hidden=!media.matches;if(!media.matches)return;const gap=parseFloat(getComputedStyle(track).columnGap)||0,step=cards[0].getBoundingClientRect().width+gap,index=Math.max(0,Math.min(cards.length-1,Math.round(track.scrollLeft/step)));[...dots.children].forEach((dot,i)=>dot.classList.toggle('active',i===index));}
 track.addEventListener('scroll',sync,{passive:true});new ResizeObserver(sync).observe(track);media.addEventListener('change',sync);sync();
})();

// Four decorative sheets: two on each side of the sample cover on mobile.
(()=>{
 const fan=document.querySelector('#sample .report-pivot');if(!fan)return;
 const media=matchMedia('(max-width:820px)');
 const extra=fan.querySelector('.report-leaf-3').cloneNode(true);extra.className='report-leaf report-leaf-mobile-extra';extra.alt='';extra.setAttribute('aria-hidden','true');
 function sync(){if(media.matches){if(!extra.isConnected)fan.insertBefore(extra,fan.querySelector('.report-leaf-front'))}else extra.remove()}
 media.addEventListener('change',sync);sync();
})();

// End the timed intro on the findings, discarding scroll carried through the animation.
(()=>{
 const stage=document.querySelector('#stage'),section=document.querySelector('#inside'),deck=document.querySelector('#deck');
 if(!stage||!section||!window.VIBMobileStory)return;
 const media=matchMedia('(max-width:820px)');let awaiting=false,lastWheel=0,touch=null;
 const entry=()=>scrollY+section.getBoundingClientRect().top;
 function pin(){const top=entry();if(Math.abs(scrollY-top)>.5)scrollTo({top,behavior:'instant'})}
 function release(){awaiting=false;stage.dataset.awaitingCardGesture='false'}
 function playing(){const r=section.getBoundingClientRect();return stage.dataset.introState==='playing'&&r.top<=1&&r.bottom>innerHeight}
 window.VIBMobileStory.showCards=()=>{
  awaiting=true;lastWheel=performance.now();stage.dataset.awaitingCardGesture='true';
  deck.scrollTo({left:0,behavior:'instant'});window.VIBMobileStory.index=0;window.VIBMobileStory.progress=0;pin();
 };
 window.addEventListener('wheel',event=>{
  if(!media.matches||event.ctrlKey||Math.abs(event.deltaX)>=Math.abs(event.deltaY))return;
  const now=performance.now(),fresh=now-lastWheel>220;lastWheel=now;
  if(playing()&&event.deltaY>0){event.preventDefault();pin();return}
  if(!awaiting)return;
  if(fresh){release();return}
  event.preventDefault();pin();
 },{capture:true,passive:false});
 window.addEventListener('touchstart',event=>{
  if(!media.matches)return;
  if(awaiting)release();
  touch=event.touches.length===1?[event.touches[0].clientX,event.touches[0].clientY]:null;
 },{capture:true,passive:true});
 window.addEventListener('touchmove',event=>{
  if(!media.matches||!touch||event.touches.length!==1)return;
  const p=event.touches[0],dy=touch[1]-p.clientY,dx=touch[0]-p.clientX;
  if((awaiting||playing())&&dy>0&&Math.abs(dy)>Math.abs(dx)){event.preventDefault();pin()}
 },{capture:true,passive:false});
 window.addEventListener('keydown',event=>{
  if(!media.matches||!awaiting||event.target.closest('input,textarea,select,[contenteditable="true"]'))return;
  if(['ArrowDown','PageDown',' '].includes(event.key)){
   if(event.repeat){event.preventDefault();pin()}else release();
  }
 },{capture:true,passive:false});
 window.addEventListener('scroll',()=>{
  if(!media.matches)return;
  const r=section.getBoundingClientRect();
  if(r.top>innerHeight*.5||r.bottom<=0){release();return}
  if((awaiting||playing())&&r.top<-.5&&r.bottom>innerHeight)pin();
 },{passive:true});
 media.addEventListener('change',()=>{if(!media.matches)release()});
})();

// Scale the complete receipt/printer composition into its mobile illustration area.
(()=>{
 const visual=document.querySelector('#deck .challan-print-visual');if(!visual)return;
 const media=matchMedia('(max-width:820px)'),content=document.createElement('div');content.className='challan-print-content';
 function sync(){if(media.matches){if(!content.isConnected){content.append(...visual.childNodes);visual.append(content)}}else if(content.isConnected)content.replaceWith(...content.childNodes)}
 media.addEventListener('change',sync);sync();
})();
