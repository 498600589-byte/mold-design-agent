"""离线检索。只读项目内的通用规则，不读取工厂订单。"""
import argparse
import json
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
LIB = ROOT / "知识库" / "wiki"
GROUPS = dict(factory="接单与交付", process="工艺路线", product="产品结构",
              open="分型与开模", side="行位与斜顶", base="模架", multi="多色与嵌件")
FIELDS = ("when","action","reject","check","page","source","hard","soft","inputs",
          "authority","test","missing","owner","feedback")

def collect():
    seen = set()
    result = []
    for group, title in GROUPS.items():
        folder = LIB / group
        rules, evidence = [json.loads((folder / (key+".json")).read_text("utf-8-sig"))
                           for key in ("rules","evidence")]
        info = {r["id"]: r for r in evidence}
        if len(info)!=len(evidence) or set(info)!={r["id"] for r in rules}:
            raise ValueError(group+" 的核验条目无法一一对应")
        for rule in rules:
            k = rule["id"]
            if k in seen:
                raise ValueError("重复编号 "+k)
            seen.add(k)
            row = {**rule, **info[k], "group":title}
            for key in ("title",)+FIELDS:
                if not str(row.get(key) or "").strip():
                    raise ValueError(f"{k} 缺少 {key}")
            page = (folder / row["page"].split("#")[0]).resolve()
            if not page.is_file() or LIB not in page.parents or not row["source"].startswith("https://"):
                raise ValueError("缺少有效专题或公开来源 "+k)
            row["page"]=page.relative_to(ROOT).as_posix()
            result.append(row)
    return result

def search(data, terms):
    if not terms:
        return data
    text = " ".join(terms).casefold().split()
    def score(r):
        title = (r["title"]+" "+r["group"]).casefold()
        hay = " ".join(map(str,r.values())).casefold()
        if any(s not in hay for s in text):
            return 0
        return 1+sum((s in title)*3 + (s==r["id"].casefold())*20 for s in text)
    hits = [(score(r),r) for r in data]
    return [r for n,r in sorted(hits,key=lambda x:-x[0]) if n]

def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('关键词',nargs='*')
    parser.add_argument('--json',action='store_true',help='输出结构化结果')
    args=parser.parse_args()
    rows=search(collect(),args.关键词)
    if args.json:
        print(json.dumps(rows,ensure_ascii=False,indent=2))
    elif not rows:
        print('未找到匹配规则。可缩短关键词，或补一条案例。')
    else:
        print(f'共 {len(rows)} 条。规则用于提示复核，不能代替本厂批准。')
        for r in rows:
            print(f'\n{r["id"]}  {r["title"]}  ·  {r["group"]}')
            for label,field in [('适用','when'),('动作','action'),('不接受','reject'),
                                ('核验','test'),('缺项','missing'),('责任','owner'),
                                ('专题','page'),('来源','source')]:
                print(f'  {label}  {r[field]}')
    return 0 if rows else 1

if __name__=="__main__":
    raise SystemExit(main())