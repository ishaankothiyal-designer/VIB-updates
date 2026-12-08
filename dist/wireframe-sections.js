// Lower-page behavior, using the retained source's form formatter and plan sheet.
const sharedRegistration = document.querySelector('#registration');
const registrationMessage = document.querySelector('#form-message');
const allRegistrations = [...document.querySelectorAll('[data-plate-form] input'), sharedRegistration].filter(Boolean);
allRegistrations.forEach(input => input.addEventListener('input', () => {
  const value = fmtPlate(input.value);
  if (input === sharedRegistration) input.value = value;
  allRegistrations.forEach(other => { if (other !== input) other.value = value; });
  sharedRegistration?.removeAttribute('aria-invalid');
  if (registrationMessage) registrationMessage.textContent = '';
}));
let selectedDelivery = '';
document.querySelectorAll('.wf-content [data-plan]').forEach(link => link.addEventListener('click', () => {
  selectedDelivery = link.dataset.plan;
  const deliveryLabel = document.querySelector('#selected-delivery');
  if (deliveryLabel) deliveryLabel.textContent = 'Delivery option: ' + (selectedDelivery === 'express' ? 'Express · ₹900' : 'Standard · ₹800') + ' (working price)';
  document.querySelector('#sheet input[value="' + selectedDelivery + '"]').checked = true;
  updatePay();
  (sharedRegistration || document.querySelector('#hero-registration'))?.focus({preventScroll:true});
}));
document.querySelector('#registration-form')?.addEventListener('submit', event => {
  event.preventDefault();
  sharedRegistration.value = fmtPlate(sharedRegistration.value);
  if (!validPlate(sharedRegistration.value)) {
    sharedRegistration.setAttribute('aria-invalid','true');
    registrationMessage.className = 'error';
    registrationMessage.textContent = 'Enter a valid car number, such as HR 26 DQ 4021.';
    sharedRegistration.focus(); return;
  }
  registrationMessage.className = '';
  registrationMessage.textContent = 'Prototype only. No lookup or order has been made.';
  openSheet(sharedRegistration.value, selectedDelivery || undefined);
});
// Delivery-sheet keyboard support and focus restoration.
const deliverySheet = document.querySelector('#sheet');
let deliveryTrigger = null;
deliverySheet.inert = !deliverySheet.classList.contains('open');
document.querySelector('[data-close-sheet]').addEventListener('click', closeSheet);
new MutationObserver(() => {
  const open = deliverySheet.classList.contains('open');
  deliverySheet.inert = !open;
  if (open) {
    if (!deliverySheet.contains(document.activeElement)) deliveryTrigger = document.activeElement;
  } else if (deliveryTrigger instanceof HTMLElement) {
    deliveryTrigger.focus({preventScroll:true});
  }
}).observe(deliverySheet, {attributes:true,attributeFilter:['class']});
deliverySheet.addEventListener('keydown', event => {
  if (event.key !== 'Tab') return;
  const items = [...deliverySheet.querySelectorAll('button:not([disabled]),input:not([disabled])')];
  const first = items[0], last = items[items.length-1];
  if (event.shiftKey && document.activeElement === first) {event.preventDefault();last.focus();}
  else if (!event.shiftKey && document.activeElement === last) {event.preventDefault();first.focus();}
});

// Risk cards: native touch/trackpad scrolling plus buttons and keyboard controls.
const riskTrack = document.querySelector('#risk-track');
const previousRisk = document.querySelector('[data-risk-prev]');
const nextRisk = document.querySelector('[data-risk-next]');
const reducedRiskMotion = matchMedia('(prefers-reduced-motion: reduce)');
function riskStep(){return riskTrack.firstElementChild.getBoundingClientRect().width + parseFloat(getComputedStyle(riskTrack).columnGap);}
function updateRiskControls(){
  const max = riskTrack.scrollWidth - riskTrack.clientWidth;
  previousRisk.disabled = riskTrack.scrollLeft <= 2;
  nextRisk.disabled = riskTrack.scrollLeft >= max - 2;
  riskTrack.parentElement.classList.toggle('at-end', nextRisk.disabled);
  riskTrack.parentElement.classList.toggle('at-start', previousRisk.disabled);
}
function moveRisk(direction){riskTrack.scrollBy({left:riskStep()*direction,behavior:reducedRiskMotion.matches?'instant':'smooth'});}
previousRisk.addEventListener('click',()=>moveRisk(-1));
nextRisk.addEventListener('click',()=>moveRisk(1));
riskTrack.addEventListener('scroll',updateRiskControls,{passive:true});
riskTrack.addEventListener('keydown',event=>{
  if(event.target!==riskTrack)return;
  if(event.key==='ArrowRight'||event.key==='ArrowLeft'){event.preventDefault();moveRisk(event.key==='ArrowRight'?1:-1);}
  if(event.key==='Home'||event.key==='End'){event.preventDefault();riskTrack.scrollTo({left:event.key==='Home'?0:riskTrack.scrollWidth,behavior:reducedRiskMotion.matches?'instant':'smooth'});}
});
new ResizeObserver(updateRiskControls).observe(riskTrack);
updateRiskControls();

// A one-time entrance when the risk cards enter the viewport.
const riskEntranceObserver = new IntersectionObserver(entries => {
  if (!entries.some(entry => entry.isIntersecting)) return;
  riskEntranceObserver.disconnect();
  if (reducedRiskMotion.matches || matchMedia('(max-width:820px)').matches) return;
  riskTrack.animate([
    {transform:'translateX(20%)'},
    {transform:'translateX(0)'}
  ], {duration:1400,easing:'cubic-bezier(0.25,0.1,0.25,1)',fill:'backwards'});
}, {threshold:.15,rootMargin:'0px 0px -12% 0px'});
riskEntranceObserver.observe(riskTrack);

// Header login and registration gating are handled by login-overlay.js.

// Start once the section midpoint reaches the viewport's central band.
const reportFan = document.querySelector('.report-fan');
if (reportFan) {
  let reportStarted = false;
  let reportObserver;
  const centerMarker = document.createElement('span');
  centerMarker.className = 'report-center-trigger';
  centerMarker.setAttribute('aria-hidden', 'true');
  document.querySelector('#sample').append(centerMarker);
  const observeReportCenter = () => {
    if (reportStarted) return;
    reportObserver?.disconnect();
    const mobileSample=matchMedia('(max-width:820px)').matches;
    const inset = mobileSample?0:Math.max(0, Math.floor(innerHeight * .46));
    reportObserver = new IntersectionObserver(([entry]) => {
      if (reportStarted || !entry.isIntersecting) return;
      reportStarted = true;
      reportObserver.disconnect();
      removeEventListener('resize', observeReportCenter);
      centerMarker.remove();
      Promise.all([...reportFan.querySelectorAll('img')].map(image => image.decode().catch(() => {})))
        .then(() => requestAnimationFrame(() => reportFan.classList.add('has-entered')));
    }, { rootMargin: `-${inset}px 0px -${inset}px 0px`, threshold: mobileSample?.2:0 });
    reportObserver.observe(mobileSample?document.querySelector('#sample .sample-cover'):centerMarker);
  };
  observeReportCenter();
  addEventListener('resize', observeReportCenter, { passive: true });
}

// Continuous source-logo belt with native scrolling and wheel/drag control.
const sourceMarquee = document.querySelector('.source-marquee');
if (sourceMarquee) {
  const reducedSourceMotion=matchMedia('(prefers-reduced-motion: reduce)');
  const group=sourceMarquee.querySelector('.source-marquee-group');
  let sourceVisible=false,sourceFrame=0,lastSourceTime=null,sourceOffset=0,expectedLeft=0,dragX=null;
  const period=()=>group.getBoundingClientRect().width;
  function setSourceOffset(value){const width=period();if(!width)return;sourceOffset=(value%width+width)%width;sourceMarquee.scrollLeft=sourceOffset;expectedLeft=sourceMarquee.scrollLeft}
  function tickSource(now){
    sourceFrame=0;
    if(!sourceVisible||document.hidden||reducedSourceMotion.matches){lastSourceTime=null;return}
    if(Math.abs(sourceMarquee.scrollLeft-expectedLeft)>2)sourceOffset=sourceMarquee.scrollLeft;
    const delta=lastSourceTime===null?0:Math.min(now-lastSourceTime,50);lastSourceTime=now;
    setSourceOffset(sourceOffset+period()*delta/36000);
    sourceFrame=requestAnimationFrame(tickSource);
  }
  function syncSourceMotion(){if(sourceFrame)cancelAnimationFrame(sourceFrame);sourceFrame=0;lastSourceTime=null;if(sourceVisible&&!document.hidden&&!reducedSourceMotion.matches)sourceFrame=requestAnimationFrame(tickSource)}
  new IntersectionObserver(([entry])=>{sourceVisible=entry.isIntersecting;syncSourceMotion()}).observe(sourceMarquee);
  sourceMarquee.addEventListener('wheel',event=>{
    // Only horizontal gestures control the belt; vertical gestures scroll the page.
    if(reducedSourceMotion.matches||event.ctrlKey||Math.abs(event.deltaX)<=Math.abs(event.deltaY))return;
    const delta=event.deltaX*(event.deltaMode===1?16:event.deltaMode===2?sourceMarquee.clientWidth:1);
    if(delta){event.preventDefault();setSourceOffset(sourceOffset+delta)}
  },{passive:false});
  sourceMarquee.addEventListener('pointerdown',event=>{if(event.pointerType!=='mouse'||event.button!==0||reducedSourceMotion.matches)return;dragX=event.clientX;sourceMarquee.setPointerCapture(event.pointerId);sourceMarquee.classList.add('is-dragging');event.preventDefault()});
  sourceMarquee.addEventListener('pointermove',event=>{if(dragX===null)return;setSourceOffset(sourceOffset+dragX-event.clientX);dragX=event.clientX});
  const stopSourceDrag=()=>{dragX=null;sourceMarquee.classList.remove('is-dragging')};
  sourceMarquee.addEventListener('pointerup',stopSourceDrag);sourceMarquee.addEventListener('pointercancel',stopSourceDrag);
  document.addEventListener('visibilitychange',syncSourceMotion);reducedSourceMotion.addEventListener('change',syncSourceMotion);
}

// Imported certification sequence: source-site visuals and interaction.
(() => {
const motionReduced=matchMedia("(prefers-reduced-motion: reduce)").matches;
// Time, rather than page scroll, drives the three-step certification sequence.
const howSection=document.querySelector('.how');
if(howSection){
  const visual=howSection.querySelector('.cert-visual');
  const stepsRoot=howSection.querySelector('.steps');
  const steps=[...howSection.querySelectorAll('.step')];
  const panels=[...howSection.querySelectorAll('.cert-variant')];
  const track=howSection.querySelector('.steps-track');
  const mobileHow=matchMedia('(max-width:820px)');
  const tabs=howSection.querySelector('.steps-tabs');
  let carouselInteracting=false,carouselTimer=0,autoScrollUntil=0;
  function alignMobileStep(index,animate=true){
    if(!mobileHow.matches||(animate&&carouselInteracting))return;
    autoScrollUntil=performance.now()+700;
    tabs.scrollTo({left:steps[index].offsetLeft-steps[0].offsetLeft,
      behavior:animate&&!motionReduced?'smooth':'instant'});
  }
  const plate=howSection.querySelector('.cert-reg-text');
  const fullRegistration='DL 03 AB 1234';
  const stepDuration=5000,totalDuration=stepDuration*steps.length;
  let activeStep=-1,elapsed=0,lastTime=null,frame=0,inView=false,paused=motionReduced;
  function renderHow(){
    const index=Math.min(steps.length-1,Math.floor(elapsed/stepDuration));
    const progress=elapsed/totalDuration;
    stepsRoot.style.setProperty('--how-progress',progress);
    track.setAttribute('aria-valuenow',String(Math.round(progress*100)));
    if(index!==activeStep){
      activeStep=index;
      alignMobileStep(index);
      steps.forEach((step,i)=>{
        step.classList.toggle('active',i===index);
        step.classList.toggle('completed',i<index);
        step.setAttribute('aria-selected',String(i===index));
        step.tabIndex=i===index?0:-1;
        panels[i].classList.toggle('is-active',i===index);
        panels[i].setAttribute('aria-hidden',String(i!==index));
        panels[i].inert=i!==index;
      });
    }
    const characters=motionReduced?fullRegistration.length:Math.max(0,Math.min(fullRegistration.length,Math.floor((elapsed-350)/145)));
    const registration=index===0?fullRegistration.slice(0,characters):fullRegistration;
    if(plate.textContent!==registration)plate.textContent=registration;
  }
  function tickHow(now){
    frame=0;
    if(!inView||paused||document.hidden){lastTime=null;return}
    if(lastTime!==null)elapsed=(elapsed+Math.min(now-lastTime,100))%totalDuration;
    lastTime=now;
    renderHow();
    frame=requestAnimationFrame(tickHow);
  }
  function syncHowPlayback(){
    if(frame)cancelAnimationFrame(frame);
    frame=0;lastTime=null;
    howSection.classList.toggle('cert-is-paused',paused||!inView||document.hidden);
    if(inView&&!paused&&!document.hidden)frame=requestAnimationFrame(tickHow);
  }
  function chooseHow(index,focusHeading=false){
    elapsed=index*stepDuration;
    lastTime=null;
    renderHow();
    if(focusHeading)steps[index].focus({preventScroll:true});
  }
  steps.forEach((step,index)=>{
    step.addEventListener('click',()=>chooseHow(index));
    step.addEventListener('keydown',event=>{
      let next=index;
      if(event.key==='ArrowDown'||(mobileHow.matches&&event.key==='ArrowRight'))next=(index+1)%steps.length;
      else if(event.key==='ArrowUp'||(mobileHow.matches&&event.key==='ArrowLeft'))next=(index+steps.length-1)%steps.length;
      else if(event.key==='Home')next=0;
      else if(event.key==='End')next=steps.length-1;
      else return;
      event.preventDefault();chooseHow(next,true);
    });
  });
  tabs.addEventListener('wheel',event=>{
    if(!mobileHow.matches||Math.abs(event.deltaX)<=Math.abs(event.deltaY))return;
    carouselInteracting=true;autoScrollUntil=0;
    clearTimeout(carouselTimer);carouselTimer=setTimeout(releaseCarousel,180);
  },{passive:true});
  tabs.addEventListener('pointerdown',()=>{
    if(!mobileHow.matches)return;
    carouselInteracting=true;autoScrollUntil=0;
  },{passive:true});
  function releaseCarousel(){carouselInteracting=false}
  window.addEventListener('pointerup',releaseCarousel,{passive:true});
  tabs.addEventListener('pointercancel',releaseCarousel,{passive:true});
  tabs.addEventListener('scroll',()=>{
    if(!mobileHow.matches||performance.now()<autoScrollUntil)return;
    carouselInteracting=true;
    clearTimeout(carouselTimer);
    carouselTimer=setTimeout(()=>{
      let nearest=0,distance=Infinity;
      steps.forEach((step,i)=>{
        const gap=Math.abs(step.offsetLeft-steps[0].offsetLeft-tabs.scrollLeft);
        if(gap<distance){distance=gap;nearest=i}
      });
      carouselInteracting=false;
      if(nearest!==activeStep)chooseHow(nearest);
      syncHowPlayback();
    },140);
  },{passive:true});
  const howVisibility=new IntersectionObserver(entries=>{
    inView=entries[0].isIntersecting;
    syncHowPlayback();
  },{threshold:.25});
  howVisibility.observe(howSection);
  document.addEventListener('visibilitychange',syncHowPlayback);
  function measureHow(){
    const scale=Math.min(mobileHow.matches?.74:1,visual.clientWidth/517);
    tabs.setAttribute('aria-orientation',mobileHow.matches?'horizontal':'vertical');
    if(mobileHow.matches)alignMobileStep(Math.max(0,activeStep),false);
    else{tabs.scrollLeft=0;carouselInteracting=false}
    visual.style.setProperty('--cert-scale',scale);
    visual.style.setProperty('--cert-height',`${517*scale}px`);
  }
  window.addEventListener('resize',measureHow,{passive:true});
  window.addEventListener('pageshow',measureHow);
  measureHow();renderHow();syncHowPlayback();
}



})();

// Testimonials: native swipe/trackpad scrolling, buttons and keyboard navigation.
(() => {
 const track=document.querySelector('#testimonial-track');
 if(!track)return;
 const previous=document.querySelector('[data-testimonial-prev]');
 const next=document.querySelector('[data-testimonial-next]');
 const reduced=matchMedia('(prefers-reduced-motion: reduce)');
 const sync=()=>{previous.disabled=track.scrollLeft<2;next.disabled=track.scrollLeft+track.clientWidth>=track.scrollWidth-2;track.parentElement.classList.toggle('has-scrolled',track.scrollLeft>2);};
 function move(direction){
  const distance=track.firstElementChild.getBoundingClientRect().width+parseFloat(getComputedStyle(track).columnGap);
  track.scrollBy({left:distance*direction,behavior:reduced.matches?'instant':'smooth'});
 }
 previous.addEventListener('click',()=>move(-1));
 next.addEventListener('click',()=>move(1));
 track.addEventListener('scroll',sync,{passive:true});
 track.addEventListener('keydown',event=>{
  if(event.target!==track)return;
  if(event.key==='ArrowRight'||event.key==='ArrowLeft'){event.preventDefault();move(event.key==='ArrowRight'?1:-1);}
  else if(event.key==='Home'||event.key==='End'){event.preventDefault();track.scrollTo({left:event.key==='Home'?0:track.scrollWidth,behavior:reduced.matches?'instant':'smooth'});}
 });
 new ResizeObserver(sync).observe(track);
 sync();
})();

// Hero findings are now an always-visible icon grid.

// Align the visible tyre baseline (76% down the transparent artwork) to the plate.
(()=>{
 const banner=document.querySelector('#final .closing-figma');
 if(!banner)return;
 const art=banner.querySelector('.closing-art'),cars=art.querySelector('.closing-cars');
 const plate=banner.querySelector('.shared-number-plate');
 function alignCars(){
  if(innerWidth<=820){art.style.removeProperty('top');return;}
  const car=cars.getBoundingClientRect(),input=plate.getBoundingClientRect();
  const offset=input.bottom-(car.top+car.height*.76);
  if(Math.abs(offset)>.5)art.style.top=`${art.offsetTop+offset}px`;
 }
 const observer=new ResizeObserver(alignCars);
 observer.observe(banner.querySelector('.closing-copy'));observer.observe(art);
 cars.addEventListener('load',alignCars);
 document.fonts.ready.then(alignCars);
 addEventListener('resize',alignCars,{passive:true});alignCars();
})();
