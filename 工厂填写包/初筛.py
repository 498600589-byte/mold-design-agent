"""离线接单初筛，仅读取本地 CSV，向标准输出打印 Markdown。Python 3.9+。"""
import argparse
import csv
import re
import sys
from collections import Counter
from datetime import date
from decimal import Decimal
from pathlib import Path

# 固定列名及量纲。不能只修改表头，把质量流量解释为体积流量。
HEADERS = {
    "01-工厂": "厂号,依据编号,版次,生效日,截至日,核实岗位,厂名,使用范围,生产地点",
    "02-设备注射单元": "厂号,依据编号,版次,生效日,截至日,核实岗位,机号,注射单元,螺杆直径_mm,状态,料号,安装方向,左净距_mm,右净距_mm,前净距_mm,后净距_mm,最小模厚_mm,最大模厚_mm,开模行程_mm,模板最大间距_mm,顶出行程_mm,可用锁模_kN,最小计量,最大计量,射量单位,同点可用压力_MPa,同点可用流量,流量单位,工况曲线编号",
    "03-标准模架与标准件": "厂号,依据编号,版次,生效日,截至日,核实岗位,类别,件号,规格,准用状态,接口图号",
    "04-厂规与例外": "厂号,依据编号,版次,生效日,截至日,核实岗位,规则代号,约束类型,要求值,单位,适用范围,例外状态,例外单号,例外订单,例外截至日",
    "05-研发订单": "厂号,依据编号,版次,生效日,截至日,核实岗位,订单号,产品代号,产品图版,料号,穴数,安装方向,模架件号,标准件号,左占用_mm,右占用_mm,前占用_mm,后占用_mm,闭模厚度_mm,所需开模_mm,所需顶出_mm,所需锁模_kN,每模所需计量,射量单位,同点所需压力_MPa,同点所需流量,流量单位,工况依据,功能与外观,年需求_件,交样日",
    "06-试模与修模记录": "厂号,记录号,订单号,订单版次,机号,注射单元,螺杆直径_mm,日期,轮次,模号与版次,料批,穴号,模次,周期_s,实测件重_g,实测曲线编号,缺陷与位置,修模单号,改动及影响面,复验记录,状态,责任岗位"
}
SIDES = "左右前后"
UNKNOWN = {"", "-", "—", "未知", "待核", "待补", "未测", "无数据", "待确认", "N/A", "?"}
NUMBER_PATTERN = re.compile(r"[0-9]{1,15}(?:\.[0-9]{1,10})?")


def parse_day(value):
    """固定日期格式，避免不同 Python 版本接受不同的紧凑日期或周日期。"""
    if not re.fullmatch(r"[0-9]{4}-[0-9]{2}-[0-9]{2}", value):
        raise ValueError("日期请按 YYYY-MM-DD 填写")
    return date.fromisoformat(value)


def read_rows(folder, factory):
    """在关联、选单、计算之前，先按厂号分区。"""
    groups = []
    for name, header in HEADERS.items():
        path = folder / (name + ".csv")
        if not path.is_file():
            raise ValueError(f"缺少 {name}.csv。请从空表原样复制。")
        with path.open(encoding="utf-8-sig", newline="") as stream:
            rows = csv.DictReader(stream, strict=True)
            if rows.fieldnames != header.split(","):
                raise ValueError(f"{name}.csv 表头或单位不符，请对照空表的列名和顺序。")
            selected = []
            for row in rows:
                if None in row or None in row.values():
                    raise ValueError(f"{name}.csv 第 {rows.line_num} 行列数不对。含逗号的字段须用双引号包围。")
                row = {k: v.strip() for k, v in row.items()}
                if not any(row.values()):
                    continue
                if row["厂号"].upper() in UNKNOWN:
                    raise ValueError(f"{name}.csv 第 {rows.line_num} 行缺厂号，不能确定归属。")
                if row["厂号"] == factory:
                    if any(re.search(r"[\r\n<>\[\]]", cell) for cell in row.values()):
                        raise ValueError(f"{name}.csv 第 {rows.line_num} 行请填单行纯文本，不含尖括号或方括号。")
                    selected.append(row)
            groups.append(selected)
    return groups


def one(rows, name):
    if len(rows) != 1:
        raise ValueError(f"{name}应有一条，实际 {len(rows)} 条。请核对厂号、订单号、件号或清理重复版次。")
    return rows[0]


def require(row, names, issues):
    for key in names.split():
        if row[key].upper() in UNKNOWN:
            issues.append(f"缺少{key}")


def valid_record(row, when, issues):
    require(row, "依据编号 版次 核实岗位", issues)
    try:
        start, end = parse_day(row["生效日"]), parse_day(row["截至日"])
        if not (start <= when <= end):
            issues.append("依据未生效、已过期或日期颠倒")
    except ValueError:
        issues.append("生效日或截至日无效，按 YYYY-MM-DD 填写")


def num(row, key, issues, *, zero=False, integer=False):
    s = row[key]
    if s.upper() in UNKNOWN:
        issues.append(f"缺少{key}")
    elif not NUMBER_PATTERN.fullmatch(s):
        issues.append(f"{key}须为非负十进制数，不带单位、千位符或公式")
    else:
        n = Decimal(s)
        if not zero and n == 0:
            issues.append(f"{key}须大于 0")
        elif integer and n != n.to_integral_value():
            issues.append(f"{key}须为正整数")
        else:
            return n
    return None


def units(row, issues):
    for key, wanted in [("射量单位", "cm³"), ("流量单位", "cm³/s")]:
        if row[key] != wanted:
            actual = row[key] or "未填"
            issues.append(f"{key}为 {actual}，需 {wanted}。不换算质量与体积")


def ref(row):
    return row["依据编号"] + " / " + row["版次"]


def record_key(record, fields):
    # 编号按文本保留前导零，螺杆直径按数值去重，例如 40 和 40.0。
    return tuple(
        Decimal(record[key])
        if key == "螺杆直径_mm" and NUMBER_PATTERN.fullmatch(record[key])
        else record[key]
        for key in fields
    )


def compare(machine, order, minimum, when, *, thickness_only=False):
    missing, rejected, summary = [], [], []
    valid_record(machine, when, missing)
    require(machine, "机号 注射单元 状态 料号 安装方向 工况曲线编号", missing)
    num(machine, "螺杆直径_mm", missing)
    if machine["状态"] != "在用":
        missing.append("未确认在用配置")
    for key in ["料号", "安装方向"]:
        if machine[key] != order[key]:
            missing.append(f"{key}未与订单对应，需该工况下的可用能力")
    # 机档或适用配置失效时不拿模厚作硬判断。计量、流量的单位另核。
    machine_ready = not missing
    units(machine, missing)
    if not machine_ready:
        return missing, rejected, summary
    thickness_only = thickness_only or bool(missing)

    def limit(title, available, need, unit):
        if available is None:
            return
        gap = available - need
        summary.append(f"| {title} | {available} | {need} | {unit} |")
        if gap < 0:
            rejected.append(f"{title}不足 {abs(gap)} {unit}（可用 {available}，需 {need}）")

    def get(key, zero=False):
        return num(machine, key, missing, zero=zero)

    if not thickness_only:
        for side in SIDES:
            limit(side+"侧净距", get(side+"净距_mm"), Decimal(order[side+"占用_mm"])+minimum, "mm")
    low, high = get("最小模厚_mm", True), get("最大模厚_mm")
    h = Decimal(order["闭模厚度_mm"])
    if low is not None and high is not None:
        if low > high:
            missing.append("模厚上下限颠倒")
        else:
            summary.append(f"| 容模范围 | {low}～{high} | {h} | mm |")
            if not low <= h <= high:
                delta = h-high if h > high else low-h
                rejected.append(f"闭模厚度 {h} mm 超出 {low}～{high} mm，差 {delta} mm")
    if thickness_only:
        return missing, rejected, summary
    stroke = Decimal(order["所需开模_mm"])
    limit("开模行程", get("开模行程_mm"), stroke, "mm")
    limit("模板最大间距", get("模板最大间距_mm"), h+stroke, "mm")
    limit("顶出行程", get("顶出行程_mm", True), Decimal(order["所需顶出_mm"]), "mm")
    limit("可用锁模力", get("可用锁模_kN"), Decimal(order["所需锁模_kN"]), "kN")
    low, high = get("最小计量", True), get("最大计量")
    shot = Decimal(order["每模所需计量"])
    if low is not None and high is not None:
        if low > high:
            missing.append("计量上下限颠倒")
        else:
            summary.append(f"| 计量范围 | {low}～{high} | {shot} | cm³ |")
            if not low <= shot <= high:
                rejected.append(f"每模计量 {shot} cm³ 超出 {low}～{high} cm³")
    limit("同点压力", get("同点可用压力_MPa"), Decimal(order["同点所需压力_MPa"]), "MPa")
    limit("同点流量", get("同点可用流量"), Decimal(order["同点所需流量"]), "cm³/s")
    return missing, rejected, summary


def review(folder, factory, order_id, when):
    plants, devices, parts, policies, orders, history = read_rows(folder, factory)
    plant = one(plants, "工厂档案")
    order = one([r for r in orders if r["订单号"] == order_id], "该厂指定订单")
    policy = one([r for r in policies if r["规则代号"] == "单边净余量"], "单边净余量规则")
    if not devices:
        raise ValueError("该厂没有设备注射单元。不得借用其他厂的机台。")
    for label, records, fields in [
        ("设备", devices, ["机号", "注射单元", "螺杆直径_mm"]),
        ("标准库", parts, ["类别", "件号"]), ("试修记录", history, ["记录号"])
    ]:
        keys = [record_key(r, fields) for r in records]
        if len(set(keys)) != len(keys):
            raise ValueError(label+"存在重复主键，请先确定唯一有效记录。")
    gaps, veto, notes = [], [], []
    thickness_ready = True
    for label, row, cols in [
        ("工厂", plant, "厂名 使用范围 生产地点"),
        ("订单", order, "订单号 产品代号 产品图版 料号 安装方向 模架件号 标准件号 工况依据 功能与外观"),
        ("厂规", policy, "规则代号 约束类型 适用范围 例外状态")
    ]:
        local = []
        valid_record(row, when, local)
        require(row, cols, local)
        if label in ("工厂", "订单") and local:
            thickness_ready = False
        gaps.extend(label+" · "+s for s in local)
    if (policy["约束类型"],policy["单位"],policy["适用范围"]) != ("硬约束","mm","全厂"):
        gaps.append("厂规需有本厂全厂适用的单边净余量硬约束，单位 mm")
    minimum = num(policy, "要求值", gaps, zero=True)
    if policy["例外状态"] != "无" or any(policy[k] for k in ("例外单号","例外订单","例外截至日")):
        gaps.append("例外须人工核对授权、范围与有效期，脚本不自动豁免")
    if len(policies) != 1:
        gaps.append("发现其他厂规，请人工复核其适用范围和约束")
    units(order, gaps)
    num(order, "穴数", gaps, integer=True)
    for side in SIDES:
        num(order, side+"占用_mm", gaps, zero=True)
    if num(order, "闭模厚度_mm", gaps) is None:
        thickness_ready = False
    for k in ("所需开模_mm","所需顶出_mm","所需锁模_kN","每模所需计量","同点所需压力_MPa","同点所需流量"):
        num(order, k, gaps, zero=k=="所需顶出_mm")
    if order["年需求_件"]:
        num(order, "年需求_件", gaps, integer=True)
    if order["交样日"]:
        try:
            parse_day(order["交样日"])
        except ValueError:
            gaps.append("交样日格式无效")
    for kind, column in [("模架","模架件号"), ("标准件","标准件号")]:
        code = order[column]
        found = [r for r in parts if r["类别"] == kind and r["件号"] == code]
        if not found:
            gaps.append(f"本厂未登记{kind} {code}")
            continue
        part, errors = found[0], []
        valid_record(part, when, errors)
        require(part, "规格 准用状态 接口图号", errors)
        notes.append(f"{kind} {code}，接口 {part['接口图号']}，依据 {ref(part)}")
        if errors:
            gaps.extend(kind+" · "+s for s in errors)
        elif part["准用状态"] == "禁用":
            veto.append(f"本厂明确禁用{kind} {code}")
        elif part["准用状态"] != "准用":
            gaps.append(f"{kind} {code} 准用状态待核")

    logs = [r for r in history if r["订单号"] == order_id]
    if logs:
        gaps.append("已有同订单试修记录，须逐份复核适用图版和未结项，不能自动沿用")
    out = [
        f"# 接单机台初筛 · {plant['厂名']}", "",
        f"{factory}（{ref(plant)}） · {order_id}（{ref(order)}） · 核对日 {when}", "",
        f"产品 {order['产品代号']} / {order['产品图版']} · {order['料号']} · {order['穴数']} 穴 · {order['安装方向']} · 需求点 {order['工况依据']}", "",
        f"厂规 {ref(policy)} · 单边净余量 {policy['要求值'] or '待补'} {policy['单位']} · 例外状态 {policy['例外状态']}", "",
        *["- "+n for n in notes],f"- 本订单试修记录共 {len(logs)} 条，未提供记录不代表已验证。",
        "", "## 逐配置结果", "", "净距需求已经逐侧加入厂规余量。缺项不填零。",""
    ]
    counts = Counter()
    for machine in devices:
        label = f"{machine['机号']} · {machine['注射单元']} · 螺杆 {machine['螺杆直径_mm'] or '待补'} mm"
        # 其余待核项仍阻止保留候选，但不掩盖本厂有效订单和机档的独立模厚冲突。
        if thickness_ready:
            missing, rejected, summary = compare(
                machine, order, minimum, when, thickness_only=bool(gaps or veto))
        else:
            missing, rejected, summary = [], [], []
        state = "排除当前配置" if veto or rejected else ("待补或复核" if gaps or missing else "保留候选")
        counts[state] += 1
        out += [f"### {label} · {state}", "", f"机档 {ref(machine)} · 工况曲线 {machine['工况曲线编号'] or '待补'}", ""]
        out.extend("- 驳回原因 · "+v for v in veto+rejected)
        out.extend("- 待补 · "+v for v in gaps+missing)
        if state == "保留候选":
            out += ["- 所列条件未检出不足，须人工核准工况曲线覆盖范围和实际接口。"]
        if summary:
            out += ["", "| 检查项 | 可用值 | 需求值 | 单位 |", "|---|---:|---:|---|", *summary]
        out.append("")
    out += ["## 本次边界","",
            "　".join(f"{k} {counts[k]} 项" for k in ["保留候选","待补或复核","排除当前配置"]), "",
            "只比较指定方向、指定料号和一个需求点。尚未验证真实模架承载、压力流量全程、偏载、安装孔与喷嘴、抽芯回路、取件扫掠、维护空间、质量和交付能力。保留候选不授权报价、加工、上机或量产。"]
    return "\n".join(out)


def main():
    ap = argparse.ArgumentParser(description=__doc__)
    ap.add_argument("目录", type=Path, help="包含 01 至 06 六张 CSV 的本地目录")
    ap.add_argument("厂号", help="按厂号选取本厂数据")
    ap.add_argument("订单号", help="按订单号选取该厂唯一的订单版本")
    ap.add_argument("--日期", type=parse_day, default=date.today(), help="依据核对日 YYYY-MM-DD，默认本机当天")
    args = ap.parse_args()
    try:
        print(review(args.目录,args.厂号,args.订单号,args.日期))
    except (OSError, UnicodeError, csv.Error, ValueError) as exc:
        print("# 暂停初筛\n\n输入无法核实，请补齐后重新运行。\n\n- "+str(exc))
        return 2
    return 0


if __name__ == "__main__":
    sys.exit(main())
