// Offer the quick check after the scroll-story's final registration prompt exits.
(()=>{
 const panel=document.querySelector('#floating-registration-panel');
 const ready=document.querySelector('#ready'),finalForm=document.querySelector('#final .shared-registration');
 if(!panel||!ready)return;
 let frame=0;
 function update(){
  frame=0;const header=document.querySelector('#nav').getBoundingClientRect().bottom;
  const promptPast=ready.getBoundingClientRect().bottom<=header;
  const end=finalForm.getBoundingClientRect();
  const finalVisible=end.top<innerHeight&&end.bottom>header;
  const modalOpen=!!document.querySelector('dialog[open],#sheet.open');
  const visible=promptPast&&!finalVisible&&!modalOpen&&!document.querySelector('#vib-page-loader');
  panel.classList.toggle('is-visible',visible);panel.inert=!visible;panel.setAttribute('aria-hidden',String(!visible));
 }
 function queue(){if(!frame)frame=requestAnimationFrame(update)}
 addEventListener('scroll',queue,{passive:true});addEventListener('resize',queue,{passive:true});addEventListener('pageshow',queue);
 document.querySelectorAll('dialog,#sheet').forEach(el=>new MutationObserver(queue).observe(el,{attributes:true,attributeFilter:['open','class']}));
 document.addEventListener('visibilitychange',queue);queue();
})();
