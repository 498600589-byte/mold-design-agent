// 仅展示无侧倒扣的教学动作。顺序与产品逐帧记录分开。
(() => {
  const menu=document.querySelector('.mMenu'), nav=document.getElementById('siteMenu');
  const setMenu=on=>{
    menu.setAttribute('aria-expanded',String(on));
    nav.classList.toggle('mShown',on);
  };
  menu.hidden=false;
  nav.classList.add('mManaged');
  menu.addEventListener('click',()=>setMenu(!nav.classList.contains('mShown')));
  nav.addEventListener('click',e=>{if(e.target.closest('a'))setMenu(false);});
  menu.addEventListener('keydown',e=>{if(e.key==='Escape')setMenu(false);});
  nav.addEventListener('keydown',e=>{if(e.key==='Escape'){setMenu(false);menu.focus();}});
  const demo=window.moldDemo;
  if (!demo || typeof demo.render!=='function') return;
  const id=s=>document.getElementById(s);
  const view=id('rigView'), btn=id('openMold'), art=view.parentElement;
  const seek=id('rigSeek'), play=id('rigPlay'), tip=id('rigStatus');
  const stops=Array.from(view.querySelectorAll('[data-phase]'));
  const reduced=window.matchMedia('(prefers-reduced-motion: reduce)');
  const messages=['前后模合拢，准备成型。','前模离开，塑件留在后模。','顶针上行，把塑件托离模仁。','取走塑件，下一步先让顶针退回。'];
  const label=['合模','开模','顶出','取件'];
  const sub=document.querySelector('#welcome .mLead'), p=id('mPortrait');
  const welcome=sub.innerHTML, glyph=btn.innerHTML;
  let current=0, handle=0, timer=0, active=false;
  function display(value){
    current=Math.min(3,Math.max(0,value));
    demo.render(current);
    const n=Math.floor(current+1e-6);
    seek.value=current;
    seek.setAttribute('aria-valuetext',label[n]);
    if(tip.dataset.phase!==String(n)){
      tip.dataset.phase=n;
      tip.textContent=messages[n];
      stops.forEach((el,i)=>el.setAttribute('aria-current',String(i===n)));
    }
  }
  function stop(){
    cancelAnimationFrame(handle);
    clearTimeout(timer);
    active=false;
    play.textContent=current>=3?'重播':'播放';
  }
  function next(){
    if(current>=3){stop();return;}
    const start=current, end=Math.floor(start)+1;
    const t0=performance.now();
    function tick(t){
      if(!active)return;
      const f=Math.min(1,Math.max(0,(t-t0)/1100));
      display(start+(end-start)*(f*f*(3-2*f)));
      if(f<1){handle=requestAnimationFrame(tick);return;}
      display(end);
      if(end===3)stop();
      else timer=setTimeout(next,930);
    }
    if(reduced.matches){
      display(end);
      if(end===3)stop();
      else timer=setTimeout(next,2000);
    }else handle=requestAnimationFrame(tick);
  }
  function start(){
    if(current>=3)display(0);
    active=true;play.textContent='暂停';
    timer=setTimeout(next,current===0?720:0);
  }
  function jump(i){
    display(i);stop();
  }
  btn.hidden=false;
  btn.addEventListener('click',()=>{
    stop();
    const open=view.hidden;
    view.hidden=!open;p.hidden=open;
    art.classList.toggle('isOpen',open);
    btn.setAttribute('aria-expanded',String(open));
    btn.innerHTML=open?'返回欢迎图':glyph;
    sub.innerHTML=open?'教学示意 · 单穴模，无侧倒扣。<br>点步骤或拖动滑块，看塑件如何离开后模。':welcome;
    if(open){
      display(0);
      if(!reduced.matches)start();
      else stop();
      if(innerWidth<=800)view.scrollIntoView({block:'nearest',behavior:'instant'});
    }
  });
  play.addEventListener('click',()=>active?stop():start());
  seek.addEventListener('input',()=>jump(Number(seek.value)));
  id('rigHome').addEventListener('click',()=>jump(0));
  stops.forEach((el,i)=>el.addEventListener('click',()=>jump(i)));
  document.addEventListener('visibilitychange',()=>{if(document.hidden)stop();});
  document.addEventListener('keydown',e=>{if(e.key==='Escape'&&!view.hidden){btn.click();btn.focus();}});
})();