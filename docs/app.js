'use strict';
const byId = id => document.getElementById(id);
const rootUrl = 'https://github.com/498600589-byte/mold-design-agent/blob/main/';
const linkTo = path => (location.protocol === 'file:' ? '../' : rootUrl) + path;
document.querySelectorAll('[data-path]').forEach(a => a.href = linkTo(a.dataset.path));
function el(tag, text, cls) {
  const node=document.createElement(tag);
  if (text !== undefined) node.textContent=text;
  if (cls) node.className=cls;
  return node;
}
function switchPlant(key) {
  const a=key==='a';
  const machine=a?[460,360,780]:[310,250,530];
  const demand=[320,260,580];
  const target=byId('measures');
  target.replaceChildren();
  ['闭模厚度上限','开模行程','模板最大间距'].forEach((item,i)=>{
    const margin=machine[i]-demand[i],cell=el('div');
    cell.append(el('span',item),el('b',(margin<0?(i?'少 ':'超 '):'余 ')+Math.abs(margin)+' mm',margin<0?'bad':''),
      el('div','机台 '+machine[i]+' mm　需求 '+demand[i]+' mm','small'));
    target.append(cell);
  });
  byId('result').textContent=a?'甲厂机 01 通过这三项，可留作候选。':'乙厂机 01 排除。闭模超限，开模空间也不够。';
  for (const id of ['a','b']) byId(id).setAttribute('aria-pressed',String(id===key));
}
['a','b'].forEach(id=>byId(id).onclick=()=>switchPlant(id));switchPlant('b');
const all=window.MOLD_RULES, fields={when:'适用情形',action:'先做什么',inputs:'所需资料',hard:'必须核实',soft:'可协商项',reject:'否决条件',missing:'资料缺失时',test:'怎么验证',authority:'依据要求',owner:'责任岗位',feedback:'保留记录'};
const hints=['全部',...new Set(all.map(r=>r.group))];
let group='全部',limit=6;
byId('total').textContent=all.length;
for(const name of hints) {
  const btn=el('button',name); btn.onclick=()=>{group=name;limit=6;show();};byId('chips').append(btn);
}
function show() {
  const words=byId('q').value.toLowerCase().trim().split(/\s+/).filter(Boolean);
  const list = all.filter(r=>group==='全部'||r.group===group).filter(r=>{
    const s=Object.values(r).join(' ').toLowerCase();return words.every(w=>s.includes(w));
  });
  const score=r=>words.reduce((s,w)=>s+(r.id.toLowerCase()===w?99:r.title.includes(w)?4:0),0);
  list.sort((a,b)=>score(b)-score(a));
  byId('count').textContent=list.length?'找到 '+list.length+' 条　·　展开查看复核要求':'没找到。试试缩短关键词，或清空专题筛选。';
  for(const b of byId('chips').children)b.setAttribute('aria-pressed',String(b.textContent===group));
  byId('hits').replaceChildren();
  for(const r of list.slice(0,limit)){
    const entry=el('details'), top=el('summary'),body=el('div',undefined,'body');
    top.append(el('span',r.id+'　'+r.group),document.createTextNode(r.title));
    for(const [field,label] of Object.entries(fields)){
      const p=el('p');p.append(el('strong',label),el('span',r[field]));body.append(p);
    }
    for(const [label,url] of [['打开专题',linkTo(r.page)],['查看公开来源 ↗',r.source]]){
      const a=el('a',label,'link');a.href=url;a.rel='noopener noreferrer';a.target='_blank';body.append(a);
    }
    entry.append(top,body);entry.open=list.length===1;byId('hits').append(entry);
  }
  byId('more').hidden=list.length<=limit;
}
byId('more').onclick=()=>{limit+=6;show();};
byId('q').oninput=()=>{limit=6;show();};
byId('clear').onclick=()=>{group='全部';byId('q').value='';limit=6;show();byId('q').focus();};show();