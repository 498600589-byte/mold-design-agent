"""从已公开的逐件摘要生成项目日报图，手动运行，不上传。"""
from pathlib import Path
from collections import Counter
from datetime import date, timedelta
from html import escape
import argparse
import csv
import json
import math
import re
import subprocess

root = Path(__file__).resolve().parents[1]
docs = root / 'docs'
history = root / '项目日报/每日统计.json'
AXES = ('分型与倒扣','行位','斜顶','顶出','进胶','水路')
STAGES = ('待补','未涉及','不适用','研读','比选','核查','复验')
PRACTICE = '产品实战'
EXAMPLE = '公开算例'


def practice(body):
    """只收公开日报上可见的汇总。每项记录所做的事，不换算能力分。"""
    rows=body.splitlines()
    def field(name):
        tag=f'**{name}**'
        values=[r[len(tag):].strip() for r in rows if r.startswith(tag)]
        if len(values)!=1 or not values[0]:
            raise ValueError(f'请核对日报中的「{name}」')
        return values[0]
    if any(row.startswith('**公开算例**') for row in rows):
        if any(row.startswith('**产品实战**') for row in rows):
            raise ValueError('算例和产品套数须分别统计')
        title=field(EXAMPLE)
        if len(title)>16 or any(c in title for c in '<>[]|'):
            raise ValueError('算例指标须是含单位的简短纯文本')
        samples=[]
        for row in rows:
            if not row.startswith('|'):
                continue
            cells=[v.strip() for v in row.strip('|').split('|')]
            if len(cells)==4 and cells[0] not in ('方案','---') and cells[0] not in AXES:
                label,value=cells[:2]
                if not re.fullmatch(r'[一-鿿A-Za-z0-9]{1,7}',label) or not re.fullmatch(r'[0-9]{1,5}(?:[.][0-9]{1,2})?',value) or float(value)<=0:
                    raise ValueError('核对算例方案名和正数值')
                samples.append([label,value])
        if len(samples)!=3 or len({v[0] for v in samples})!=3:
            raise ValueError('请列出三组不同的算例方案')
        result=dict(口径=EXAMPLE,指标=title,对比=samples)
    else:
        m=re.fullmatch(r'新增 (\d+) 套 · 其中复盘完成 (\d+) 套 · 旧案复查 (\d+) 套',field(PRACTICE))
        if not m:
            raise ValueError('请按模板填写产品实战统计')
        new,done,old=map(int,m.groups())
        if done>new or new>5:
            raise ValueError('复盘完成数不能大于新增数，每日最多五套独立新产品')
        result=dict(口径=PRACTICE,新增=new,复盘完成=done,旧案复查=old)
    stages={}
    for row in rows:
        if not row.startswith('|'):
            continue
        cells=[x.strip() for x in row.strip('|').split('|')]
        if cells[0] not in AXES:
            continue
        if len(cells)!=3 or cells[0] in stages or cells[1] not in STAGES or not cells[2]:
            raise ValueError('方向表存在重复、阶段不明或缺少依据')
        stages[cells[0]]=cells[1]
    if tuple(stages)!=AXES:
        raise ValueError('按模板顺序填写全部六个方向')
    review=[field(k) for k in ('改动','发现','再验')]
    if any(len(s)>19 or any(c in s for c in '<>[]|') for s in review):
        raise ValueError('请用不超过 19 字的纯文本概括改动、发现、再验')
    return dict(result,六项阶段=list(stages.values()),复盘要点=review)



def paired(data, day):
    """只接受已报的分档复盘。按结报日期聚合，未报的班不补零。"""
    rows=[r for r in data.get('班报', []) if r['日期']==day]
    if not any('双卷' in r for r in rows):
        return None
    keys={'实作','查清失败','对照','方法','新增核清','转未决'}
    totals={k:0 for k in keys-{'实作'}}
    active=[0]*3
    done=[0]*3
    for row in rows:
        q=row.get('双卷')
        if not isinstance(q,dict) or set(q)!=keys or row['未分档']!=0:
            raise ValueError('同日班报须采用同一分档口径')
        n=q['实作']
        finished=[row[g] for g in '难中易']
        if not isinstance(n,list) or len(n)!=3 or any(type(x)!=int or x<0 for x in n+finished+[q[k] for k in totals]):
            raise ValueError('分档和测算值应为非负整数')
        if any(f>a for f,a in zip(finished,n)) or q['查清失败']>sum(finished):
            raise ValueError('请复查实作、已结与查清失败的包含关系')
        # 同一题的同一检查项只进一个格，不能把补验当作新答。
        before,after=q['对照'],q['方法']
        added,lost=q['新增核清'],q['转未决']
        if before+added!=after+lost or lost>before or before+added>5*sum(n):
            raise ValueError('首答增减与每件五项的分母不符')
        for i in range(3):
            active[i]+=n[i]
            done[i]+=finished[i]
        for k in totals:
            totals[k]+=q[k]
    return dict(totals,实作=active,完成=done,合计=sum(done),分母=sum(active))


def checklist(path):
    """两班公开清单只代表检查点覆盖。首答与看过答案后的补练分别统计。"""
    with (root/path).open(encoding='utf-8-sig',newline='') as f:
        rows=list(csv.DictReader(f))
    if (Counter(row['方向'] for row in rows)!={a:5 for a in AXES}
        or len({(row['方向'],row['检查点']) for row in rows})!=30
        or any(row['本批记录'] not in ('首答实例','开卷后补练','无实作证据') for row in rows)):
        raise ValueError('清单须逐方向提供五个不重复的检查点和记录状态')
    return {kind:[sum(row['方向']==k and row['本批记录']==kind for row in rows)
                  for k in AXES] for kind in ('首答实例','开卷后补练')}


def snapshot(day, data):
    date.fromisoformat(day)
    if not (root / '项目日报' / (day+'.md')).exists():
        raise ValueError('需要同日的项目日报')
    entries = subprocess.check_output(['git','ls-files','-z','--','*.md'], cwd=root).decode().strip(chr(0)).split(chr(0))
    if len(entries) != len(set(entries)) or not all((root / p).is_file() for p in entries):
        raise ValueError('索引与文件清单不一致')
    counts={'日期':day,'文档数':len(entries),'知识库内文档':sum(p.startswith('知识库/') for p in entries),
            'Wiki正文':sum(p.startswith('知识库/wiki/') and p not in ('知识库/wiki/index.md','知识库/wiki/log.md') for p in entries)}
    if '项目日报/'+day+'.md' not in entries:
        raise ValueError('请先核对并跟踪同名日报')
    body=(history.parent/(day+'.md')).read_text('utf8')
    if paired(data,day) is not None:
        if '**产品实战**' in body or '**公开算例**' in body:
            raise ValueError('不能混用双卷和产品实战')
        return dict(counts,口径='双卷复盘')
    if day!='2026-12-29':
        return {**counts,**practice(body)}
    data=json.loads((docs/'study-data.js').read_text('utf8').split('window.moldStudy = ',1)[1].strip().rstrip(';'))
    with (root/'案例/成型钢对照.csv').open(encoding='utf-8-sig',newline='') as f:
        rows=list(csv.DictReader(f))
    if len(rows)!=len(data['parts']) or len({r['产品形态'] for r in rows})!=len(rows):
        raise ValueError('产品键缺失或重复')
    bins=Counter()
    by_name={r['产品形态']:r for r in rows}
    hit=[set() for _ in range(6)]
    for p in data['parts']:
        row=by_name[p['name']]
        done=slots=0
        for k,mask in enumerate(p['work']):
            if mask is None:
                continue
            if len(mask)!=5 or set(mask)-set('01'):
                raise ValueError('检查点口径已变')
            done+=mask.count('1')
            slots+=5
            hit[k].update(j for j,t in enumerate(mask) if t=='1')
        pct=round(100*done/slots,1)
        if (p['geo'],done,slots)!=(int(row['几何分']),int(row['已交点数']),int(row['适用点数'])):
            raise ValueError(p['name'])
        bins[(p['geo'],pct)]+=1
    return {**counts,
            '本批件数':len(rows),'六项有记录':[len(v) for v in hit],
            '几何分与覆盖率及件数':[[g,c,n] for (g,c),n in sorted(bins.items())]}


def draw(history_data,mobile=False):
    days=history_data['日报']
    last=days[-1]
    pair=paired(history_data,last['日期'])
    practical=last.get('口径') in (PRACTICE,EXAMPLE)
    if not pair and not practical:
        counts=last['六项有记录']
        number=last['本批件数']
        groups=last['几何分与覆盖率及件数']
        full=sum(n for g,c,n in groups if g==100)
        below=sum(n for g,c,n in groups if g==100 and c<50)
        average=sum(g*n for g,c,n in groups)/number
    W,H=(570,1294) if mobile else (1160,698)
    ink='#102e41';muted='#465f70';jade='#007162';orange='#ad481f'
    out=[f'<svg xmlns="http://www.w3.org/2000/svg" width="{W}" height="{H}" viewBox="0 0 {W} {H}" role="img" aria-label="项目日报，六项学习覆盖、文档增长和产品复核分布">',
         '<style>text{font-family:"Microsoft YaHei","PingFang SC","Noto Sans CJK SC",sans-serif;font-variant-numeric:tabular-nums}</style>']
    def text(x,y,word,size=18,color=ink,weight=500,anchor='start'):
        out.append(f'<text x="{x}" y="{y}" fill="{color}" font-size="{size}" font-weight="{weight}" text-anchor="{anchor}">{escape(str(word))}</text>')
    def box(x,y,w,h,color='#ffffff',r=16):
        out.append(f'<rect x="{x}" y="{y}" width="{w}" height="{h}" rx="{r}" fill="{color}"/>')
    def dot(x,y,r,color):
        out.append(f'<circle cx="{x}" cy="{y}" r="{r}" fill="{color}"/>')
    def line(x,y,x2,y2,color='#dbe5e9',weight=1):
        out.append(f'<path d="M{x},{y} L{x2},{y2}" stroke="{color}" stroke-width="{weight}" fill="none" stroke-linecap="round"/>')
    def card(x,y,label,title):
        box(x,y,540,278)
        box(x+23,y+23,6,23,jade,3)
        text(x+40,y+42,label,21,ink,700)
        text(x+517,y+42,title,18,jade,700,'end')
    if pair:
        out[0]=out[0].replace('产品复核分布','分档复盘与首答对比')
    box(0,0,W,H,'#e9f0f3',18)
    box(0,0,W,78,'#09263b',16);box(0,48,W,30,'#09263b',0)
    text(24,49,'开模学习进展',27,'#ffffff',700)
    text(W-27,49,'截至 '+last['日期'].replace('-','.'),21,'#8fe9d7',600,'end')
    def start(i):
        if mobile:return 15,94+298*i
        return 28+i%2*564,100+i//2*298
    x,y=start(0)
    end=date.fromisoformat(last['日期'])
    index={v['日期']:v for v in days}
    week=[end-timedelta(days=i) for i in range(6,-1,-1)]
    slots=[index.get(v.isoformat()) for v in week]
    first=next(v for v in slots if v is not None)
    card(x,y,'仓库文档增长', '近 7 天 · 每天一条记录')
    fields=[('文档数','仓库全部',jade),('Wiki正文','Wiki 正文',orange)]
    vals=[v[k] for v in slots if v for k,_,_ in fields]
    low=min(vals)
    high=max(vals)
    for i,(key,label,color) in enumerate(fields):
        left=x+29+242*i
        dot(left,y+74,5,color)
        num=last[key]
        text(left+13,y+80,label,16,muted,600)
        amount=f'{num} 篇' if first==last else f'{first[key]} → {num}'
        text(left+102,y+81,amount,19,color,700)
    for dy in [115,151,187]:
        line(x+43,y+dy,x+494,y+dy,'#e2ebef')
    for i,v in enumerate(week):
        xx=x+45+i*75
        text(xx,y+226,v.strftime('%m/%d'),15,muted if slots[i] else '#8296a2',600,'middle')
        if not slots[i]:
            line(xx-5,y+151,xx+5,y+151,'#a4bac5',2)
    for j,(key,label,color) in enumerate(fields):
        old=None
        for i,v in enumerate(slots):
            if not v:
                old=None
                continue
            xx=x+45+i*75
            yy=round(y+184-66*(v[key]-low)/max(high-low,1),1)
            if old:line(*old,xx,yy,color,3)
            old=(xx,yy)
            dot(xx,yy,7,'#fff')
            dot(xx,yy,5,color)
            text(xx,yy+21 if j else yy-10,v[key],16,color,700,'middle')
    text(x+23,y+257,'首个日结为基线。横线表示当天无记录。' if len(days)==1 else 'Wiki 正文已计入仓库总数。缺报日留空，折线断开。',16,muted)
    x,y=start(1)
    if practical:
        out[0]=out[0].replace('六项学习覆盖和产品复核分布','六项学习阶段和每日新方案复盘')
        card(x,y,'六项学习记录','阶段不代表得分')
    else:
        card(x,y,'六项学习覆盖','当日无同口径记录' if pair else f"当日 {sum(counts)}/30 项有实例")
    for i,v in enumerate(week):
        xx=x+153+i*56
        text(xx,y+70,v.strftime('%m/%d'),14,muted if slots[i] else '#8296a2',550,'middle')
    supplements=history_data.get('补录清单',{})
    colors=['#e7ecef','#cfede8','#a6dfd2','#61bca6','#168979',jade]
    for k,axis in enumerate(AXES):
        yy=y+89+26*k
        text(x+22,yy+6,axis,17,ink,550)
        for i,v in enumerate(slots):
            xx=x+153+i*56
            if v and '六项阶段' in v:
                stage=v['六项阶段'][k]
                bg,fg=([('#faead9',orange),('#edf1f4',muted),('#edf1f4',muted),
                        ('#e2edf9','#294b77'),('#cfede8',jade),(jade,'#fff'),('#184c64','#fff')][STAGES.index(stage)])
                box(xx-25,yy-11,50,22,bg,4)
                text(xx,yy+5,stage,14,fg,600,'middle')
                continue
            supplement=supplements.get(v['日期']) if v else None
            if supplement:
                n=supplement['首答实例'][k]
                add=supplement['开卷后补练'][k]
                if add:
                    box(xx-25,yy-11,50,22,'#e2edf9',4)
                    text(xx,yy+5,f'{n}+补{add}',13,'#294b77',600,'middle')
                    continue
            else:
                n=v['六项有记录'][k] if v and '六项有记录' in v else None
            box(xx-25,yy-11,50,22,colors[n] if n is not None else '#f3f6f8',4)
            text(xx,yy+5,f'{n}/5' if n is not None else '–',15,('#fff' if n>=4 else ink) if n is not None else '#9aadb7',600,'middle')
    if practical:
        if any(v and v['日期'] in supplements for v in slots):
            text(x+23,y+256,'每项 5 点。0+补3 表示首答 0 项，开卷后另练 3 项。横线为无记录。',14,muted)
        else:
            text(x+23,y+256,'文字表示当天做了什么。分数形式仅指历史检查点覆盖。',16,muted)
        x,y=start(2)
        if last['口径']==EXAMPLE:
            out[0]=out[0].replace('六项学习覆盖、文档增长和产品复核分布','六项学习阶段、文档增长和公开算例')
            card(x,y,'公开算例',last['指标'])
            largest=max(float(v) for _,v in last['对比'])
            for j,(name,val) in enumerate(last['对比']):
                yy=y+88+j*51
                text(x+24,yy,name,17,ink,600)
                box(x+160,yy-14,264,14,'#e9f0f3',6)
                box(x+160,yy-14,round(264*float(val)/largest,2),14,jade,6)
                text(x+514,yy,val,18,ink,650,'end')
            text(x+23,y+252,'同一组假设下比较三种方案。算例不计入实战套数。',16,muted)
        else:
            card(x,y,'新方案复盘',f"当日新增 {last['新增']} 套 · 旧案 {last['旧案复查']} 套")
            for i,v in enumerate(slots):
                xx=x+45+i*75
                text(xx,y+207,week[i].strftime('%m/%d'),15,muted,550,'middle')
                if not v or v.get('口径')!=PRACTICE:
                    text(xx,y+150,'—',17,'#8296a2',550,'middle')
                    continue
                n,d=v['新增'],v['复盘完成']
                for j in range(5):
                    box(xx-20,y+165-18*j,40,14,jade if j<d else '#89a6bd' if j<n else '#eaf0f4',3)
                text(xx,y+77,f'{d}/{n}' if n else '无新增',15,ink,650,'middle')
            text(x+23,y+252,'已复盘 / 新增套数。旧案另计，横线表示无同口径记录。',16,muted)
        x,y=start(3)
        card(x,y,'今天带走什么','见当日日报')
        for j,(label,msg) in enumerate(zip(('改动','发现','再验'),last['复盘要点'])):
            yy=y+85+53*j
            text(x+24,yy,label,17,jade,700)
            text(x+89,yy,msg,19,ink,550)
        line(x+24,y+216,x+516,y+216)
        hint='这里只比较理想条件，实际表现还要用产品和工艺验证。' if last['口径']==EXAMPLE else '核查可发现问题。复盘完成不等于生产验证通过。'
        text(x+24,y+251,hint,16,muted)
        return '\n'.join(out+['</svg>',''])
    text(x+23,y+256,'横线表示没有同口径记录。0/5 表示已查但无实例。' if any(v and '口径' in v for v in slots) else '每列一天。0/5 表示本批无实例，横线表示无日结。',16,muted)
    x,y=start(2)
    if pair:
        grade=pair['完成']
        total=pair['合计']
        samples=pair['分母']
        card(x,y,'难、中、易分档复盘',f'核清 {total} / 实作 {samples} 件')
        for i,name in enumerate('难中易'):
            yy=y+87+48*i
            n=pair['实作'][i]
            text(x+24,yy+6,name,18,ink,700)
            if n:
                box(x+68,yy-9,310,18,'#e1eaef',6)
                if grade[i]:
                    box(x+68,yy-9,round(310*grade[i]/n,2),18,jade,6)
            label=f'{grade[i]} / {n} 件' if n else '没有实作'
            text(x+510,yy+6,label,18,ink,650,'end')
        failures=pair['查清失败']
        line(x+24,y+214,x+516,y+214)
        text(x+24,y+251,f'通过 {total-failures} 件　查清失败 {failures} 件　尚未核清 {samples-total} 件',17,muted,600)
        x,y=start(3)
        card(x,y,'首答核清项对比',f'每组 {samples} 件 × 5 项')
        for i,(k,label) in enumerate([('对照','只读题'),('方法','加读复盘')]):
            yy=y+89+45*i
            n=pair[k]
            text(x+24,yy+5,label,17,ink,600)
            if samples:
                box(x+117,yy-8,259,16,'#e1eaef',5)
                if n:
                    box(x+117,yy-8,round(259*n/(5*samples),2),16,'#416c85' if not i else jade,5)
            text(x+515,yy+5,f'{n} / {5*samples}' if samples else '未评',18,ink,700,'end')
        line(x+24,y+165,x+516,y+165)
        delta=pair['方法']-pair['对照']
        text(x+24,y+207,f"新增核清 {pair['新增核清']} 项　转未决 {pair['转未决']} 项　净变化 {delta:+d}",18,orange if delta<0 else ink,650)
        text(x+24,y+253,'同一处几何问题可牵动多项。首答结果不计入正式盲测。',16,muted)
        return '\n'.join(out+['</svg>',''])
    card(x,y,'逐件分布',f'{number} 件 · 圆内为件数')
    scores=sorted({g for g,c,n in groups},reverse=True)
    levels=sorted({c for g,c,n in groups})
    if len(scores)>5 or len(levels)>9:
        raise ValueError('分组已增加，请先调整图宽再发布')
    def one(values,v,low,high):
        return round(low+(high-low)*values.index(v)/max(len(values)-1,1),1)
    for val in scores:
        yy=one(scores,val,y+85,y+189)
        text(x+84,yy+6,str(val)+' 分',17,muted,600,'end')
        line(x+105,yy,x+514,yy)
    for v in levels:
        xx=one(levels,v,x+133,x+481)
        text(xx,y+233,f'{v:g}%',16,muted,500,'middle')
    for g,c,n in groups:
        xx=one(levels,c,x+133,x+481);yy=one(scores,g,y+85,y+189)
        dot(xx,yy,11+12*math.sqrt(n/max(h[2] for h in groups)),jade if g==100 else '#346681')
        text(xx,yy+5,n,15,'#fff',700,'middle')
    text(x+23,y+260,'横向按学习覆盖率分组，纵向按几何分分组。',16,muted)
    x,y=start(3)
    card(x,y,'本批几何复核',f'均分 {average:.1f} / 100')
    totalled=[(v,sum(n for g,c,n in groups if g==v)) for v in scores]
    offset=x+25
    colors=['#007162','#416c85','#cc6234','#6e638b','#a4863a']
    for i,(val,n) in enumerate(totalled):
        width=round(490*n/number,2)
        box(offset,y+72,width-1,23,colors[i],2);offset+=width
        left=x+25+i*490/len(totalled)
        dot(left+5,y+121,5,colors[i])
        text(left+17,y+127,f'{val}分 · {n}件',16,ink,600)
    line(x+25,y+149,x+515,y+149)
    text(x+25,y+186,f'{full} 件几何满分，{below} 件学习覆盖不足一半。',20,ink,700)
    text(x+25,y+220,'申报动作通过检查，未必已经做完进胶、顶出和水路。',16,muted)
    text(x+25,y+255,'正式盲测成绩和有效样本另列，未评不填零。',16,jade,600)
    return '\n'.join(out+['</svg>',''])


def rewrite(text, key, body):
    start, stop = f'<!-- {key}:start -->', f'<!-- {key}:end -->'
    if text.count(start) != 1 or text.count(stop) != 1:
        raise ValueError(f'请检查 {key} 的位置')
    return text.split(start)[0]+start+'\n'+body+'\n'+stop+text.split(stop)[1]


def shift_reports(data, last_day):
    """班报独立于已封存日结。夜班按结束日归档，尚未收到的班次不推断件数。"""
    rows=data.get('班报',[])
    if not isinstance(rows,list):
        raise ValueError('班报应为列表')
    if not rows:
        return '', '', ''
    shifts=('夜班','白班')
    grades=('难','中','易','未分档')
    fields={'日期','班次','要点',*grades}
    by_day={}
    previous=None
    for i,row in enumerate(rows):
        if not isinstance(row,dict) or set(row) not in (fields,fields|{'双卷'}):
            raise ValueError('班报字段缺失或多余')
        key,kind,note=row['日期'],row['班次'],row['要点']
        if not isinstance(key,str) or date.fromisoformat(key).isoformat()!=key or kind not in shifts:
            raise ValueError('请检查班报日期和班次')
        order=key,shifts.index(kind)
        if previous and order<=previous:
            raise ValueError('班报重复或逆序，同日先夜班后白班')
        previous=order
        if not isinstance(note,str) or not note.strip() or any(c in note for c in '<>[]|\r\n'):
            raise ValueError('班报要点应为一行纯文本')
        counts=[row[g] for g in grades]
        unknown=counts[:3]==[None]*3
        if any(type(v)!=int or v<0 for v in (counts[3:] if unknown else counts)):
            raise ValueError('班报各档应为非负整数，未分档的首班可将难、中、易同时留空')
        if unknown and (i!=0 or counts[3]==0):
            raise ValueError('只有首班有未分档件时允许三档同时留空')
        by_day.setdefault(key,{})[kind]=(sum(v for v in counts if v is not None),
            ' / '.join('—' if v is None else str(v) for v in counts),note.strip())

    for key in by_day:
        paired(data,key)
    end=date.fromisoformat(max(last_day,rows[-1]['日期']))
    week=[(end-timedelta(days=i)).isoformat() for i in range(7)]
    title='近七天新增复盘'
    rule=('按北京时间结报，夜班 08:00，白班 20:00。各班依次列出难 / 中 / 易 / 未分档件数。'
          '合计只加已报班次。破折号表示未报或未分档，0 表示已核实为零。复盘件数不计作正式盲测成绩。')
    header=['| 结报日 | 夜班 | 白班 | 日合计 | 学习要点 |','|---|---|---|---:|---|']
    def line(key):
        entries=by_day.get(key,{})
        total=str(sum(v[0] for v in entries.values()))+' 件' if entries else '—'
        cells=[f'{entries[k][0]} 件（{entries[k][1]}）' if k in entries else '—' for k in shifts]
        lessons='<br>'.join(f'{k}　{escape(v[2])}' for k,v in entries.items()) or '—'
        md=f'| {key} | {cells[0]} | {cells[1]} | {total} | {lessons} |'
        detail=''.join(f'<p>{k}　{cells[j]}</p>'+(
            f'<span>{escape(entries[k][2])}</span>' if k in entries else '') for j,k in enumerate(shifts))
        html=(f'<article class="dayItem"><div><time>{key}</time><b>日合计　{total}</b></div>'
              f'<div>{detail}</div></article>')
        return md,html
    recent=[line(day) for day in week if day>=rows[0]['日期']]
    md='\n\n### '+title+'\n\n'+rule+'\n\n'+'\n'.join(header+[v[0] for v in recent])
    html=(f'\n<div class="dayFeed"><h2>{title}</h2><p>{rule}</p>'+
          ''.join(v[1] for v in recent)+'</div>')
    older=[line(day)[0] for day in sorted(by_day,reverse=True) if day<week[-1]]
    archive=md+('\n\n### 更早的班报\n\n'+'\n'.join(header+older) if older else '')
    return md,html,archive


def build(data):
    days=data['日报']
    dates=[v['日期'] for v in days]
    if not dates or dates!=sorted(set(dates)):
        raise ValueError('日结日期有重复或逆序')
    notes={}
    for row in days:
        key=row['日期']
        if date.fromisoformat(key).isoformat()!=key or not 0<=row['Wiki正文']<=row['文档数']:
            raise ValueError('日期或文档总数有误')
        body=(history.parent/(key+'.md')).read_text('utf8')
        if row.get('口径') in (PRACTICE,EXAMPLE):
            expected=practice(body)
            if (any(r['日期']==key for r in data.get('班报',[])) or
                any(row.get(k)!=v for k,v in expected.items()) or
                set(row)!=set(expected)|{'日期','文档数','知识库内文档','Wiki正文'}):
                raise ValueError('学习记录与日报不符，或混用了旧成绩')
        elif paired(data,key):
            if row.get('口径')!='双卷复盘' or any(k in row for k in ('本批件数','六项有记录','几何分与覆盖率及件数')):
                raise ValueError('双卷复盘不能重复填入历史逐件成绩')
        else:
            axes=row['六项有记录']
            bins=row['几何分与覆盖率及件数']
            if len(axes)!=6 or not all(type(i)==int and 0<=i<=5 for i in axes):
                raise ValueError('每项应为 0 到 5 个记录')
            if not bins or sum(n for _,_,n in bins)!=row['本批件数'] or not all(n>0 and 0<=g<=100 and 0<=p<=100 for g,p,n in bins):
                raise ValueError('产品分组与件数不一致')
        lines=[s.removeprefix('**今日结论**').strip() for s in body.splitlines() if s.startswith('**今日结论**')]
        if len(lines)!=1 or not lines[0] or any(x in lines[0] for x in '<>[]|'):
            raise ValueError('日报应写一行纯文本的今日结论')
        notes[key]=lines[0]
    files={}
    strip,feed,markdown=[],[],[]
    supplements=data.get('补录清单',{})
    for day,entry in supplements.items():
        if day not in dates or not paired(data,day) or entry['更正日'] not in dates or day>entry['更正日']:
            raise ValueError('补录须与已发布的双卷日结及更正日对应')
        for name,counts in checklist(entry['来源']).items():
            if entry[name]!=counts:
                raise ValueError('补录的检查点与清单不符')
    history_rows=['| 北京日期 | 仓库文档 | Wiki 正文 | 六项学习 | 本批件数 | 几何均分 | 当日图 |',
                  '|---|---:|---:|---:|---:|---:|---|']
    def number(i,k):
        v=days[i][k]
        if not i:
            return str(v)+'（基线）'
        delta=v-days[i-1][k]
        return f'{v}（{delta:+d}）' if delta else f'{v}（持平）'
    for i in reversed(range(len(days))):
        row=days[i]
        key=row['日期']
        latest=i==len(days)-1
        base='daily' if latest else 'history/'+key
        for suffix,mobile in [('',False),('-mobile',True)]:
            active={day:v for day,v in supplements.items() if v['更正日']<=key}
            files[docs/(base+suffix+'.svg')]=draw({'日报':days[max(0,i-6):i+1],
                '班报':data.get('班报',[]),'补录清单':active},mobile)
        pair=paired(data,key)
        if row.get('口径')==EXAMPLE:
            cells="见阶段图 | — | —"
            outcome=f"公开算例 · {row['指标']}，不计产品套数"
        elif row.get('口径')==PRACTICE:
            cells=f"见阶段图 | 新增 {row['新增']} 套 | —"
            outcome=f"新方案 {row['新增']} 套，已复盘 {row['复盘完成']} 套，另复查旧案 {row['旧案复查']} 套"
        elif pair:
            cells='— | — | —'
            if key in supplements:
                rec=supplements[key]
                cells=f"首答 {sum(rec['首答实例'])}/30，另补 {sum(rec['开卷后补练'])} | — | —"
            outcome=f"完成复盘 {pair['合计']} / 实作 {pair['分母']} 件"
        else:
            avg=sum(g*n for g,_,n in row['几何分与覆盖率及件数'])/row['本批件数']
            cells=f"{sum(row['六项有记录'])}/30 | {row['本批件数']} | {avg:.1f}"
            outcome=f"六项覆盖 {sum(row['六项有记录'])}/30　·　{row['本批件数']} 件几何均分 {avg:.1f}"
        history_rows.append(f"| [{key}]({key}.md) | {number(i,'文档数')} | {number(i,'Wiki正文')} | {cells} | [看图](../docs/{base}.svg) |")
        summary=f"仓库 {number(i,'文档数')} 篇　·　Wiki 正文 {number(i,'Wiki正文')} 篇　·　{outcome}"
        strip.append(f'<div class="dayFlash"{" hidden" if not latest else ""}><time>{key}</time>'
                     f'<span>{escape(notes[key])}</span></div>')
        link=f'项目日报/{key}.md'
        detail=(f'<article class="dayItem"><div><time>{key}</time><a href="{base}.svg" class="link">当日图</a>'
                f'<a href="../{link}" data-path="{link}" class="link">读日报 ↗</a></div>'
                f'<div><p>{escape(notes[key])}</p><span>{summary}</span></div></article>')
        lesson=next((c['专题'] for c in data.get('更正记录',[]) if c['日期']==key and c.get('专题')),None)
        if lesson:
            if not (root/lesson).is_file():
                raise ValueError('补练专题不存在')
            detail=detail.replace('</p>',f'　<a class="link" href="../{escape(lesson)}" data-path="{escape(lesson)}">读补练与复算 ↗</a></p>')
        feed.append(detail)
        markdown.append(f"**[{key}]({link})**　{notes[key]}\n\n{summary}　[看当日图](docs/{base}.svg)")
        if lesson:
            markdown[-1]+=f"　[读补练与复算]({lesson})"
    practical=days[-1].get('口径') in (PRACTICE,EXAMPLE)
    shifts=data.get('班报',[])
    anchor=shifts[-1]['日期'] if practical and shifts else dates[-1]
    weekly,shift_html,all_shifts=shift_reports(data,anchor)
    if practical:
        weekly=shift_html=''
        all_shifts=all_shifts.replace('近七天新增复盘','历史双班复盘')
    files_out='\n\n'.join(markdown)
    readme=root/'README.md'
    pages=docs/'index.html'
    archive=history.parent/'README.md'
    files[archive]=rewrite(archive.read_text('utf8'),'daily-history','\n'+'\n'.join(history_rows)+all_shifts+'\n')
    headline=f"[{dates[-1]} · 读最新日报](项目日报/{dates[-1]}.md)　{notes[dates[-1]]}" if practical else ''
    files[readme]=rewrite(readme.read_text('utf8'),'project-day',f'''## 开模学习进展 · 每日趋势{weekly}

{headline}

<picture>
  <source media="(max-width: 680px)" srcset="docs/daily-mobile.svg">
  <img width="100%" src="docs/daily.svg" alt="最近七天的仓库文档、Wiki 正文、六项学习覆盖和当日复盘。缺报日期不填零。">
</picture>

**上排看历史，下排看当天复盘。** 六个方向记录当日做了什么。公开算例记录方案比较和局部复验，不计入实战套数。新方案按产品家族计数，复查旧案另列。历史分数形式表示检查点覆盖。正式盲测独立计分。

### 每天学到什么

{files_out}

[滚动看日报](https://498600589-byte.github.io/mold-design-agent/#reports) · [历日增减表](项目日报/README.md) · [逐件差异](案例/成型钢对照.md) · [逐帧 CSV](docs/逐帧对照.csv) · [统计底表](项目日报/每日统计.json)''')
    files[pages]=rewrite(pages.read_text('utf8'),'project-day',f'''<section class="wrap" id="reports" aria-label="开模学习进展">
<div class="dayRoll"><b>每日复盘</b><div id="dayStrip">{''.join(strip)}</div><button type="button" id="rollPause" hidden>暂停滚动</button></div>{shift_html}
<picture class="dailyChart"><source media="(max-width:680px)" srcset="daily-mobile.svg"><img src="daily.svg" width="100%" alt="最近七天的仓库文档和六项学习覆盖，以及当日复盘。"></picture>
<div class="dayFeed"><h2>每天学到什么</h2>
<p>按北京时间汇总，最新一份在最上方。括号里是相对上一份日结的变化。同族改版不重复计数，六项学习记录与正式盲测分开。</p>
{''.join(feed)}</div>
<div class="studyLinks"><a class="link" href="../项目日报/README.md" data-path="项目日报/README.md">历次日报与盲测 ↗</a><a class="link" href="#learning">查看六项学习图 ↓</a><a class="link" href="https://github.com/498600589-byte/mold-design-agent/archive/refs/heads/main.zip">下载项目 ↓</a></div>
<p><b>51 件复盘</b>　<a class="link" href="frames.html">打开逐帧对照</a>，按产品名称选件，点「下一帧」看我方动作。切到「双方单退」对照几何试退。原模只提供合模模型，未提供真实动作记录。</p>
<div class="studyLinks"><a class="link" href="逐帧对照.csv" download>下载 458 帧对照表 ↓</a><a class="link" href="双方单退对照.csv" download>下载 204 组单退表 ↓</a></div>
</section>''')
    return files
if __name__=='__main__':
    parser=argparse.ArgumentParser()
    parser.add_argument('--日期',help='从同日已核对的公开日报写入快照，格式 YYYY-MM-DD')
    args=parser.parse_args()
    data=json.loads(history.read_text('utf8'))
    if args.日期:
        row=snapshot(args.日期,data)
        old=data['日报']
        if old and old[-1]['日期']>args.日期:
            raise ValueError('不能用新口径倒填历史')
        if old and old[-1]['日期']==args.日期:
            if old[-1]!=row:raise ValueError('同日报表已封存，改数需要更正说明')
        else:old.append(row)
    outputs=build(data)
    if args.日期:
        outputs[history]=json.dumps(data,ensure_ascii=False,indent=2)+'\n'
    for path,content in outputs.items():
        if not path.exists() or path.read_text('utf8')!=content:
            path.parent.mkdir(parents=True,exist_ok=True)
            path.write_text(content,'utf8')
    print('日结截止',data['日报'][-1]['日期'],'共',len(data['日报']),'份日结')
