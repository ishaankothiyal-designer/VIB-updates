// UI preview only: no SMS is sent and this flow does not create an authenticated session.
(()=>{
 const modal=document.querySelector('#login-modal');if(!modal)return;
 const phoneForm=modal.querySelector('#login-phone-form'),otpForm=modal.querySelector('#login-otp-form');
 const phone=modal.querySelector('#login-phone'),otp=modal.querySelector('#login-otp');
 const phoneError=modal.querySelector('#login-phone-error'),otpError=modal.querySelector('#login-otp-error');
 let registration='',returnFocus=null,priorOverflow='';
 function resetErrors(){phoneError.textContent='';otpError.textContent='';phone.removeAttribute('aria-invalid');otp.removeAttribute('aria-invalid')}
 function open(reg='',trigger=document.activeElement){
  registration=reg.replace(/\s/g,'').toUpperCase();returnFocus=trigger;resetErrors();phoneForm.hidden=false;otpForm.hidden=true;otp.value='';
  modal.querySelector('#login-title').textContent='Login or sign up';
  otpForm.querySelector('.login-submit').textContent=registration?'Continue to cart':'Continue';
  if(!modal.open){priorOverflow=document.documentElement.style.overflow;document.documentElement.style.overflow='hidden';document.documentElement.classList.add('vib-login-open');modal.showModal()}
  phone.focus();
 }
 window.vibOpenLogin=open;
 document.querySelector('[data-login]')?.addEventListener('click',()=>open());
 modal.querySelector('.login-close').addEventListener('click',()=>modal.close());
 modal.addEventListener('click',event=>{if(event.target===modal){const r=modal.getBoundingClientRect();if(event.clientX<r.left||event.clientX>r.right||event.clientY<r.top||event.clientY>r.bottom)modal.close()}});
 modal.addEventListener('close',()=>{document.documentElement.style.overflow=priorOverflow;document.documentElement.classList.remove('vib-login-open');returnFocus?.focus({preventScroll:true})});
 phone.addEventListener('input',()=>{phone.value=phone.value.replace(/[^\d\s]/g,'');phoneError.textContent='';phone.removeAttribute('aria-invalid')});
 otp.addEventListener('input',()=>{otp.value=otp.value.replace(/\D/g,'').slice(0,6);otpError.textContent='';otp.removeAttribute('aria-invalid')});
 phoneForm.addEventListener('submit',event=>{
  event.preventDefault();const number=phone.value.replace(/\s/g,'');
  if(!/^[6-9]\d{9}$/.test(number)){phoneError.textContent='Enter a valid 10-digit mobile number.';phone.setAttribute('aria-invalid','true');phone.focus();return}
  resetErrors();phoneForm.hidden=true;otpForm.hidden=false;modal.querySelector('#login-title').textContent='Enter OTP';
  modal.querySelector('.login-otp-destination').textContent='For +91 '+number.slice(0,5)+' '+number.slice(5);otp.focus();
 });
 modal.querySelector('.login-change').addEventListener('click',()=>{otpForm.hidden=true;phoneForm.hidden=false;modal.querySelector('#login-title').textContent='Login or sign up';resetErrors();otp.value='';phone.focus()});
 otpForm.addEventListener('submit',event=>{event.preventDefault();if(otp.value!=='123456'){otpError.textContent='Use the preview code 123456 to continue.';otp.setAttribute('aria-invalid','true');otp.focus();return}if(registration){sessionStorage.setItem('vib-cart-registration',registration);location.assign('cart.html?reg='+encodeURIComponent(registration))}else{modal.close();document.querySelector('[data-plate-form] input')?.focus()}});
})();
