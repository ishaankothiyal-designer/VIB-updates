// One three-flip introduction per page load, while site assets load behind it.
(async()=>{
 const root=document.documentElement,loader=document.getElementById('vib-page-loader');
 if(!loader)return;
 const reduced=matchMedia('(prefers-reduced-motion: reduce)').matches;
 const surfaces=[...document.querySelectorAll('body > header,body > main,body > footer')];
 surfaces.forEach(el=>el.inert=true);
 let finished=false;
 const release=async()=>{
  if(finished)return;finished=true;
  window.scrollTo({top:0,left:0,behavior:'instant'});
  surfaces.forEach(el=>el.inert=false);
  root.classList.remove('vib-loading');
  // Keep the white layer during the brief handoff; then remove it entirely.
  loader.style.display='flex';
  if(!reduced){
   const inView=el=>{const r=el.getBoundingClientRect();return r.bottom>0&&r.top<innerHeight&&getComputedStyle(el).display!=='none'};
   const entrances=[
    ['#nav',0,750,-8],
    ['.hero-copy h1',60,1000,16],
    ['.hero-copy .shared-registration',160,950,12],
    ['.hero-report-checks',240,900,8],
    ['.hero .source-logos',310,900,8],
    ['.hero-report-visual',120,1000,12],
    ['#cue',420,900,6],
    ['.wf-section',100,950,12]
   ];
   entrances.forEach(([selector,delay,duration,y])=>{
    document.querySelectorAll(selector).forEach(el=>{
     if(!inView(el))return;
     const vehicle=el.id==='car3d'||el.classList.contains('fallback-car');
     // Individual translate/scale preserve the scroll animation's transform.
     el.animate([
      {opacity:0,translate:`0 ${y}px`,...(vehicle?{scale:'.985'}:{})},
      {opacity:1,translate:'0 0',...(vehicle?{scale:'1'}:{})}
     ],{duration,delay,easing:'cubic-bezier(.22,1,.36,1)',fill:'backwards'});
    });
   });
   await loader.animate([{opacity:1},{opacity:0}],{duration:650,easing:'cubic-bezier(.25,.1,.25,1)',fill:'forwards'}).finished;
  }
  loader.remove();
  document.querySelector('.hero-report-fan')?.classList.add('has-entered');
 };
 // A failed asset must never leave the site covered indefinitely.
 const fallback=setTimeout(release,9000);
 try{
  await Promise.race([loader.querySelector('img').decode().catch(()=>{}),new Promise(r=>setTimeout(r,600))]);
  if(reduced){await new Promise(r=>setTimeout(r,200));}
  else{
   const coin=loader.querySelector('.vib-loader-coin');
   const shadow=loader.querySelector('.vib-coin-shadow');
   // Each cycle finishes its flip before the slower, face-on shine begins.
   for(let cycle=0;cycle<3&&!finished;cycle++){
    shadow.animate([{transform:'scaleX(1)',opacity:.12},{transform:'scaleX(.55)',opacity:.07,offset:.5},{transform:'scaleX(1)',opacity:.12}],{duration:1000,easing:'ease-in-out'});
    const fromAngle=cycle*180,toAngle=(cycle+1)*180;
    await coin.animate([
     {transform:`rotateY(${fromAngle}deg)`},
     {transform:`rotateY(${toAngle}deg)`}
    ],{duration:1000,easing:'cubic-bezier(.45,0,.2,1)',fill:'forwards'}).finished;
    coin.style.transform=`rotateY(${toAngle}deg)`;
    coin.getAnimations().forEach(animation=>animation.cancel());
    if(finished)break;
    const shine=loader.querySelector(cycle%2===0?'.vib-coin-back .vib-coin-shine':'.vib-coin-front .vib-coin-shine');
    await shine.animate([
     {opacity:0,transform:'translateX(-65%)',offset:0},
     {opacity:1,transform:'translateX(-40%)',offset:.18},
     {opacity:1,transform:'translateX(40%)',offset:.82},
     {opacity:0,transform:'translateX(65%)',offset:1}
    ],{duration:850,easing:'ease-in-out'}).finished;
   }
  }
  // Let the first vehicle frame and typography settle before the reveal.
  if(!reduced&&!finished){
   await Promise.all([
    Promise.race([document.fonts.ready,new Promise(resolve=>setTimeout(resolve,600))]),
    new Promise(resolve=>{
     const deadline=performance.now()+1600;
     const ready=()=>{if(window.CAR||document.body.classList.contains('no3d')||performance.now()>deadline)requestAnimationFrame(()=>requestAnimationFrame(resolve));else requestAnimationFrame(ready)};
     ready();
    })
   ]);
  }
  clearTimeout(fallback);await release();
 }catch(error){clearTimeout(fallback);await release();}
})();
