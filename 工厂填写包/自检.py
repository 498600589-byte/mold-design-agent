"""运行全部检查，包括模厚回归。仅使用随包空表、字段说明、演示数据和内存副本。"""
import csv
import io
import json
import unittest
from contextlib import redirect_stdout
from datetime import date
from pathlib import Path
from unittest.mock import patch

import 初筛 as tool
import 模厚自检
import 试用


BASE = Path(__file__).resolve().parent
DEMO = BASE / "演示"
DAY = date(2026, 12, 28)


def run(factory="工厂甲", day=DAY):
    return tool.review(DEMO, factory, "订单01", day)


class Checks(unittest.TestCase):
    def test_isolation(self):
        a, b = run(), run("工厂乙")
        self.assertNotIn("工厂乙", a)
        self.assertNotIn("工厂甲", b)
        self.assertNotIn("乙曲线", a)
        self.assertNotIn("甲曲线", b)
        self.assertIn("机01 · U1 · 螺杆 40 mm · 保留候选", a)
        self.assertIn("机01 · U1 · 螺杆 32 mm · 排除当前配置", b)
        self.assertIn("左侧净距不足 2 mm", b)
        self.assertIn("模板最大间距不足 50 mm", b)
        self.assertEqual(run(), a)

    def test_missing_rate(self):
        a = run()
        self.assertIn("缺少同点可用流量", a)
        self.assertIn("机02 · U2 · 螺杆 42 mm · 待补或复核", a)

    def test_mass_rate_rejected(self):
        b = run("工厂乙")
        self.assertIn("流量单位为 g/s，需 cm³/s", b)
        self.assertIn("保留候选 0 项", b)

    def test_same_order(self):
        a, b = [tool.read_rows(DEMO, name)[4][0] for name in ["工厂甲","工厂乙"]]
        for field in set(a)-{"厂号","依据编号"}:
            self.assertEqual(a[field], b[field])

    def test_empty_and_wrong_factory(self):
        with self.assertRaises(ValueError):
            run("另一个工厂")
        with self.assertRaises(ValueError):
            tool.review(BASE/"空表","工厂甲","订单01",DAY)

    def test_expired(self):
        self.assertIn("保留候选 0 项", run(day=date(2028, 1, 1)))

    def test_bad_inputs_in_memory(self):
        for i, field, bad in [(4,"射量单位","g"),(4,"闭模厚度_mm","32 cm"),
                             (4,"所需顶出_mm",""),(4,"穴数","1.5"),
                             (4,"所需锁模_kN","0"),(4,"产品图版","待核"),
                             (3,"例外状态","待审"),(2,"准用状态","禁用"),
                             (1,"最大计量","NaN"),(1,"同点可用压力_MPa","未知")]:
            rows = tool.read_rows(DEMO, "工厂甲")
            rows[i][0][field] = bad
            with self.subTest(field=field), patch.object(tool,"read_rows",return_value=rows):
                self.assertIn("保留候选 0 项",run())

    def test_duplicate_configuration(self):
        for size in ("40", "40.0", "040.00"):
            rows = tool.read_rows(DEMO, "工厂甲")
            rows[1].append(dict(rows[1][0], 螺杆直径_mm=size))
            with self.subTest(size=size), patch.object(tool, "read_rows", return_value=rows):
                with self.assertRaisesRegex(ValueError, "设备存在重复主键"):
                    run()

    def test_dates(self):
        for invalid in ("20261228", "2026-W53-1", "2026-02-29", "2026-1-1"):
            with self.subTest(invalid=invalid), self.assertRaises(ValueError):
                tool.parse_day(invalid)
        for edge in (date(2026, 1, 1), date(2027, 12, 31)):
            self.assertIn("保留候选 1 项", run(day=edge))

    def test_input_shape(self):
        header = tool.HEADERS["01-工厂"]
        for data, issue in [
            (header.replace("厂号", "编号"), "表头"),
            (header + "\n工厂甲,一列", "列数"),
            (header + "\n,依据,,,,,,,", "缺厂号"),
        ]:
            with self.subTest(issue=issue), patch.object(Path, "open", return_value=io.StringIO(data)):
                with self.assertRaisesRegex(ValueError, issue):
                    run()


class PackageChecks(unittest.TestCase):
    def test_reports(self):
        expected = []
        for factory in ("工厂甲", "工厂乙"):
            report = (DEMO / f"{factory}-筛查结果.md").read_text(encoding="utf-8")
            self.assertEqual(run(factory) + "\n", report)
            expected.append(report.rstrip("\n"))
        capture = io.StringIO()
        with redirect_stdout(capture):
            self.assertEqual(试用.main(), 0)
        self.assertEqual(capture.getvalue(), "\n\n---\n\n".join(expected) + "\n")

    def test_blank_forms_and_lookup(self):
        page = (BASE / "缺项影响查询.html").read_text(encoding="utf-8")
        fields, _ = json.JSONDecoder().raw_decode(page.split("const data=", 1)[1])
        tables, _ = json.JSONDecoder().raw_decode(page.split(",tables=", 1)[1])
        self.assertEqual(len(tables), 16)
        self.assertEqual(len(fields), 416)
        forms = sorted((BASE / "空表").glob("*.csv")) + sorted((BASE / "工程空表").glob("*.csv"))
        self.assertEqual([t["file"] for t in tables], [p.relative_to(BASE).as_posix() for p in forms])
        for form, table in zip(forms, tables):
            with self.subTest(form=form.name), form.open(encoding="utf-8-sig", newline="") as stream:
                rows = list(csv.reader(stream, strict=True))
                self.assertEqual(len(rows), 1, "空表只能包含表头")
                self.assertEqual(len(rows[0]), table["n"])
                self.assertEqual(form.stem, table["t"])
                actual = [(f["j"], f["k"]) for f in fields if f["t"] == form.stem]
                self.assertEqual(actual, list(enumerate(rows[0], 1)))


def load_tests(loader, tests, pattern):
    """显式加载中文文件名的模厚测试，避免自动发现时漏测。"""
    tests.addTests(loader.loadTestsFromModule(模厚自检))
    return tests


if __name__ == "__main__":
    unittest.main(verbosity=2)
