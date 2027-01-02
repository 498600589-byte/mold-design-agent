"""局部矩形窗的精确有理数复算。单位 mm 与 mm³。仅需 Python 3 标准库。"""
from fractions import Fraction as F

THICK = F("2.4")
WIDTH = F(6)
STROKE = F(3)
RISE = F("0.6")
MARGIN = F("0.4")  # 仅为本题假设


def interval(a, b, c, d):
    return max(0, min(b, d) - max(a, c))


def penetration(bottom, retreat, rise):
    """固定侧芯所在坐标系。塑件移动 rise，成型头径向抽出 retreat。"""
    assert 0 <= bottom < 7 and retreat >= 0
    # x=0 取窗内壁。头部宽度与窗宽相同，座在外侧。
    depth = interval(0, THICK, retreat, THICK + retreat)
    z = (interval(bottom, 7, rise, bottom + rise)
         + interval(bottom, 7, 7 + rise, 10 + rise))
    return WIDTH * depth * z


def run():
    # 下钢相对塑件下拉，等效于塑件相对下钢上升。
    assert penetration(0, 0, F(".4")) == 0
    assert penetration(2, 0, F(".4")) == F("5.76")
    assert penetration(2, 0, -F(".4")) == F("5.76")
    assert penetration(2, F("1.8"), F(".4")) == F("1.44")
    assert penetration(2, THICK, F(".4")) == 0
    assert 0 <= THICK + MARGIN <= STROKE
    # 位移按 t 线性增加。0<=t<=壁厚/行程时为开口向下的抛物线；
    # 之后 x 区间分离。检查解析极值，不能只看两个端点。
    assert THICK < STROKE and 0 < RISE <= 2
    peak_t = THICK / (2 * STROKE)
    sync = lambda t: penetration(2, STROKE * t, RISE * t)
    peak = sync(peak_t)
    assert sync(0) == sync(1) == 0
    assert peak_t == F(".4") and peak == F("1.728")
    assert peak == WIDTH * RISE * THICK**2 / (4 * STROKE)
    # 分段退让的解析判据：第一段无轴向相对位移，第二段径向区间已分离。
    assert penetration(2, 0, 0) == 0 and STROKE > THICK
    # 增厚后，旧行程虽无正交体，却不再满足自拟余量。
    assert F("2.8") < STROKE < F("2.8") + MARGIN
    print("通底向下 0；保留下沿、轴向相对移 0.4 时 5.76 mm³")
    print("退 1.8 后相对升 0.4 时 1.44 mm³")
    print(f"同步移动峰值 {float(peak):.3f} mm³，位于 {float(peak_t):.0%}")
    print("先侧退 3 再相对升 0.6，局部全段 0 mm³。设计余量只用于本题。")


if __name__ == "__main__":
    run()
