"""独立核对已交付的读数，不能替代三维复测。使用标准库，默认读取同目录的表。"""
from pathlib import Path
import csv
import json
import sys
from collections import Counter

def check(ok,reason):
    if not ok:
        raise ValueError(reason)

def audit(path):
    with path.open(encoding='utf-8-sig',newline='') as stream:
        rows=list(csv.DictReader(stream))
    expected={f'MC{i:03}' for i in range(1,203)}-{'MC007','MC121'}
    check(len(rows)==200 and {r['编号'] for r in rows}==expected,'样本清单不一致')
    for k in ('来源键','产品文件','产品指纹','原目录'):
        check(len({r[k] for r in rows if r[k]})==200,k+'缺失或重复')
    axes={a:Counter() for a in 'XYZ'}
    totals=Counter()
    extra=[]
    for r in rows:
        num=r['编号']
        diff=0
        for a in 'XYZ':
            flags=[]
            for n in (9,16):
                tag=f'{a}_{n}_'
                nhit,nblock,nerr=[int(r[tag+k]) for k in ('命中产品','受挡线数','边界或异常')]
                check(int(r[tag+'总线数'])==n*n and 0<=nblock<=nhit<=n*n-nerr<=n*n,num+' 计数越界 '+tag)
                sample=r[tag+'代表截线']
                check(bool(sample)==bool(nblock),num+' 截线缺失或多出 '+tag)
                if sample:
                    item=json.loads(sample)
                    hits=item['轴向交点毫米']
                    check(set(item['固定坐标毫米'])==set('XYZ')-{a} and sorted(hits)==hits and
                          len(hits)>=4 and len(hits)%2==0 and
                          item['两段材料之间的区间毫米'] in [hits[j:j+2] for j in range(1,len(hits)-1,2)],
                          num+' 截线顺序错误 '+tag)
                totals.update({'总线数':n*n,'命中':nhit,'受挡':nblock,'异常':nerr,'无覆盖':int(nhit==0)})
                flags.append(nblock>0)
            axes[a][tuple(flags)]+=1
            diff+=int(flags[0]!=flags[1])
        totals['分歧件']+=diff>0
        totals['分歧方向']+=diff
        holes=json.loads(r['横孔截面证据'] or '[]')
        check(int(r['横孔证据数'])==len(holes) and
              0<=int(r['横孔_边界或异常'])<=int(r['横孔_截线数'])-len(holes)<=int(r['横孔_候选面数']),num+' 孔心计数异常')
        for h in holes:
            _,_,z,radius=h['轴上点和半径毫米']
            u,b,c,v=h['局部四交点毫米']
            check(u<b<c<v and max(abs(z-radius-b),abs(z+radius-c))<1.1e-5,num+' 孔心数据异常')
        totals['有孔证据件']+=bool(holes)
        totals['孔截面']+=len(holes)
        totals['补切次数']+=int(r['横孔_截线数'])
        totals['补切异常']+=int(r['横孔_边界或异常'])
        if holes and not any(flags):
            extra.append(num)
    states=[(True,True),(True,False),(False,True),(False,False)]
    matrix=[[axes[a][f] for f in states] for a in 'XYZ']
    check(matrix==[[177,0,16,7],[173,0,19,8],[108,2,31,59]],'分轴结果变化')
    check(totals==Counter({'总线数':202200,'命中':145711,'受挡':49048,'异常':1426,'无覆盖':3,
        '分歧件':56,'分歧方向':68,'有孔证据件':74,'孔截面':160,'补切次数':896,'补切异常':592}),'合计变化')
    check(sorted(extra)==['MC082','MC147','MC165'],'补测增量变化')
    print('200 件，按两组都检出、仅九格、仅十六格、两组均未检出的顺序')
    for a,v in zip('XYZ',matrix):
        print(a,*v)
    print(dict(totals))
    print('竖向补测新增',*extra,'。表格检查通过，未重新计算三维。')

if __name__=='__main__':
    audit(Path(sys.argv[1]) if len(sys.argv)>1 else Path(__file__).with_name('两百件核查表.csv'))
