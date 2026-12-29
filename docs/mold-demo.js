// 欢迎页的单穴开合示意。用同一投影绘制刚性零件，只演示动作次序。
(() => {
  const host = document.getElementById('moldRig');
  if (!host) return;
  const ink = '#14354a', white = '#fffff7';
  const travel = 193, plate = 80, post = 141, lift = 55;
  const paint = name => `url(#rig-${name})`;
  const grad = (name, colors, vertical = false) =>
    `<linearGradient id="rig-${name}" x2="${vertical ? 0 : 1}" y2="${vertical ? 1 : 0}">${colors.map(([off, color]) =>
      `<stop offset="${off}%" stop-color="${color}"/>`).join('')}</linearGradient>`;
  const finishes = {
    jade: ['#58ddbd', '#05b99d', '#008678', '#006d69', '#00575c'],
    milk: ['#ffedc4', '#fffbee', '#fff1d6', '#e3d1ad', '#c9b992'],
    gold: ['#ffbc46', '#ffe188', '#ffc552', '#f39b20', '#c8791f'],
    steel: ['#c5dfea', '#dfeef2', '#95bcca', '#698ca3', '#50758b'],
    orange: ['#ffb045', '#ff8522', '#ff691c', '#e84a12', '#ce3e0d'],
  };
  const defs = Object.entries(finishes).map(([name, [a,b,c,d,e]]) =>
    grad(name, [[0,a],[5,b],[14,b],[63,c],[69,b],[75,d],[98,e],[100,d]])).join('') +
    grad('sea', [[0,'#b8ffdf'],[100,'#48d6b3']], true) +
    grad('ivory', [[0,white],[100,'#fff1c9']], true) +
    grad('alloy', [[0,'#9bbecf'],[47,'#e8f6f9'],[100,'#b1d0de']], true) +
    grad('tangerine', [[0,'#ffbd3b'],[42,'#ff9224'],[100,'#ff791b']], true) +
    grad('shaft', [[0,'#4c748c'],[13,'#adcbd9'],[30,'#fff'],[40,'#e1f7fd'],
      [46,'#9dbece'],[71,'#6791ad'],[88,'#49748e'],[100,'#a4c6d4']]) +
    '<filter id="rig-shadow" x="-20%" y="-50%" width="140%" height="200%"><feGaussianBlur stdDeviation="9"/></filter>';

  const group = (attrs, content) => `<g ${attrs}>${content}</g>`;
  const at = (x,y,s) => group(`transform="translate(${x} ${y})"`, s);
  const layer = (id,s) => group(`id="rig-${id}"`,s);
  const style = (f,s,w) => `fill="${f}" stroke="${s}" stroke-width="${w}"`;
  const path = (d,f='none',s=ink,w=2) => `<path d="${d}" ${style(f,s,w)}/>`;
  const oval = (x,y,a,b,f,s='none',w=2) =>
    `<ellipse cx="${x}" cy="${y}" rx="${a}" ry="${b}" ${style(f,s,w)}/>`;
  const line = (d,color,width) => path(d,'none',color,width);
  // x 沿正面向右，y 向后，z 向上。每块板的圆角、侧壁和倒角共用轮廓。
  const pt = (x,y,z=0) => [x + .66*y, .21*x - .41*y - z];
  const on = (x,y,z,s) => at(...pt(x,y,z),s);
  const face = (x,y,z,s) => group(`transform="matrix(1 .21 0 1 ${pt(x,y,z).join(' ')})"`,s);
  const side = (x,y,z,s) => group(`transform="matrix(.66 -.41 0 1 ${pt(x,y,z).join(' ')})"`,s);
  function contour(a,b,r,z=0) {
    const p = (x,y) => pt(x,y,z);
    // 两侧圆角的水平投影达到极值后被自身遮挡。按切点截取二次曲线。
    const t = .66/1.66, u = 1-t;
    const start = p(-a+r*t*t,-b+r*u*u), end = p(a-r*t*t,b-r*u*u);
    const left = p(-a+r*t,-b), right = p(a,b-r*u);
    const front = `L${p(a-r,-b)} Q${p(a,-b)} ${p(a,-b+r)} L${p(a,b-r)}`;
    return {
      edge: `M${start}Q${left} ${p(-a+r,-b)} ${front} Q${right} ${end}`,
      top: `M${p(-a,-b+r)} Q${p(-a,-b)} ${p(-a+r,-b)} ${front} Q${p(a,b)} ${p(a-r,b)} L${p(-a+r,b)} Q${p(-a,b)} ${p(-a,b-r)} Z`,
      back: `L${end} Q${right} ${p(a,b-r)} L${p(a,-b+r)} Q${p(a,-b)} ${p(a-r,-b)} L${p(-a+r,-b)} Q${left} ${start}`
    };
  }
  function block(a,b,r,h,color,top,w=3) {
    const c = contour(a,b,r);
    return path(c.edge+contour(a,b,r,-h).back+'Z',paint(color),ink,w) +
      path(c.top,paint(top),ink,w) +
      group('opacity=".78"',line(contour(a-4,b-4,r-3).edge,white,2.4));
  }
  function drum(r,h,color,top,w=2.4) {
    const d = r*.46;
    return path(`M${-r} 0v${h}a${r} ${d} 0 0 0 ${r*2} 0V0Z`,paint(color),ink,w) +
      oval(0,0,r,d,top,ink,w);
  }
  function screw(r) {
    return oval(0,1,r,r*.47,white) + oval(0,0,r,r*.46,'#44657b',ink,1.7) +
      oval(0,1,r*.76,r*.31,'#adc6d0') +
      path(`M${-r*.45} 1l${r*.23} ${-r*.2}h${r*.44}l${r*.23} ${r*.2}l${-r*.23} ${r*.2}h${-r*.44}Z`,ink,'none');
  }
  const guides = [[-143,65],[143,65],[-143,-65],[143,-65]];
  const guidePost = drum(12,post,'shaft','#e0f4fc') + oval(0,0,8,3.4,'#a1bfce') +
    line('M-10 11q10 7 20 0','#6c98a9',1.5) + line('M-9 14q6 4 12 3',white,1.6);
  const guide = (x,y) => on(x,y,0,
    oval(2,1,24,10,'#10546955') +
    oval(0,0,21,9.7,'#ffb343',ink,2.4) + oval(0,0,17,7.3,'#ffe79e') +
    at(0,-post,guidePost));
  const socket = (x,y,i) => on(x,y,plate,
    oval(0,1,21,9.5,'#355069',ink) + oval(0,0,20,9,'#ffd471',ink) +
    oval(0,0,13,6.3,'#40596a',ink) +
    `<clipPath id="rig-bore${i}"><path d="M-18 -100H18V0H13A13 6 0 0 1 -13 0H-18Z"/></clipPath>` +
    group(`clip-path="url(#rig-bore${i})"`, group('data-rod=""',guidePost)));
  const eye = x => at(x,-2,
    oval(0,0,8.8,11.6,ink) + oval(-2.3,-4,3.2,3.6,white) + oval(3,4,1.5,1.9,'#7ae4d8'));
  const smile = face(0,-98,-57,
    oval(-60,9,12,5.7,'#ffa585') + oval(60,9,12,5.7,'#ffa585') + eye(-41) + eye(41) +
    path('M-12 1Q0 5 12 1C11 22 -11 22 -12 1Z',ink,ink,2.5) +
    path('M-7 10Q0 4 7 10Q0 19 -7 10Z','#ff8973','none') +
    line('M-50 -18q7 -4 13 -2M37 -20q6 -2 13 2',ink,2.6));
  const plug = color => oval(0,2,14,14,'#fff2cd') + oval(0,0,14,14,'#4e7886',ink,2.5) +
    oval(0,0,9,9,color,ink,2.2) + line('M-4 -3Q-3 -5 0 -5',white,2);
  const vents = [-1,1].map(dir => [-1,0,1].map(j =>
    face(dir*108+j*10,-98,-56,line('M-2 6L2 -6','#9a845d',4))).join('')).join('');
  const feet = at(0,93,block(181,112,27,27,'jade','sea',3.6)) +
    at(0,82,block(165,94,21,14,'steel','alloy')) +
    at(0,24,block(170,98,24,61,'milk','ivory',3.4)) + smile + vents +
    side(170,-37,-55,plug('#ffac43')) + side(170,25,-55,plug('#6ce5d2')) +
    at(0,0,block(170,98,24,24,'jade','sea',3.4));
  const insert = path(contour(101,72,18).top,paint('alloy'),ink,2.6) +
    line(contour(96,67,14).top,white,1.5) +
    [-82,82].map(x => [-47,47].map(y => on(x,y,0,screw(7))).join('')).join('') +
    path(contour(65,44,24).top,'#517688',ink,1.8) +
    at(0,-14,block(56,35,20,14,'steel','alloy',2.3));
  const pins = [-33,33].map(x => on(x,0,14,oval(0,0,8,4,'#567287',ink,1.6) +
    `<clipPath id="rig-pin${x}"><path d="M-10 -80H10V0H7A7 3 0 0 1 -7 0H-10Z"/></clipPath>` +
    group(`clip-path="url(#rig-pin${x})"`, group('data-pin=""',drum(6,lift+1,'shaft','#ffdc7a',2))))).join('');
  const part = at(0,-22,block(63,42,24,22,'orange','tangerine',3) +
    line(contour(57,36,20).top,'#ffc350',2.5) +
    line('M-62 -3q-6 -6 7 -12l14 -6','#fff1af',4.5) +
    group('transform="matrix(1 .21 -.66 .41 0 0)"',
      path('M-23 4Q-18 -10 -10 3M10 3Q18 -10 23 4M-6 10Q0 18 6 10','none',ink,4.5)));
  const crown = at(0,-12,block(170,98,24,12,'gold','ivory')) +
    at(0,-51,block(170,98,24,39,'jade','sea',3.5)) +
    face(0,-98,32,line('M-111 0H-65M65 0H111','#56dfc2',3.5) +
      [-18,0,18].map(x => oval(x,0,4,4,x ? '#b4ffe8' : '#ffd169',ink,1.6)).join('')) +
    side(170,0,31,line('M-55 0h110','#005d59',5) + line('M-55 -2h110','#46c5af',2)) +
    at(0,-plate,block(181,112,27,29,'milk','ivory',3.6)) +
    [-1,1].map(a => [-1,1].map(b => on(a*81,b*79,plate,screw(10))).join('')).join('') +
    guides.map(([x,y],i) => socket(x,y,i)).join('') +
    on(0,0,plate,oval(1,2,63,29,'#6a552634') +
      at(0,-7,drum(56,7,'steel','#e0f0f6') + oval(0,0,48,22,'#91b6c6',ink,1.8)) +
      at(0,-15,drum(40,8,'gold','#ffdc72') + oval(0,0,30,13.6,'#bc691c',ink,2.2) +
        oval(0,1,23,10,ink) + oval(0,3,15,5.8,'#315268') +
        line('M-32 -7Q-24 -14 -7 -15',white,2.5)));

  const shadow = group('filter="url(#rig-shadow)" opacity=".22"',
    at(1,129,path(contour(183,109,36).top,'#103c46','none')));
  const scene = shadow + feet + insert + layer('ambient',path(contour(168,97,24).top,ink,'none')) +
    guides.slice(0,2).map(p => guide(...p)).join('') +
    layer('contact',path(contour(70,48,27).top,'#0d3146','none')) +
    pins + layer('part',part) + guides.slice(2).map(p => guide(...p)).join('') +
    layer('upper',crown);
  host.innerHTML = `<svg xmlns="http://www.w3.org/2000/svg" role="img" viewBox="-10 0 640 600"
    width="100%" height="100%" style="display:block" preserveAspectRatio="xMidYMid meet"
    stroke-linejoin="round" stroke-linecap="round" aria-label="单穴注塑模具动作示意">
    <defs>${defs}</defs>${layer('assembly',scene)}</svg>`;
  const get = id => host.querySelector('#rig-'+id);
  const assembly = get('assembly'), upper = get('upper'), cap = get('part');
  const shade = get('contact'), ambient = get('ambient');
  const rods = host.querySelectorAll('[data-rod]'), push = host.querySelectorAll('[data-pin]');
  const move = (el,x,y) => el.setAttribute('transform',`translate(${x} ${y})`);
  const clamp = x => Math.max(0,Math.min(1,x));
  function render(phase) {
    const p = Number.isFinite(phase) ? phase : 1;
    const open = clamp(p), eject = clamp(p-1), take = clamp(p-2);
    const gap = travel*open, z = lift*eject;
    // 先沿开模方向离开顶针，再从两列导柱之间向右取件。
    const away = clamp((take-.22)/.78), rise = 18*clamp(take/.22)+26*away*away;
    // 平移整幅构图以保持居中，所有零件使用相同的比例。
    move(assembly,310-60*away,366-70*(1-open));
    move(upper,0,-gap);
    rods.forEach(el => move(el,0,gap+plate-post));
    push.forEach(el => move(el,0,-z));
    move(cap,...pt(282*away,0,z+rise));
    shade.setAttribute('opacity',.24-.18*eject-.06*take);
    ambient.setAttribute('opacity',.28*(1-open)**2);
  }
  window.moldDemo = {render};
  render(1);
})();
