// Search the available answers locally; no question is sent to a server.
(()=>{
 const input=document.querySelector('#faq-question');
 if(!input)return;
 const section=input.closest('#faq'),answers=[...section.querySelectorAll('.faq-list details')];
 const nav=document.querySelector('#nav');
 if(nav){
  const measureNav=()=>section.style.setProperty('--faq-nav-height',`${nav.getBoundingClientRect().height}px`);
  new ResizeObserver(measureNav).observe(nav);measureNav();
 }
 const empty=section.querySelector('.faq-no-results'),status=section.querySelector('#faq-search-status');
 const normalize=text=>text.toLowerCase().replace(/[^a-z0-9\s]/g,' ').replace(/\s+/g,' ').trim();
 const stop=new Set(['a','an','the','is','are','do','does','can','i','my','what','how','will','to','in','of']);
 function search(){
  const words=normalize(input.value).split(' ').filter(word=>word&&!stop.has(word));
  let count=0;
  answers.forEach(answer=>{
   const text=normalize(answer.textContent),match=words.every(word=>text.includes(word));
   answer.hidden=!match;if(match)count++;
  });
  empty.hidden=count>0;
  status.textContent=input.value.trim()?`${count} matching ${count===1?'answer':'answers'}`:'';
 }
 input.addEventListener('input',search);
 input.addEventListener('keydown',event=>{if(event.key==='Escape'){input.value='';search();}});
})();
