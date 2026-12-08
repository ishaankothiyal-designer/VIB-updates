// Imported source-site scroll-driven paper and stamp scene.
(() => {
const motionReduced=matchMedia('(prefers-reduced-motion: reduce)').matches;
// A single scroll frame coordinates the background, stamp contact and annotation.
// The scene is measured only on resize; scrolling reads one section rectangle.
const recordSection=document.querySelector('#common-record');
// Keep the mobile title at the normal section-heading size, independently of
// the paper artwork. Measure its wrapped height to keep equal outer spacing.
// Opaque lower outline of the supplied hand PNG; transparent corners do not count as padding.
const handContour=[[0.2169,0.4147],[0.2201,0.437],[0.2281,0.4625],[0.2408,0.4864],[0.2616,0.5112],[0.2895,0.5327],[0.323,0.547],[0.4083,0.6252],[0.4593,0.681],[0.4904,0.7026],[0.5598,0.7679],[0.5885,0.7863],[0.6467,0.8118],[0.673,0.8301],[0.6738,0.9067],[0.6922,0.9338],[0.693,0.9697],[0.7113,0.9992],[0.9992,0.9992]];
function layoutMobileRecord(){
  if(!recordSection)return;
  const mobile=innerWidth<=820;
  const title=recordSection.querySelector('.record-scene>h2');
  const paperScale=Math.min(.66,(innerWidth-64)/604);
  if(mobile){
    recordSection.style.setProperty('--record-paper-scale',paperScale);
    const paperTop=title.offsetHeight+32;
    recordSection.style.setProperty('--record-paper-top',paperTop+'px');
    // Include the rotated back sheet and the hand at its final resting pose.
    // The hand extends below the front sheet; sizing from the sheet alone clips
    // the wrist and removes the intended bottom padding after the stamp lands.
    const backBottom=paperTop+(391+20+302*Math.sin(Math.PI/60)+391*Math.cos(Math.PI/60))*paperScale;
    let contentBottom=backBottom;
    if(!motionReduced){
      const hand=recordSection.querySelector('.stamp-hand'),w=hand.offsetWidth,h=hand.offsetHeight;
      const originX=(innerWidth-604*paperScale)/2+472*paperScale+w*.23;
      const originY=paperTop+597*paperScale+50;
      const angle=Math.PI/30,cos=Math.cos(angle)*1.025,sin=Math.sin(angle)*1.025;
      const polygon=handContour.map(([u,v])=>({x:originX+(u*w-w*.36)*cos-(v*h-h*.42)*sin,y:originY+(u*w-w*.36)*sin+(v*h-h*.42)*cos}));
      const visible=polygon.filter(p=>p.x>=0&&p.x<=innerWidth);
      for(let i=0;i<polygon.length-1;i++){
        const a=polygon[i],b=polygon[i+1];
        for(const x of [0,innerWidth])if((a.x<x&&b.x>x)||(b.x<x&&a.x>x))visible.push({x,y:a.y+(b.y-a.y)*(x-a.x)/(b.x-a.x)});
      }
      contentBottom=Math.max(backBottom,...visible.map(p=>p.y));
    }
    recordSection.style.setProperty('--record-mobile-height',(contentBottom+48)+'px');
  }
}
if(recordSection){
  layoutMobileRecord();
  new ResizeObserver(layoutMobileRecord).observe(recordSection.querySelector('.record-scene>h2'));
  window.addEventListener('resize',layoutMobileRecord,{passive:true});
}
if(recordSection&&!motionReduced){
  const recordScene=recordSection.querySelector('.record-scene');
  const stampHand=recordSection.querySelector('.stamp-hand');
  const reportSeal=recordSection.querySelector('.report-seal');
  const recordNote=recordSection.querySelector('.hand-note');
  const recordArrow=recordSection.querySelector('.hand-arrow');
  const clampRecord=value=>Math.min(1,Math.max(0,value));
  const easeRecord=value=>{const t=clampRecord(value);return t*t*(3-2*t)};
  let recordScale=1,contactX=0,contactY=0,handSize=558,recordFrame=0,stampProgress=0;
  let previousRecordScroll=window.scrollY;
  function measureRecord(){
    recordSection.style.setProperty('--header-height',document.querySelector('#nav').offsetHeight+'px');
    layoutMobileRecord();
    recordScale=innerWidth<=820?1:Math.min(1,(recordSection.querySelector('.record-stage').clientHeight-24)/recordScene.offsetHeight);
    recordScene.style.setProperty('--record-scale',recordScale);
    handSize=stampHand.offsetWidth;
    // The handle's contact point is 36% across / 42% down the original asset.
    // offsetLeft/Top keep this measurement independent of animated transforms.
    const paper=reportSeal.closest('.paper-stack');
    const sealCenterX=paper.offsetLeft+paper.offsetWidth/2-40-184/2;
    const sealCenterY=paper.offsetTop+paper.offsetHeight-93-184/2;
    const paperScale=window.innerWidth<=820?.66:1;
    const sealX=window.innerWidth<=820?paper.offsetLeft+(paper.offsetWidth-40-92)*paperScale:sealCenterX;
    const sealY=paper.offsetTop+(sealCenterY-paper.offsetTop)*paperScale;
    contactX=sealX-(stampHand.offsetLeft+handSize*.36);
    contactY=sealY-(stampHand.offsetTop+stampHand.offsetHeight*.42);
    if(window.innerWidth<=820){
      // The compact mobile paper uses its own scale; use its rendered seal centre.
      const sealRect=reportSeal.getBoundingClientRect();
      const sceneRect=recordScene.getBoundingClientRect();
      contactX=(sealRect.left+sealRect.width/2-sceneRect.left)/recordScale-
        (stampHand.offsetLeft+handSize*.36);
      contactY=(sealRect.top+sealRect.height/2-sceneRect.top)/recordScale-
        (stampHand.offsetTop+stampHand.offsetHeight*.42);
    }
    requestRecordFrame();
  }
  function updateRecord(){
    recordFrame=0;
    const rect=recordSection.getBoundingClientRect();
    const scrollingUp=window.scrollY<previousRecordScroll-1;
    previousRecordScroll=window.scrollY;
    const headerHeight=document.querySelector('#nav').offsetHeight;
    const stage=recordSection.querySelector('.record-stage');
    // Once the story is complete, remove its scroll runway on return (or after
    // it has left view). Keep the stage in the exact same screen position.
    if(!recordSection.classList.contains('record-complete')&&stampProgress>=.83&&
       (scrollingUp||rect.bottom<=headerHeight)){
      const sceneTop=stage.getBoundingClientRect().top;
      const sectionTop=window.scrollY+rect.top;
      recordSection.classList.add('record-complete');
      stampProgress=1;
      window.scrollTo({top:Math.max(0,sectionTop-sceneTop),behavior:'instant'});
      previousRecordScroll=window.scrollY;
      requestRecordFrame();
      return;
    }
    if(rect.top>window.innerHeight||rect.bottom<0)return;
    if(rect.top<window.innerHeight*.8)recordSection.classList.add('record-entered');
    const stageRect=stage.getBoundingClientRect();
    const visibleStageHeight=Math.max(0,Math.min(stageRect.bottom,innerHeight)-Math.max(stageRect.top,headerHeight));
    // Use the visible stage, since the full sticky section exceeds one viewport.
    if(visibleStageHeight>=stageRect.height*.5)recordSection.classList.add('record-background-entered');
    const stageHeight=stage.offsetHeight;
    const progress=recordSection.classList.contains('record-complete')?1:
      clampRecord((headerHeight-rect.top)/Math.max(1,recordSection.offsetHeight-stageHeight));
    // Preserve the ink and resting hand when the visitor scrolls back up.
    stampProgress=Math.max(stampProgress,progress);
    const p=stampProgress;
    const arrival=easeRecord((p-.12)/.25);
    const press=easeRecord((p-.37)/.07);
    const release=easeRecord((p-.46)/.18);
    const x=contactX+(handSize*1.6-contactX)*(1-arrival)+handSize*(window.innerWidth<=820?.23:.42)*release;
    const y=contactY-60*(1-arrival)+12*press-12*release+(window.innerWidth<=820?50:30)*release;
    const scale=1.06-.06*press+.025*release;
    const rotation=-14*(1-arrival)+6*release;
    stampHand.style.opacity=String(clampRecord((p-.12)/.05));
    stampHand.style.transform=`translate3d(${x}px,${y}px,0) rotate(${rotation}deg) scale(${scale})`;
    // Ink lands only after the handle has reached the paper.
    const ink=easeRecord((p-.435)/.045);
    reportSeal.style.opacity=String(ink);
    reportSeal.style.transform=`rotate(-25deg) scale(${1.07-.07*ink})`;
    const annotation=easeRecord((p-.66)/.12);
    recordArrow.style.opacity=String(annotation);
    recordArrow.style.clipPath=`inset(0 ${(1-annotation)*100}% 0 0)`;
    const note=easeRecord((p-.71)/.12);
    recordNote.style.opacity=String(note);
    recordNote.style.transform=`translateY(${(1-note)*10}px)`;
  }
  function requestRecordFrame(){if(!recordFrame)recordFrame=requestAnimationFrame(updateRecord)}
  window.addEventListener('scroll',requestRecordFrame,{passive:true});
  window.addEventListener('resize',measureRecord,{passive:true});
  window.addEventListener('pageshow',measureRecord);
  measureRecord();
}


})();
