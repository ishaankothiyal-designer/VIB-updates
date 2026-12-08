(()=>{
 const clean=value=>String(value||'').toUpperCase().replace(/[^A-Z0-9]/g,'');
 const registration=clean(new URLSearchParams(location.search).get('reg')||sessionStorage.getItem('vib-cart-registration'));
 document.querySelector('#cart-registration').textContent=registration||'DL03AB1234';
 // Illustrative vehicle details match the landing page's Creta and RTO card.
 const money=value=>'₹'+value.toLocaleString('en-IN');
 function update(){
  const express=document.querySelector('[name="report-option"]:checked').value==='express';
  const price=express?350:250,tax=Math.round(price*.18),discount=100;
  document.querySelector('#bill-plan-label').textContent=(express?'Express':'Standard')+' VIB report';
  document.querySelector('#bill-price').textContent=money(price);document.querySelector('#bill-tax').textContent=money(tax);document.querySelector('#bill-total').textContent=money(price+tax-discount);
  sessionStorage.setItem('vib-cart-plan',express?'express':'standard');
 }
 document.querySelectorAll('[name="report-option"]').forEach(input=>input.addEventListener('change',update));
 const payment=document.querySelector('#cart-payment');document.querySelector('.cart-action-bar .cart-buy').addEventListener('click',()=>payment.showModal());
 payment.querySelectorAll('button').forEach(button=>button.addEventListener('click',()=>payment.close()));
 update();
})();
