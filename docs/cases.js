'use strict';
const cases = {
  cover:{
    name:'通风上盖', index:5, csv:'顶出对照.csv', label:'顶出位移', type:'01　／　顶出与行位',
    title:'顶到 2 mm 没碰，能放行吗？',
    detail:'只看 2 mm 会漏掉前段干涉。回到 0.5 mm，原上盖和首版后模仁有 72 个交叠实体。两侧卡钩做了行位，通风槽边仍会挂住。',
    change:'保留原上盖，重分槽边的成型面。17 个顶出取样点重新求交，再检查整模 80 个动作位置，均未检出体积穿透。',
    limit:'0.001 mm 的首版读数异常，需复核几何容差。22 mm 是设计顶出行程，60 mm 只作额外移开检查。顶针热态配合仍待验证。'
  },
  ring:{
    name:'导光环', index:3, csv:'退模对照.csv', label:'单侧退出量', type:'02　／　缺口与分型',
    title:'为什么刚退就会卡？',
    detail:'合模和全开都没碰。把塑件固定，两半模反向退出。初版退 0.03 mm 就碰到缺口两角。13 个非零位置里，有 9 个位置检出交叠。单侧退 36 mm 时已看不出来。',
    change:'把局部封胶边界顺着 1° 内壁延长，保留产品外形。重查同样的 13 个位置，型芯与塑件未检出体积交叠。',
    limit:'只检查这些位置。若实际产品抱紧型芯，发生相对移动的时机就会变化。仍要复核留模侧和出光区。'
  },
  wedge:{
    name:'楔形锁板', index:100, csv:'动作抽查.csv', label:'假设料柄体积为原方案的',type:'03　／　顶出与用料',
    title:'一模打出来，料柄竟比锁板大',
    detail:'上图固定显示原方案。锁板体积 1,273.355 mm³，冷料柄与流道共 1,389.443 mm³。调节下方比例，试算料柄缩小后占比会怎样变化。',
    change:'复查顶出时，还发现针杆相距 2.5 mm，两个圆头却相交了 1 mm。削平相对面后，针头间距变为 1.25 mm，针座间只剩 1.17 mm 钢。',
    limit:'试算只改变料柄体积，未改三维结构。体积占比不能当废品率。实际改浇注系统，还须核充填、压降和取件。'
  }
};
const get=id=>document.getElementById(id);
const set=(id,value)=>{get(id).textContent=value};
const pos=get('position');
const href=path=>(location.protocol==='file:'?'../':'https://github.com/498600589-byte/mold-design-agent/blob/main/')+path;
get('handover').href=href('上手/让AI接手.md');
let key;

function read(){
  const d=window.CASES[key], i=Number(pos.value);
  const trial=key==='wedge';
  get('back').disabled=i===Number(pos.min);
  get('next').disabled=i===Number(pos.max);
  const cursor=get('cursor');
  cursor.hidden=trial;
  if(!trial){
    cursor.style.left=(9.5+(i+0.5)*89.5/d.length)+'%';
    cursor.style.width=(80/d.length)+'%';
  }
  if (trial){
    const sprue=d[1]*i/100;
    set('distance',i+'%');
    set('tick',i===100?'原方案':'假设值');
    set('left',sprue.toFixed(3)+' mm³');
    set('right',(100*sprue/(sprue+d[0])).toFixed(2)+'%');
  } else {
    const [mm,n,v,n2,v2]=d[i];
    set('distance',mm+' mm');
    set('tick','第 '+(i+1)+' / '+d.length+' 点');
    const label=(count,volume)=>count>0?volume.toFixed(6)+' mm³':'未检出';
    set('left',label(n,v));
    set('right',label(n2,v2));
    set('cap1','初版 · '+n+' 个交叠实体');
    set('cap2','改版 · '+n2+' 个交叠实体');
  }
  pos.setAttribute('aria-valuetext',get('distance').textContent);
}

function select(){
  key=location.hash.slice(1);
  if (!Object.hasOwn(cases,key)) key='cover';
  const item=cases[key], trial=key==='wedge';
  document.querySelectorAll('nav a').forEach(a=>{
    if(a.hash==='#'+key)a.setAttribute('aria-current','page');
    else a.removeAttribute('aria-current');
  });
  get('plot').src='case-'+key+'.svg';
  get('plot').alt=item.name+(trial?'原方案用料占比':'两版交叠体积对照');
  ['type','title','detail','change','limit'].forEach(k=>set(k,item[k]));
  get('case').href=href('案例/'+item.name+'/README.md');
  get('csv').href=href('案例/'+item.name+'/'+item.csv);
  set('csv',trial?'110 条动作记录':'查看全部取样点');
  set('question',item.label);
  set('back',trial?'减 1%':'上一点');
  set('next',trial?'加 1%':'下一点');
  set('reset',trial?'原方案':'典型点');
  pos.min=trial?25:0;
  pos.max=trial?125:window.CASES[key].length-1;
  pos.value=item.index;
  if(trial){set('cap1','料柄与流道体积');set('cap2','占总胶量的比例')}
  read();
}
get('back').onclick=()=>{pos.stepDown();read()};
get('next').onclick=()=>{pos.stepUp();read()};
get('reset').onclick=()=>{pos.value=cases[key].index;read()};
pos.oninput=read;
window.addEventListener('hashchange',select);
select();