/* 只读发布时的脱敏快照。切换产品和方向不发起网络请求。 */
(() => {
  'use strict';
  const $ = id => document.getElementById(id);
  const { axes, parts } = window.moldStudy;
  const scope = $('studyPart');
  const count = bits => bits ? [...bits].filter(v => v === '1').length : 0;
  const combined = axes.map((axis,i) => axis.checks.map((_,j) =>
    parts.some(p => p.work[i]?.[j] === '1') ? '1' : '0').join(''));
  const focus = [
    '哪一块钢成型倒扣？改变开模方向后，产品会留在哪一侧？',
    '芯子离开塑件以后，下一块钢还有没有退路？',
    '斜顶跟着顶针板走多远，才能让扣位完全脱开？',
    '顶针落在哪里？顶出后，取件时会不会再撞针？',
    '顶面不能留痕时，侧浇口和行位、水孔会不会抢位置？',
    '浇口套挪位后，水路能否避开螺钉，整圈是否连通？'
  ];
  scope.add(new Option('整批实例 · 51 件合并查重', 'all'));
  parts.forEach((p,i) => scope.add(new Option(p.name, String(i))));
  scope.value = String(parts.findIndex(p => p.name === '圆头长槽双耳横孔折板'));
  let active = 3;
  const polar = (i, radius) => [170 + radius * Math.sin(i*Math.PI/3), 140 - radius * Math.cos(i*Math.PI/3)];
  const pointString = points => points.map(p => p.join(',')).join(' ');
  const svg = $('webChart');
  function draw(tag, attrs) {
    const node = document.createElementNS('http://www.w3.org/2000/svg',tag);
    for (const [key,value] of Object.entries(attrs)) node.setAttribute(key,String(value));
    svg.append(node);
  }
  const buttons = axes.map((axis,i) => {
    const button = document.createElement('button');
    const [x,y] = [[50,8],[86,29],[86,71],[50,92],[14,71],[14,29]][i];
    button.type='button';
    button.style.left = x+'%';
    button.style.top = y+'%';
    button.append(axis.label,document.createElement('b'));
    button.addEventListener('click', () => {active=i;render();});
    $('studyAxes').append(button);
    return button;
  });
  function render() {
    const part = scope.value === 'all' ? null : parts[Number(scope.value)];
    const work = part ? part.work : combined;
    $('studyFrames').href=part?'frames.html#'+encodeURIComponent(part.name):'frames.html';
    $('studyFrames').textContent=part?'看本件逐帧对照 →':'查看全部逐帧对照 →';
    const j = work[active];
    const earned = work.reduce((s,bits) => s + count(bits),0);
    const possible = 5 * work.filter(bits => bits !== null).length;
    svg.replaceChildren();
    for (let i=1;i<=5;i++) {
      draw('polygon',{points:pointString(axes.map((_,k)=>polar(k,18*i))),fill:'none',stroke:'#c3d5d9'});
    }
    const polygon=[];
    work.forEach((bits,i)=>{
      const [x,y]=polar(i,90);
      draw('line',{x1:170,y1:140,x2:x,y2:y,stroke:'#c3d5d9','stroke-dasharray':bits===null?'4 5':'none'});
      buttons[i].setAttribute('aria-pressed',String(i===active));
      buttons[i].lastElementChild.textContent = bits===null?'—':count(bits)*20+'%';
      buttons[i].setAttribute('aria-label',axes[i].label+'，'+(bits===null?'未采用':count(bits)+' 项有记录，共 5 项'));
      if (bits!==null) polygon.push(polar(i,18*count(bits)));
    });
    draw('polygon',{points:pointString(polygon),fill:'#3eba9e','fill-opacity':.19,stroke:'#006658','stroke-width':2});
    for (const [cx,cy] of polygon) draw('circle',{cx,cy,r:4,fill:'#006658',stroke:'#fff'});
    $('studySummary').textContent=(part?'本件':'整批')+'覆盖 '+Math.round(100*earned/possible)+'%　·　'+earned+' / '+possible+' 项';
    $('studyGeo').textContent=part?'几何复核 '+part.geo+' 分　·　'+part.issue:'51 件去重统计　·　任一件有记录即计一次';
    $('studyTitle').textContent=axes[active].label+'　'+(j===null?'未采用':count(j)+' / 5 项有记录');
    $('studyFocus').textContent=focus[active];
    $('studyChecks').replaceChildren();
    axes[active].checks.forEach((text,i)=>{
      const li=document.createElement('li'),mark=document.createElement('b');
      mark.className=j===null?'':j[i]==='1'?'recorded':'missing';
      mark.textContent=j===null?'不计入':j[i]==='1'?(part?'有记录':'有实例'):(part?'未完成':'暂无实例');
      li.append(text,mark);
      $('studyChecks').append(li);
    });
    $('studyCaveat').textContent=!part?'这些记录可能来自不同方案。覆盖率只说明有多少内容可学。':
      j===null?'这件没有采用该机构，五项均从本件分母中去除。':
      part.name==='圆头长槽双耳横孔折板'?'本件覆盖率包括后补教学架与重拆，几何分仍按最初方案计算。':
      '这里只统计本件交出的记录。候选位置不能代替完整结构，其他件的成果不计入。';
  }
  scope.addEventListener('change',render);
  render();
  $('studyPanel').hidden=false;
})();

// 日报只在浏览本页时轮播。所有记录在图下按日期直接展开。
(() => {
  const items = Array.from(document.querySelectorAll('.dayFlash'));
  if (items.length < 2) return;
  const strip = document.getElementById('dayStrip');
  const pause = document.getElementById('rollPause');
  const reduced = matchMedia('(prefers-reduced-motion: reduce)');
  let index = 0, paused = reduced.matches;
  pause.hidden = false;
  function refresh() {
    pause.textContent = paused ? '继续滚动' : '暂停滚动';
    pause.setAttribute('aria-pressed',String(paused));
  }
  pause.addEventListener('click', () => { paused = !paused; refresh(); });
  reduced.addEventListener('change', () => { if (reduced.matches) { paused = true; refresh(); } });
  refresh();
  setInterval(() => {
    if (paused || document.hidden || strip.matches(':hover') || !window.getSelection().isCollapsed) return;
    items[index].hidden = true;
    index = (index + 1) % items.length;
    items[index].hidden = false;
  }, 9000);
})();
