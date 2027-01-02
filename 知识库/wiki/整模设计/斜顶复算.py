"""公开教学算例。长度单位 mm，角度单位为度。仅验证局部刚性二维截面。"""
from math import atan, degrees, radians, tan, isclose


def shift(s, angle):
    return s * tan(radians(angle))


def overlap(left, right):
    return max(0.0, min(left[1], right[1]) - max(left[0], right[0]))


def section(s, product_z, angle):
    """扣唇和邻筋跟随产品，钢头轴向随顶针板，均在产品坐标下量交叠长度。"""
    x, z = shift(s, angle), s - product_z
    head_x, head_z = (x, x + 4), (1 + z, 3 + z)
    lip = overlap(head_x, (0, 2.4)), overlap(head_z, (0, 1))
    rib = overlap(head_x, (7.2, 8.2)), overlap(head_z, (0, 3))
    return lip, rib


def feasible(angle, first=18, last=20, error=0):
    if not (0 < first <= last and error >= 0 and 0 < angle-error <= angle+error < 90):
        raise ValueError("核对顶程和角度范围")
    # 对正锐角，横移随角度及行程单调增大，两个极值覆盖给定连续区间。
    return shift(first, angle-error) >= 2.5 and shift(last, angle+error) <= 3.0


def check(ok):
    if not ok:
        raise AssertionError("请复查题设或计算")


def main():
    low, high = degrees(atan(2.5/18)), degrees(atan(3.0/20))
    print(f"名义角度边界（约） {low:.6f}° 到 {high:.6f}°")
    for a in (7.5, 10, 8.25):
        print(f"{a:5.2f}°   最短顶程横移 {shift(18,a):.6f}   最长顶程横移 {shift(20,a):.6f}   符合两限 {feasible(a)}")
    check(feasible(7.5, first=20) and not feasible(7.5))
    check(not feasible(10) and feasible(8.25, error=.1))
    check(not feasible(8.25, first=17) and not feasible(8.25, last=21))
    # 同步顶升期间，扣唇可与钢头贴面。取件开始后再抬塑件 0.25。
    check(section(18,18,7.5)[0][1] == 0)
    check(all(v>0 for v in section(18,18.25,7.5)[0]))
    check(section(18,18.25,8.25)[0][0] == 0)
    rib_hit = 3.2 / tan(radians(10))
    check(18 < rib_hit < 20 and all(v>0 for v in section(20,20,10)[1]))
    print(f"10° 首次接触邻筋的顶程 {rib_hit:.6f}")
    print(f"8.25° ±0.10° 两侧余量 {shift(18,8.15)-2.5:.6f} 和 {3.0-shift(20,8.35):.6f}")
    # 产品在顶程 18 停住未被取走。扣唇与钢头沿 Z 的区间交叠需 15<s<18。
    upper = min(18, 2.4/tan(radians(8.25)))
    check(15 < upper < 18)
    dx,dz = section(16,18,8.25)[0]
    check(isclose(dx, 2.4-shift(16,8.25)) and isclose(dz,1))
    check(section(18,18,8.25)[0][1] == 0 and section(0,18,8.25)[0][1] == 0)
    print(f"提前退板撞扣的开区间 15 < s < {upper:.6f}，s = 16 时横向重叠 {dx:.6f}，轴向重叠 {dz:.6f}")
    # 正确时序，顶程 18 停住，产品先单独向上多走 3.5。回板途中头最高 21，唇最低 21.5。
    check(18+3 < 18+3.5)
    print("两种错误、修正版、停位变化、提前退板与避让顺序复算通过。只限所列截面。")


if __name__ == "__main__":
    main()
