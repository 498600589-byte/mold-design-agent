"""复算侧窗、斜顶和水路的教学判断。用不同条件找出原方案的失效边界。"""
from math import pi, tan, radians, isclose
from pathlib import Path
import runpy

if not __debug__:
    raise SystemExit('请关闭 Python 优化选项，保留断言。')
root = Path(__file__).resolve().parent
def lesson(name):
    return runpy.run_path(str(root/(name+'复算.py')))

def main():
    win, lift, cool = [lesson(n) for n in ('侧窗','斜顶','水路')]
    for obj in (win,lift,cool):
        obj.get('run',obj.get('main'))()
    # 独立枚举两个矩形沿轴向的交集。同一侧窗比较更换下沿、时序。
    hit=win['penetration']
    for h in (-.4,.3,.5):
        for d in (0.,1.3,2.7,3.):
            for sill in (0.,1.,2.):
                # 非负上移时只有下沿会进窗，下移时只有顶部会进窗
                dz=min(h,sill) if h>=0 else -h
                assert isclose(hit(sill,d,h),6*max(0,2.4-d)*dz,abs_tol=1e-12)
    # 每次固定一个方案，改变一个参数。同步移动以等步长扫描对照解析结果。
    sample=[float(hit(2,3*t/1000,.6*t/1000)) for t in range(1001)]
    assert sample.index(max(sample))==400 and isclose(max(sample),1.728)
    for deg in (7.5,8.25,10.):
        for s0,s1 in ((18,20),(17,20),(18,21)):
            a=radians(deg)
            for j in range(101):
                s=s0+(s1-s0)*j/100
                valid=2.5<=s*tan(a)<=3
                assert valid==lift['feasible'](deg,s,s)
            assert lift['feasible'](deg,s0,s1)==all(2.5<=s*tan(a)<=3 for s in (s0,s1))
    # 只改提离量，停在 18；回板 s=16。若先提 3.5，扣唇与头部轴向分离。
    for extra in (0,.5,3.5):
        hits=[s/1000 for s in range(18001)
              if min(lift['section'](s/1000,18+extra,8.25)[0])>0]
        if extra==0:
            assert hits[0]==15.001 and hits[-1]==16.552
        if extra==3.5:
            assert not hits
    # 受力孔中心从 90° 移到 45°，保持等截面圆心线模型，仅比较角位置
    def gap(angles,angle):
        return min(abs((x-angle+180)%360-180) for x in angles)
    assert gap([90,270],90)==0 and gap([90,270],45)==45
    assert [round(pi*50/n,1) for n in (1,1,2)]==[157.1,157.1,78.5]
    # 孔中心区间求交与轴距公式对照，热量按每周期的质量独立复算
    for y in range(8,61):
        pin,tool=cool['clearances'](y)
        assert (pin<0)==(max(y-4,28)<min(y+4,32))
        assert (tool<0)==(max(y-13,49)<min(y+13,59))
    for dt in (18,20,21,22,24,28):
        power,limit,rise=cool['heat'](dt,.04)
        assert (power<=limit)==(.04*dt*4180*2>=7200)==(rise<=2)
    print('复核通过。更改产品、布局、运动关系或热负荷后，应重新计算。仅限教学简化模型。')

if __name__=='__main__':
    main()
