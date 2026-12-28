"""模厚与待核项并存的回归用例。只读演示数据，变体仅存在于内存。"""
import io
import unittest
from datetime import date
from pathlib import Path
from unittest.mock import patch

import 初筛 as tool


DEMO = Path(__file__).resolve().parent / "演示"
DAY = date(2026, 12, 28)
CONFLICT = "闭模厚度 320 mm 超出 160～310 mm"


def review(factory, rows):
    with patch.object(tool, "read_rows", return_value=rows):
        return tool.review(DEMO, factory, "订单01", DAY)


def first_machine(report):
    return report.split("### 机02", 1)[0]


class ThicknessChecks(unittest.TestCase):
    def setUp(self):
        self.rows = tool.read_rows(DEMO, "工厂乙")

    def assert_conflict(self, report, gap):
        section = first_machine(report)
        self.assertIn("机01 · U1 · 螺杆 32 mm · 排除当前配置", section)
        self.assertEqual(section.count(CONFLICT), 1)
        self.assertIn(CONFLICT + "，差 10 mm", section)
        self.assertIn(gap, section)
        self.assertNotIn("| 同点流量 |", section)
        self.assertIn("保留候选 0 项", report)

    def test_machine_rate_unit(self):
        self.rows[1][0]["流量单位"] = "g/s"
        self.assert_conflict(review("工厂乙", self.rows), "流量单位为 g/s")

    def test_order_rate_unit(self):
        self.rows[4][0]["流量单位"] = "g/s"
        self.assert_conflict(review("工厂乙", self.rows), "流量单位为 g/s")

    def test_limits_and_below_minimum(self):
        self.rows[1][0]["流量单位"] = "g/s"
        for thickness in ("160", "310", "159.9"):
            with self.subTest(thickness=thickness):
                self.rows[4][0]["闭模厚度_mm"] = thickness
                section = first_machine(review("工厂乙", self.rows))
                self.assertIn("流量单位为 g/s", section)
                if thickness == "159.9":
                    self.assertIn("闭模厚度 159.9 mm 超出 160～310 mm，差 0.1 mm", section)
                    self.assertIn("排除当前配置", section)
                else:
                    self.assertNotIn("驳回原因 · 闭模厚度", section)
                    self.assertIn("待补或复核", section)

    def test_trial_records_do_not_hide_thickness(self):
        self.rows[5].append(dict(订单号="订单01", 记录号="试修01", 状态="已结案"))
        self.assert_conflict(review("工厂乙", self.rows), "已有同订单试修记录")

    def test_local_policy_and_bad_unit_together(self):
        self.rows[3].append(dict(self.rows[3][0], 规则代号="其他本厂规则"))
        self.assert_conflict(review("工厂乙", self.rows), "发现其他厂规")
        self.rows[1][0]["流量单位"] = "g/s"
        result = review("工厂乙", self.rows)
        self.assert_conflict(result, "发现其他厂规")
        self.assertIn("流量单位为 g/s", first_machine(result))

    def test_foreign_policy_never_applies(self):
        # 经过真实读表和分厂逻辑，只在内存里向混合演示表追加异厂规则。
        self.rows[1][0]["流量单位"] = "g/s"
        expected = review("工厂乙", self.rows)
        original_open = Path.open
        policy_file = DEMO / "04-厂规与例外.csv"
        machines = DEMO / "02-设备注射单元.csv"
        policy_csv = policy_file.read_text(encoding="utf-8-sig").rstrip()
        machine_csv = machines.read_text(encoding="utf-8-sig")
        extra = next(line for line in policy_csv.splitlines() if line.startswith("工厂甲,"))
        extra = extra.replace("单边净余量", "异厂专用约束")
        changed = machine_csv.replace(",cm³/s,乙曲线01", ",g/s,乙曲线01")
        self.assertNotEqual(machine_csv, changed)

        def memory_open(path, *args, **kwargs):
            if path == policy_file:
                return io.StringIO(policy_csv + "\n" + extra + "\n")
            if path == machines:
                return io.StringIO(changed)
            return original_open(path, *args, **kwargs)

        with patch.object(Path, "open", memory_open):
            report = tool.review(DEMO, "工厂乙", "订单01", DAY)
        self.assertEqual(report, expected)
        self.assert_conflict(report, "流量单位为 g/s")
        for value in ("工厂甲", "甲曲线", "异厂专用约束", "发现其他厂规"):
            self.assertNotIn(value, report)

    def test_untrusted_inputs_not_used_as_hard_evidence(self):
        for group, field, value in [
            (0, "截至日", "2025-12-31"), (4, "产品图版", "待核"),
            (4, "截至日", "2025-12-31"), (4, "闭模厚度_mm", "320 mm"),
            (1, "截至日", "2025-12-31"), (1, "状态", "停用"),
            (1, "安装方向", "反装"), (1, "最大模厚_mm", ""),
            (1, "最小模厚_mm", "400"),
        ]:
            rows = tool.read_rows(DEMO, "工厂乙")
            rows[1][0]["流量单位"] = "g/s"
            rows[group][0][field] = value
            with self.subTest(group=group, field=field):
                section = first_machine(review("工厂乙", rows))
                self.assertNotIn("驳回原因 · 闭模厚度", section)
                self.assertIn("待补或复核", section)
                self.assertNotIn("保留候选", section)

    def test_thickness_ok_never_overrides_missing_data(self):
        for condition in ("单位", "附加厂规", "例外", "试修"):
            rows = tool.read_rows(DEMO, "工厂甲")
            if condition == "单位":
                rows[1][0]["流量单位"] = "g/s"
            elif condition == "附加厂规":
                rows[3].append(dict(rows[3][0], 规则代号="其他本厂规则"))
            elif condition == "例外":
                rows[3][0]["例外状态"] = "待审"
            else:
                rows[5].append(dict(订单号="订单01", 记录号="试修01", 状态="待复核"))
            with self.subTest(condition=condition):
                report = review("工厂甲", rows)
                self.assertIn("保留候选 0 项", report)
                self.assertIn("待补或复核", first_machine(report))


if __name__ == "__main__":
    unittest.main(verbosity=2)
