"""从脱敏明细复算统计与图表，只核记录一致性，不运行三维求交。"""
from pathlib import Path
import csv
import json
from collections import Counter

ROOT = Path(__file__).resolve().parents[1]


def check(ok, hint):
    if not ok:
        raise ValueError(hint)


def main():
    with (ROOT / "案例/成型钢对照.csv").open(encoding="utf-8-sig", newline="") as f:
        rows = list(csv.DictReader(f))
    data = (ROOT / "docs/study-data.js").read_text("utf-8")
    log = json.loads(data.split("window.moldStudy = ", 1)[1].strip().rstrip(";"))
    table = {row["产品形态"]: row for row in rows}
    names = {p["name"] for p in log["parts"]}
    check(len(names) == len(rows) == len(log["parts"]) == 51 and names == set(table), "产品重复或不匹配")
    axes = log["axes"]
    check(len(axes) == 6 and all(len(a["checks"]) == 5 for a in axes), "核对六项清单")
    covered = [set() for _ in axes]
    scores = []
    for part in log["parts"]:
        name = part["name"]
        row = table[name]
        score = int(row["几何分"])
        scores.append(score)
        check(score == part["geo"] and len(part["work"]) == len(axes), name)
        earned = possible = 0
        for i, (axis, flags) in enumerate(zip(axes, part["work"])):
            field = row[axis["label"] + "已交点数"]
            if flags is None:
                check(field == "未采用", name)
                continue
            check(len(flags) == 5 and set(flags) <= {"0", "1"}, name)
            done = {j for j, mark in enumerate(flags) if mark == "1"}
            check(int(field) == len(done), name + axis["label"])
            covered[i].update(done)
            possible += 5
            earned += len(done)
        check((earned, possible) == (int(row["已交点数"]), int(row["适用点数"])), name)
        check(row["单件学习覆盖率"] == f"{earned/possible:.0%}", name)
    distribution = Counter(scores)
    counts = [len(items) for items in covered]
    check(distribution == {100: 29, 80: 19, 40: 3}, "几何分布有变化")
    check(counts == [4, 3, 0, 3, 3, 2], "六项实例有变化")
    print(f"{len(rows)} 件，几何均分 {sum(scores)/len(scores):.1f}，分布 {dict(distribution)}")
    print(f"各方向有记录的项数 {counts}，整批覆盖率 {sum(counts)/30:.0%}")
    def table_rows(name):
        with (ROOT / "docs" / name).open(encoding="utf-8-sig", newline="") as handle:
            return list(csv.reader(handle))[1:]

    frames = table_rows("逐帧对照.csv")
    tests = table_rows("双方单退对照.csv")
    html = (ROOT / "docs/frames.html").read_text("utf-8")
    listing = json.loads(html.split('<script id="frameData" type="application/json">', 1)[1].split('</script>', 1)[0])
    check(len(listing) == len(names) and {p["name"] for p in listing} == names, "逐帧产品不匹配")
    check(len(frames) == 458 and len(tests) == 204, "逐帧与试退总数")
    for item in listing:
        name = item["name"]
        seq = [r for r in frames if r[0] == name]
        group = [r for r in tests if r[0] == name]
        check(len(seq) > 1 and [int(r[1]) for r in seq] == list(range(len(seq))), name)
        check(all(r[6] == item["summary"] == table[name]["参考和自案差别"] for r in seq), name)
        check([r[2:5] for r in seq] == item["steps"], name)
        check(len(group) == 4 and [r[1:9] for r in group] == item["pairs"], name)
        check({(r[1], r[2]) for r in group} == {(half, pos) for half in ("上模", "下模") for pos in ("0.1", "1")}, name)
    comparable = Counter((r[4], r[6]) for r in tests if r[7] == "是")
    check(comparable == {("交叠未超限", "交叠未超限"): 150, ("检出超限交叠", "交叠未超限"): 18,
                         ("检出超限交叠", "检出超限交叠"): 1}, "双方单退可比结果")
    print("51 个起点和 407 段动作，204 组试退中有 169 组同条件可比。")
    print("旧件记录核对完成。未复算三维模型，未评定新件能力。")


if __name__ == "__main__":
    main()
