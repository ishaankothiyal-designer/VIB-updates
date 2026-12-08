// Hold the first reading, roll back, then reveal the finding; records stay visible.
(()=>{
 const card=document.querySelector('#deck .p-odo');if(!card)return;
 const reels=[...card.querySelectorAll('.odometer-reel')];
 const outcomes=[card.querySelector('.odometer-drop'),card.querySelector('.record-alert')];
 const tool=card.querySelector('.odometer-screwdriver');
 const start='061840',end='042310';let visible=false,animations=[],run=0;
 function reset(){
  run++;animations.forEach(a=>a.cancel());animations=[];
  card.classList.remove('odometer-finding-ready','odometer-sequence-complete');outcomes.forEach(e=>e.setAttribute('aria-hidden','true'));
  reels.forEach((r,i)=>{r.textContent=start[i];r.style.transform='none'});
  if(tool){tool.style.opacity='0';tool.style.transform='none'}
 }
 async function play(){
  reset();const currentRun=run;
  try{
   // A stationary animation provides a cancellable, background-pausable 1s hold.
   const hold=card.querySelector('.odometer-visual').animate([{opacity:1},{opacity:1}],{duration:1000});
   animations.push(hold);await hold.finished;if(currentRun!==run)return;
   if(matchMedia('(prefers-reduced-motion: reduce)').matches){reels.forEach((r,i)=>r.textContent=end[i]);if(tool)tool.style.opacity='1'}
   else{
    if(tool){
     const enter=tool.animate([{opacity:0,transform:'translate3d(-100px,90px,0)'},{opacity:1,transform:'translate3d(0,0,0)'}],{duration:600,easing:'cubic-bezier(.22,1,.36,1)',fill:'forwards'});
     animations.push(enter);await enter.finished;if(currentRun!==run)return;
     const turn=tool.animate([{transform:'rotate(0deg) scaleY(1)'},{transform:'rotate(-7deg) scaleY(.84)',offset:.25},{transform:'rotate(7deg) scaleY(1)',offset:.75},{transform:'rotate(0deg) scaleY(1)'}],{duration:360,iterations:3,easing:'ease-in-out',fill:'forwards'});
     animations.push(turn);await turn.finished;if(currentRun!==run)return;

    }
    const rolls=[];
    reels.forEach((r,i)=>{
     const from=Number(start[i]),to=Number(end[i]);if(from===to)return;
     const steps=(from-to+10)%10+10;
     r.replaceChildren(...Array.from({length:steps+1},(_,n)=>{const digit=document.createElement('span');digit.textContent=(from-n%10+10)%10;return digit}));
     const roll=r.animate([{transform:'translateY(0)'},{transform:`translateY(-${steps}em)`}],{duration:1600+i*60,easing:'cubic-bezier(.22,1,.36,1)',fill:'forwards'});
     animations.push(roll);rolls.push(roll.finished);
    });
    await Promise.all(rolls);
   }
   if(currentRun!==run)return;
   card.classList.add('odometer-finding-ready');outcomes.forEach(e=>e.setAttribute('aria-hidden','false'));
   // Keep the story gate closed until the expanding finding is fully visible.
   if(!matchMedia('(prefers-reduced-motion: reduce)').matches){
    const reveal=card.querySelector('.odometer-visual').animate([{opacity:1},{opacity:1}],{duration:450});
    animations.push(reveal);await reveal.finished;
   }
   if(currentRun===run)card.classList.add('odometer-sequence-complete');
  }catch(error){if(error.name!=='AbortError')throw error}
 }
 function sync(){
  const presented=card.getAttribute('aria-hidden')==='false';
  const readable=presented&&Number(card.style.opacity)>.5;
  if(readable&&!visible){visible=true;play()}
  // Keep completion latched through the exit fade so gentle scrolling can leave.
  if(!presented&&visible){visible=false;reset()}
 }
 new MutationObserver(sync).observe(card,{attributes:true,attributeFilter:['style','aria-hidden']});
 document.addEventListener('visibilitychange',()=>animations.filter(a=>a.playState!=='finished').forEach(a=>document.hidden?a.pause():a.play()));reset();sync();
})();
