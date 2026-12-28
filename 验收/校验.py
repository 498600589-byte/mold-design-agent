"""项目离线验收。只核对公开数据关联和相对链接，不访问外部链接。"""
import csv
import re
import sys
from pathlib import Path
from urllib.parse import unquote
ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0,str(ROOT/"工具"))
from 查规则 import collect, search
from 生成索引 import build

def require(condition,message):
    if not condition:
        raise ValueError(message)

def main():
    rows=collect()
    require(len(rows)==121 and len({r["group"] for r in rows})==7,"请核实本版规则数量并同步版本说明")
    require(search(rows,["F02"])[0]["id"]=="F02","编号检索")
    require(search(rows,["行位"]),"行位检索")
    require(not search(rows,["__no_such_rule__"]),"无结果检索")
    require(build()==(ROOT/"docs/rules.js").read_text("utf-8"),"请重新生成离线索引")
    for p in [ROOT/"docs"/name for name in ["index.html","app.js","structure.svg","welcome.svg"]]:
        require(p.is_file(),str(p))
    blanks=[p for d in ("空表","工程空表") for p in (ROOT/"工厂填写包"/d).glob("*.csv")]
    require(len(blanks)==16,"请核对空表数")
    for p in blanks:
        with p.open(encoding="utf-8-sig",newline="") as f:
            require(len(list(csv.reader(f)))==1,str(p)+" 含数据，暂停发布")
    count=0
    for p in ROOT.rglob("*.md"):
        if ".git" in p.parts:
            continue
        text=p.read_text("utf-8-sig")
        for link in re.findall(r"\]\(([^)]+)\)",text):
            if link.startswith(("https://","http://","#","mailto:")):
                continue
            path=(p.parent/unquote(link.split("#")[0])).resolve()
            require(ROOT in path.parents and path.exists(),str(p.relative_to(ROOT))+" → "+link)
            count+=1
    print(f"通过　{len(rows)} 条规则、{len(blanks)} 张空表、{count} 处 Markdown 本地链接及离线索引。")

if __name__=="__main__":
    main()