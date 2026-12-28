"""从已发布规则生成离线检索数据，不接触工厂目录。"""
import json
from 查规则 import ROOT,collect

def build():
    return "window.MOLD_RULES = "+json.dumps(collect(),ensure_ascii=False,separators=(",",":"))+";\n"

if __name__=="__main__":
    (ROOT/"docs"/"rules.js").write_bytes(build().encode("utf-8"))
    print("已更新 docs/rules.js")