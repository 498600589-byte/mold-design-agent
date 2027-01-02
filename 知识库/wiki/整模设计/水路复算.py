"""环形盖水路的独立教学计算。只读程序内的题设，只输出核算结果。"""
from math import hypot, isclose

def clearances(y, pin_y=30):
    """两轴的公垂线落在两个有限孔段内，且工具与螺钉在同一侧面重合高度。"""
    return abs(y - pin_y) - 4 - 2, abs(y - 54) - 13 - 5

def heat(period, mass_rate, heat_per_shot=7200, cp=4180, max_rise=2):
    if min(period, mass_rate, heat_per_shot, cp, max_rise) <= 0:
        raise ValueError("所有热量和工况参数必须大于零")
    required = heat_per_shot / period
    limit = mass_rate * cp * max_rise
    return required, limit, required / (mass_rate * cp)

def main():
    assert hypot(40, 30) == 50
    for y, expected in [(35, (-1, 1)), (40, (4, -4)), (18, (6, 18))]:
        pin, fitting = clearances(y)
        assert (pin, fitting) == expected
        print(f"Y={y} mm  针孔净距 {pin:+} mm  工具净距 {fitting:+} mm")
    # 只变更针孔位置，先前的正间隔将降为相切。
    assert clearances(18, pin_y=24)[0] == 0
    for period, flow, target in [(24, 0.030, -49.2), (24, 0.040, 34.4), (18, 0.040, -65.6)]:
        need, limit, rise = heat(period, flow)
        assert isclose(limit - need, target, abs_tol=1e-8)
        assert isclose(flow * 4180 * rise * period, 7200)
        print(f"{period} s  {flow:.3f} kg/s  需求 {need:.1f} W  温升限值对应 {limit:.1f} W  所需温升 {rise:.2f} K")

if __name__ == "__main__":
    main()
