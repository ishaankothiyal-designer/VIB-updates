// Continuous report reader with synchronized page thumbnails.
(()=>{
 const dialog=document.querySelector('#sample-modal');if(!dialog)return;
 const pages=[["assets/sample/full-report/page-01.webp","Cover","assets/sample/full-report/page-01-thumb.webp"],["assets/sample/full-report/page-02.webp","What is inside this report","assets/sample/full-report/page-02-thumb.webp"],["assets/sample/full-report/page-03.webp","Report summary","assets/sample/full-report/page-03-thumb.webp"],["assets/sample/full-report/page-04.webp","VIB Valuation Estimate","assets/sample/full-report/page-04-thumb.webp"],["assets/sample/full-report/page-05.webp","Ownership details","assets/sample/full-report/page-05-thumb.webp"],["assets/sample/full-report/page-06.webp","Legal history","assets/sample/full-report/page-06-thumb.webp"],["assets/sample/full-report/page-07.webp","Legal history","assets/sample/full-report/page-07-thumb.webp"],["assets/sample/full-report/page-08.webp","Pending Challans","assets/sample/full-report/page-08-thumb.webp"],["assets/sample/full-report/page-09.webp","Past service records","assets/sample/full-report/page-09-thumb.webp"],["assets/sample/full-report/page-10.webp","Odometer reading","assets/sample/full-report/page-10-thumb.webp"],["assets/sample/full-report/page-11.webp","Accident history","assets/sample/full-report/page-11-thumb.webp"],["assets/sample/full-report/page-12.webp","Service history","assets/sample/full-report/page-12-thumb.webp"],["assets/sample/full-report/page-13.webp","Safety ratings","assets/sample/full-report/page-13-thumb.webp"],["assets/sample/full-report/page-14.webp","Emissions","assets/sample/full-report/page-14-thumb.webp"],["assets/sample/full-report/page-15.webp","Vehicle specifications","assets/sample/full-report/page-15-thumb.webp"],["assets/sample/full-report/page-16.webp","Entertainment & communication","assets/sample/full-report/page-16-thumb.webp"],["assets/sample/full-report/page-17.webp","Interior & exterior","assets/sample/full-report/page-17-thumb.webp"],["assets/sample/full-report/page-18.webp","Dimensions & capacity","assets/sample/full-report/page-18-thumb.webp"],["assets/sample/full-report/page-19.webp","Comfort & convenience","assets/sample/full-report/page-19-thumb.webp"],["assets/sample/full-report/page-20.webp","Vehicle timeline","assets/sample/full-report/page-20-thumb.webp"],["assets/sample/full-report/page-21.webp","Vehicle timeline","assets/sample/full-report/page-21-thumb.webp"],["assets/sample/full-report/page-22.webp","Vehicle timeline","assets/sample/full-report/page-22-thumb.webp"],["assets/sample/full-report/page-23.webp","Thank you for choosing VIB.","assets/sample/full-report/page-23-thumb.webp"]];
 const list=dialog.querySelector('[data-report-thumbnails]'),documentPages=dialog.querySelector('[data-report-pages]'),scroller=dialog.querySelector('.report-document-scroll'),status=dialog.querySelector('[data-reader-status]'),close=dialog.querySelector('[data-close-sample]');
 const reduced=matchMedia('(prefers-reduced-motion: reduce)');
 let selected=0,trigger=null,oldOverflow='',frame=0;
 const thumbnails=[],sheets=[];
 pages.forEach(([src,label,thumbnail],i)=>{
  const item=document.createElement('li'),button=document.createElement('button');button.type='button';button.className='report-thumbnail';button.setAttribute('aria-label',`Page ${i+1}: ${label}`);
  const image=new Image();image.src=thumbnail;image.loading='lazy';image.decoding='async';image.alt='';image.width=595;image.height=842;image.draggable=false;
  const title=document.createElement('span');title.textContent=`${i+1} · ${label}`;
  button.append(image,title);button.addEventListener('click',()=>goTo(i));item.append(button);list.append(item);thumbnails.push(button);
  const sheet=document.createElement('figure');sheet.className='report-document-page';sheet.setAttribute('aria-label',`Page ${i+1}: ${label}`);
  const full=new Image();full.src=src;full.loading=i===0?'eager':'lazy';full.decoding='async';full.alt=`Sample report page ${i+1}: ${label}`;full.width=595;full.height=842;full.draggable=false;
  sheet.append(full);documentPages.append(sheet);sheets.push(sheet);
 });
 function select(i){
  if(selected===i&&thumbnails[i].hasAttribute('aria-current'))return;
  selected=i;status.textContent=`Page ${i+1} of ${pages.length}`;
  thumbnails.forEach((button,n)=>{if(n===i)button.setAttribute('aria-current','page');else button.removeAttribute('aria-current')});
  const item=thumbnails[i],nav=dialog.querySelector('.report-page-list'),r=item.getBoundingClientRect(),n=nav.getBoundingClientRect();
  if(r.top<n.top+48)nav.scrollTop-=n.top+48-r.top;else if(r.bottom>n.bottom-12)nav.scrollTop+=r.bottom-n.bottom+12;
 }
 function goTo(i){
  if(i<0||i>=pages.length)return;
  const top=sheets[i].getBoundingClientRect().top-scroller.getBoundingClientRect().top+scroller.scrollTop-24;
  scroller.scrollTo({top:Math.max(0,top),behavior:reduced.matches?'instant':'smooth'});select(i);
 }
 function sync(){
  frame=0;if(!dialog.open)return;
  const top=scroller.getBoundingClientRect().top+Math.min(160,scroller.clientHeight*.25);
  let current=0;sheets.forEach((sheet,i)=>{if(sheet.getBoundingClientRect().top<=top)current=i});
  if(scroller.scrollTop+scroller.clientHeight>=scroller.scrollHeight-2)current=pages.length-1;
  select(current);
 }
 scroller.addEventListener('scroll',()=>{if(!frame)frame=requestAnimationFrame(sync)},{passive:true});
 document.querySelectorAll('[data-sample],.hero-report-visual').forEach(opener=>opener.addEventListener('click',()=>{
  if(opener.matches('.hero-report-visual')&&!matchMedia('(max-width:820px)').matches)return;
  if(dialog.open)return;trigger=opener;oldOverflow=document.body.style.overflow;document.body.style.overflow='hidden';dialog.showModal();scroller.scrollTop=0;dialog.querySelector('.report-page-list').scrollTop=0;select(0);close.focus({preventScroll:true});
 }));
 close.addEventListener('click',()=>dialog.close());
 dialog.addEventListener('close',()=>{cancelAnimationFrame(frame);frame=0;document.body.style.overflow=oldOverflow;trigger?.focus({preventScroll:true})});
 dialog.addEventListener('keydown',e=>{
  if(e.key==='ArrowLeft'||e.key==='ArrowRight'||e.key==='Home'||e.key==='End'){
   e.preventDefault();goTo(e.key==='Home'?0:e.key==='End'?pages.length-1:selected+(e.key==='ArrowRight'?1:-1));
  }
 });
 select(0);
})();
