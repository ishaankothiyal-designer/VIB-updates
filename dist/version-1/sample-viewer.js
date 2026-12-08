// Image-backed report reader with soft-paper folding and moving page shadows.
(() => {
  const dialog=document.querySelector('#sample-modal');
  const pages=[['assets/sample/report-front.png','Cover'],['assets/sample/report-page-2.png','Odometer reading'],['assets/sample/report-page-3.png','Pending challans'],['assets/sample/report-page-4.png','Ownership details']];
  const current=dialog.querySelector('[data-book-current]');
  const pageButton=dialog.querySelector('[data-turn-page]');
  const prev=dialog.querySelector('[data-book-prev]'),next=dialog.querySelector('[data-book-next]');
  const status=dialog.querySelector('[data-book-status]');
  const reduced=matchMedia('(prefers-reduced-motion: reduce)');
  const book=dialog.querySelector('.report-book');
  const engine=document.createElement('div');
  engine.className='report-flip-engine';engine.hidden=true;
  engine.tabIndex=0;engine.setAttribute('role','button');
  book.append(engine);
  let index=0,busy=false,flipbook=null,initialized=false,trigger=null;
  const update=()=>{
    current.src=pages[index][0];current.alt=`Sample report page ${index+1}: ${pages[index][1]}`;
    status.textContent=`${index+1} / ${pages.length}`;
    prev.disabled=busy||index===0;next.disabled=busy||index===pages.length-1;
    const label=`Report page ${index+1} of ${pages.length}: ${pages[index][1]}. Click the right side for next, left side for previous, or use the arrow keys.`;
    engine.setAttribute('aria-label',label);engine.setAttribute('aria-busy',String(busy));
    pageButton.setAttribute('aria-label',label);
    book.classList.toggle('is-turning',busy);
  };
  const setup=()=>{
    if(flipbook||reduced.matches||!window.St?.PageFlip)return;
    engine.hidden=false;
    flipbook=new St.PageFlip(engine,{
      width:595,height:842,size:'stretch',minWidth:595,maxWidth:595,minHeight:1,maxHeight:842,
      autoSize:false,usePortrait:true,showCover:false,drawShadow:true,maxShadowOpacity:.28,
      flippingTime:1050,useMouseEvents:true,showPageCorners:true,mobileScrollSupport:false,
      swipeDistance:35,disableFlipByClick:false
    });
    flipbook.on('init',()=>{initialized=true;pageButton.hidden=true;update();});
    flipbook.on('flip',event=>{index=event.data;update();});
    flipbook.on('changeState',event=>{busy=event.data==='flipping'||event.data==='user_fold';update();});
    flipbook.loadFromImages(pages.map(page=>page[0]));
  };
  const turn=target=>{
    if(busy||!dialog.open||target<0||target>=pages.length||target===index)return;
    if(initialized){
      if(reduced.matches||Math.abs(target-index)>1)flipbook.turnToPage(target);
      else{busy=true;update();target>index?flipbook.flipNext('bottom'):flipbook.flipPrev('bottom');}
    }else{index=target;update();}
  };
  document.querySelectorAll('[data-sample]').forEach(button=>button.addEventListener('click',()=>{
    trigger=button;index=0;busy=false;dialog.showModal();dialog.scrollTop=0;
    setup();
    if(initialized){flipbook.getRender().finishAnimation();flipbook.update();flipbook.turnToPage(0);}
    update();dialog.querySelector('[data-close-sample]').focus({preventScroll:true});
  }));
  pageButton.addEventListener('click',()=>turn(index===pages.length-1?0:index+1));
  prev.addEventListener('click',()=>turn(index-1));next.addEventListener('click',()=>turn(index+1));
  document.addEventListener('keydown',event=>{
    if(!dialog.open)return;
    if(['ArrowLeft','ArrowRight','Home','End'].includes(event.key)){
      event.preventDefault();turn(event.key==='Home'?0:event.key==='End'?pages.length-1:index+(event.key==='ArrowRight'?1:-1));
    }
    if(event.target===engine&&['Enter',' '].includes(event.key)){event.preventDefault();turn(index<pages.length-1?index+1:0);}
  });
  dialog.querySelector('[data-close-sample]').addEventListener('click',()=>dialog.close());
  dialog.addEventListener('close',()=>{flipbook?.getRender().finishAnimation();busy=false;update();trigger?.focus({preventScroll:true});});
  dialog.addEventListener('click',event=>{if(event.target===dialog||event.target.classList.contains('report-book-viewport'))dialog.close();});
  new ResizeObserver(()=>{if(dialog.open&&initialized){flipbook.getRender().finishAnimation();flipbook.update();}}).observe(book);
  update();
})();
