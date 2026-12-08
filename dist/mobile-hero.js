// Mobile-only reordering and a compact report-finding sequence.
(()=>{
 const hero=document.getElementById('hero');if(!hero)return;
 const media=matchMedia('(max-width:820px)'),reduced=matchMedia('(prefers-reduced-motion:reduce)');
 const visual=hero.querySelector('.hero-report-visual'),wrap=hero.querySelector(':scope>.wrap'),checks=hero.querySelector('.upfront-report-checks'),list=checks?.querySelector('ul'),items=[...list?.children||[]];
 if(!visual||!wrap||!items.length)return;
 const headingText=[],walker=document.createTreeWalker(hero.querySelector('h1'),NodeFilter.SHOW_TEXT);let textNode;while(textNode=walker.nextNode())headingText.push([textNode,textNode.textContent]);
 let timer=null,index=0,menuButton=null,observer=null,enabled=false;
 const stop=()=>{clearInterval(timer);timer=null};
 function show(next,animate=true){
  const previous=items[index];index=(next+items.length)%items.length;
  items.forEach((item,i)=>item.classList.toggle('mobile-finding-active',i===index));
  if(animate&&!reduced.matches&&previous!==items[index])items[index].animate([{opacity:0,transform:'translateY(4px)'},{opacity:1,transform:'translateY(0)'}],{duration:180,easing:'ease-out'});
 }

 function start(){stop();if(!enabled||document.hidden||document.getElementById('vib-page-loader'))return;timer=setInterval(()=>show(index+1),1400)}
 function apply(){
  if(media.matches&&!enabled){
   enabled=true;headingText.forEach(([node,text])=>node.textContent=text.replace(/\./g,''));hero.insertBefore(visual,wrap);show(0,false);
   visual.setAttribute('role','button');visual.tabIndex=0;visual.setAttribute('aria-label','View sample report');
   const nav=document.querySelector('.nav-links'),login=document.querySelector('.nav-login');
   if(nav&&login){
    nav.id=nav.id||'mobile-sections';menuButton=document.createElement('button');menuButton.type='button';menuButton.className='mobile-nav-toggle';menuButton.setAttribute('aria-label','Open navigation');menuButton.setAttribute('aria-controls',nav.id);menuButton.setAttribute('aria-expanded','false');menuButton.innerHTML='<span></span><span></span><span></span>';
    menuButton.addEventListener('click',()=>setMenu(!nav.classList.contains('mobile-nav-open')));login.after(menuButton);
   }
   observer=new MutationObserver(()=>{if(!document.getElementById('vib-page-loader')){observer.disconnect();start()}});observer.observe(document.body,{childList:true});start();
  }else if(!media.matches&&enabled){
   enabled=false;headingText.forEach(([node,text])=>node.textContent=text);visual.removeAttribute('role');visual.removeAttribute('tabindex');visual.setAttribute('aria-label','Illustrative VIB report pages');stop();observer?.disconnect();setMenu(false);menuButton?.remove();menuButton=null;hero.append(visual);items.forEach(item=>{item.classList.remove('mobile-finding-active');item.getAnimations().forEach(a=>a.cancel())});
  }
 }
 media.addEventListener('change',apply);document.addEventListener('visibilitychange',start);
 checks.addEventListener('mouseenter',stop);checks.addEventListener('mouseleave',start);checks.addEventListener('focusin',stop);checks.addEventListener('focusout',start);
 function setMenu(open){const nav=document.querySelector('.nav-links');nav?.classList.toggle('mobile-nav-open',open);menuButton?.setAttribute('aria-expanded',String(open));menuButton?.setAttribute('aria-label',open?'Close navigation':'Open navigation')}
 document.addEventListener('click',event=>{if(!event.target.closest('.nav'))setMenu(false);else if(event.target.closest('.nav-links a'))setMenu(false)});
 document.addEventListener('keydown',event=>{if(event.key==='Escape'&&menuButton?.getAttribute('aria-expanded')==='true'){setMenu(false);menuButton.focus()}});
 visual.addEventListener('keydown',event=>{if(enabled&&event.target===visual&&(event.key==='Enter'||event.key===' ')){event.preventDefault();visual.click()}});
 apply();
})();
