"use strict";
(() => {
  const byId=id=>document.getElementById(id);
  const base=(window.APP_CONFIG?.apiBaseUrl||'').replace(/\/$/,'');
  let registering=false;
  const fragment=new URLSearchParams(location.hash.slice(1));
  if(fragment.has('token')) {
    sessionStorage.setItem('dietSession',fragment.get('token'));
    history.replaceState(null,'',location.pathname);
  }
  if(fragment.has('login_error')) {
    byId('authStatus').textContent='GitHub sign-in was not completed. Please try again.';
    history.replaceState(null,'',location.pathname);
  }
  window.signOutLocal=()=>{
    sessionStorage.removeItem('dietSession');
    byId('dashboard').hidden=true;byId('loginPanel').hidden=false;
    byId('logout').hidden=true;byId('userName').textContent='';
  };
  async function showUser(user) {
    byId('userName').textContent=user.name;
    byId('dashboard').hidden=false;byId('loginPanel').hidden=true;
    byId('logout').hidden=false;
    if(window.loadDashboard) await window.loadDashboard();
  }
  window.checkSession=async()=>{
    const token=sessionStorage.getItem('dietSession');
    if(!token)return window.signOutLocal();
    try{
      const res=await fetch(base+'/api/auth/me',{headers:{Authorization:'Bearer '+token},cache:'no-store'});
      if(!res.ok)return window.signOutLocal();
      await showUser(await res.json());
    }catch{window.signOutLocal();byId('authStatus').textContent='Cannot reach sign-in service. Please try again.';}
  };
  byId('toggleRegister').onclick=()=>{
    registering=!registering;
    byId('nameLabel').hidden=!registering;byId('authName').required=registering;
    byId('authSubmit').textContent=registering?'Create account':'Sign in';
    byId('toggleRegister').textContent=registering?'Already have an account?':'Create an account';
    byId('authPassword').autocomplete=registering?'new-password':'current-password';
    byId('authStatus').textContent='';
  };
  byId('authForm').onsubmit=async event=>{
    event.preventDefault();byId('authSubmit').disabled=true;byId('authStatus').textContent='Please wait…';
    try{
      const res=await fetch(base+'/api/auth/'+(registering?'register':'login'),{method:'POST',
        headers:{'Content-Type':'application/json'},body:JSON.stringify({name:byId('authName').value,
          email:byId('authEmail').value,password:byId('authPassword').value})});
      const data=await res.json();if(!res.ok)throw new Error(data.error||'Unable to sign in');
      sessionStorage.setItem('dietSession',data.token);byId('authPassword').value='';
      byId('authStatus').textContent='';await showUser(data.user);
    }catch(error){byId('authStatus').textContent=error.message;}
    finally{byId('authSubmit').disabled=false;}
  };
  byId('githubLogin').href=base+'/api/oauth/github/start';
  byId('logout').onclick=async()=>{
    const token=sessionStorage.getItem('dietSession');
    try{await fetch(base+'/api/auth/logout',{method:'POST',headers:{Authorization:'Bearer '+token,'Content-Type':'application/json'},body:'{}'});}
    finally{window.signOutLocal();}
  };
})();
