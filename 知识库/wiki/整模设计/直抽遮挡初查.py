"""输入一个毫米制 STEP，仅查指定产品自身在三个原始坐标轴下的直抽遮挡线索。"""
from pathlib import Path
import argparse
import json
from OCP.IntCurvesFace import IntCurvesFace_ShapeIntersector
from OCP.BRepClass3d import BRepClass3d_SolidClassifier
from OCP.TopAbs import TopAbs_IN, TopAbs_OUT
from OCP.gp import gp_Lin, gp_Pnt, gp_Dir
from 复核MoldCAD import bounds,load_solid

TOL=1e-7

def inspect_axis(s,k,n):
    a,b=[i for i in range(3) if i!=k]
    box=bounds(s)
    vec=[0.,0.,0.]
    vec[k]=1.
    beam=IntCurvesFace_ShapeIntersector()
    beam.Load(s,TOL)
    classify=BRepClass3d_SolidClassifier(s)
    def point(v):
        xyz[k]=v
        return gp_Pnt(*xyz)
    tally={'总线数':n*n,'命中产品':0,'受挡线数':0,'边界或异常':0,'复核截线':None}
    longest=0.
    for i in range(n):
        for j in range(n):
            xyz=[0.,0.,0.]
            for axis,index in ((a,i),(b,j)):
                xyz[axis]=box[axis]+(box[axis+3]-box[axis])*(index+.5)/n
            ray=gp_Lin(point(0.),gp_Dir(*vec))
            beam.Perform(ray,box[k]-1,box[k+3]+1)
            if not beam.IsDone():
                tally['边界或异常']+=1
                continue
            if beam.NbPnt()==0:
                continue
            hits=sorted(beam.WParameter(z) for z in range(1,beam.NbPnt()+1))
            if len(hits)%2 or any(y-x<100*TOL for x,y in zip(hits,hits[1:])) or any(
                beam.State(z)!=TopAbs_IN for z in range(1,beam.NbPnt()+1)):
                tally['边界或异常']+=1
                continue
            if len(hits)==2:
                tally['命中产品']+=1
                continue
            states=[]
            for x,y in zip(hits,hits[1:]):
                classify.Perform(point((x+y)/2),TOL)
                states.append(classify.State())
            if any(v!=(TopAbs_IN if m%2==0 else TopAbs_OUT) for m,v in enumerate(states)):
                tally['边界或异常']+=1
                continue
            tally['命中产品']+=1
            tally['受挡线数']+=1
            for m in range(1,len(hits)-1,2):
                gap=hits[m+1]-hits[m]
                if gap>longest:
                    longest=gap
                    tally['复核截线']={
                        '固定坐标毫米':{'XYZ'[x]:round(xyz[x],7) for x in (a,b)},
                        '轴向交点毫米':[round(t,7) for t in hits],
                        '两段材料之间的区间毫米':[round(t,7) for t in hits[m:m+2]]}
    return tally

def measure(data,n=16):
    if not 2<=n<=80:
        raise ValueError('每边取样数须在 2 至 80 之间')
    s=load_solid(data,'指定塑件')
    return {axis:inspect_axis(s,k,n) for k,axis in enumerate('XYZ')}

if __name__=='__main__':
    parser=argparse.ArgumentParser(description=__doc__)
    parser.add_argument('product',type=Path)
    parser.add_argument('--grid',type=int,default=16)
    opts=parser.parse_args()
    print(json.dumps(measure(opts.product.read_bytes(),opts.grid),ensure_ascii=False,indent=2))
