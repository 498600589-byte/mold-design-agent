"""同一虚拟订单在两家演示厂的初筛结果。只读随包提供的演示 CSV。"""
import csv
import sys
from datetime import date
from pathlib import Path

import 初筛


DEMO = Path(__file__).resolve().parent / "演示"
DAY = date(2026, 12, 28)


def main():
    try:
        reports = [
            初筛.review(DEMO, factory, "订单01", DAY)
            for factory in ("工厂甲", "工厂乙")
        ]
    except (OSError, UnicodeError, csv.Error, ValueError) as exc:
        print(f"未能读取演示数据，请核对随包文件。{exc}", file=sys.stderr)
        return 2
    print("\n\n---\n\n".join(reports))
    return 0


if __name__ == "__main__":
    sys.exit(main())
