"""只针对 MC002 的坐标和分件，在内存平移计算。无设备命令。"""
import argparse
from pathlib import Path
import hashlib
import json
from OCP.gp import gp_Vec,gp_Trsf
from OCP.BRepBuilderAPI import BRepBuilderAPI_Transform
from OCP.BRepAlgoAPI import BRepAlgoAPI_Common
from OCP.BRepAdaptor import BRepAdaptor_Surface
from OCP.GeomAbs import GeomAbs_Cylinder
from OCP.TopAbs import TopAbs_FACE
from OCP.TopExp import TopExp_Explorer
from OCP.TopoDS import TopoDS
from 复核MoldCAD import load_solid,manifest,boolean,volume

def move(shape,x,z):
    tr=gp_Trsf()
    tr.SetTranslation(gp_Vec(x,0,z))
    return BRepBuilderAPI_Transform(shape,tr,True).Shape()

def holes(s):
    ex=TopExp_Explorer(s,TopAbs_FACE)
    result=[]
    while ex.More():
        surf=BRepAdaptor_Surface(TopoDS.Face_s(ex.Current()))
        if surf.GetType()==GeomAbs_Cylinder:
            c=surf.Cylinder()
            if abs(c.Axis().Direction().X())>1-1e-7:
                result.append([c.Location().Y(),c.Location().Z(),c.Radius()])
        ex.Next()
    return result

def check(folder):
    data=(folder/'metadata.txt').read_bytes()
    if hashlib.sha256(data).hexdigest()!='68e04fe5c843500b240b7afe7607738c1ab6c523f43ddc37afc5feff4cdda985':
        raise ValueError('需要固定版本的第二号样本')
    parts,_=manifest(data)
    shapes={k:load_solid((folder/(v+'.step')).read_bytes(),k) for k,v in parts.items()}
    for name in ['model','part01','part02']:
        print(name,'平行于横轴的圆柱面，轴心 Y、Z 和半径，毫米',holes(shapes[name]))
    print('辅助件、X 位移、Z 位移、与其余各件的交叠体积（立方毫米）')
    for name in ('part01','part02'):
        for x,z in [(0,0),(0,.5),(0,-.5),(.5,0),(20,0),(40,0),(60,0),(76.2,0),(76.21,0),(96.21,0)]:
            s=move(shapes[name],x,z)
            result={k:round(volume(boolean(BRepAlgoAPI_Common,s,b)),8) for k,b in shapes.items() if k!=name}
            print(name,x,z,json.dumps(result))

if __name__=='__main__':
    parser=argparse.ArgumentParser(description=__doc__)
    parser.add_argument('文件夹',type=Path)
    check(parser.parse_args().文件夹)
