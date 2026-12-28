"""针对轴线平行 XY 平面的圆柱面，沿 Z 轴过局部轴心补切。只报告经实体分类的局部空段。"""
import argparse
import json
from pathlib import Path
from OCP.BRepAdaptor import BRepAdaptor_Surface
from OCP.BRepClass3d import BRepClass3d_SolidClassifier
from OCP.GeomAbs import GeomAbs_Cylinder
from OCP.IntCurvesFace import IntCurvesFace_ShapeIntersector
from OCP.TopAbs import TopAbs_FACE,TopAbs_OUT,TopAbs_IN
from OCP.TopExp import TopExp_Explorer
from OCP.TopoDS import TopoDS
from OCP.gp import gp_Dir,gp_Pnt,gp_Lin
from 复核MoldCAD import load_solid,bounds

def probe(data):
    shape=load_solid(data,'指定塑件')
    box=bounds(shape)
    beam=IntCurvesFace_ShapeIntersector()
    beam.Load(shape,1e-7)
    cl=BRepClass3d_SolidClassifier(shape)
    result={'候选面数':0,'截线数':0,'边界或异常':0,'确认的横孔截面':[]}
    enum=TopExp_Explorer(shape,TopAbs_FACE)
    seen=set()
    while enum.More():
        surf=BRepAdaptor_Surface(TopoDS.Face_s(enum.Current()))
        enum.Next()
        if surf.GetType()!=GeomAbs_Cylinder:
            continue
        cylinder=surf.Cylinder()
        axis=cylinder.Axis().Direction()
        if abs(axis.Z())>1e-8:
            continue
        result['候选面数']+=1
        x0,y0,z=cylinder.Location().Coord()
        r=cylinder.Radius()
        d=(surf.FirstVParameter()+surf.LastVParameter())/2
        x,y,z=x0+d*axis.X(),y0+d*axis.Y(),z+d*axis.Z()
        key=tuple(round(v,7) for v in [x,y,z,r])
        if key in seen:
            continue
        seen.add(key)
        result['截线数']+=1
        beam.Perform(gp_Lin(gp_Pnt(x,y,0),gp_Dir(0,0,1)),box[2]-1,box[5]+1)
        if not beam.IsDone():
            result['边界或异常']+=1
            continue
        hits=sorted((beam.WParameter(i),i) for i in range(1,beam.NbPnt()+1))
        if (len(hits)%2 or any(beam.State(i)!=TopAbs_IN for _,i in hits)
                or any(b[0]-a[0]<1e-5 for a,b in zip(hits,hits[1:]))):
            result['边界或异常']+=1
            continue
        zs=[v for v,i in hits]
        # 只收同一圆柱几何两侧孔壁、中心为空、相邻两段均属于产品的截面。
        for i in range(1,len(zs)-2,2):
            if max(abs(zs[i]-z+r),abs(zs[i+1]-z-r))>1e-5:
                continue
            ok=True
            for _,j in hits[i:i+2]:
                wall=BRepAdaptor_Surface(beam.Face(j))
                if wall.GetType()!=GeomAbs_Cylinder:
                    ok=False
                    break
                other=wall.Cylinder()
                if (abs(other.Radius()-r)>1e-5 or abs(other.Axis().Direction().Dot(axis))<1-1e-9
                        or gp_Lin(other.Axis()).Distance(gp_Pnt(x,y,z))>1e-5):
                    ok=False
                    break
            for j,expected in [(i-1,TopAbs_IN),(i,TopAbs_OUT),(i+1,TopAbs_IN)]:
                cl.Perform(gp_Pnt(x,y,(zs[j]+zs[j+1])/2),1e-7)
                ok=ok and cl.State()==expected
            if ok:
                result['确认的横孔截面'].append({'轴上点和半径毫米':key,
                    '轴向':[round(a,7) for a in axis.Coord()],
                    '局部四交点毫米':[round(v,7) for v in zs[i-1:i+3]]})
    return result

if __name__=='__main__':
    p=argparse.ArgumentParser(description=__doc__)
    p.add_argument('产品',type=Path)
    print(json.dumps(probe(p.parse_args().产品.read_bytes()),ensure_ascii=False,indent=2))
