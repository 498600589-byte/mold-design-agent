"""从同目录中文关系表查询对象和邻接经验，不执行表内内容。"""
import argparse
import csv
from pathlib import Path

base = Path(__file__).resolve().parent

def read():
    with (base/'设计关系.csv').open(encoding='utf-8-sig',newline='') as stream:
        rows=list(csv.DictReader(stream))
    for i, r in enumerate(rows,2):
        if None in r or not all(r.values()):
            raise ValueError(f"关系表第{i}行字段不全")
        path=(base/r['来源']).resolve()
        if path.parent!=base or path.suffix!='.md' or r['定位'] not in path.read_text('utf-8-sig'):
            raise ValueError(f"第{i}行来源或定位失效")
    return rows

def related(rows, q):
    key=q.strip().casefold()
    if not key:
        raise ValueError('请提供零件或问题名称')
    direct=[r for r in rows if any(key in r[k].casefold() for k in ['对象','关联对象','关系','变动后查什么','定位'])]
    nodes={r[k] for r in direct for k in ['对象','关联对象']}
    nearby=[r for r in rows if r not in direct and nodes.intersection((r['对象'],r['关联对象']))]
    return direct,nearby

if __name__=='__main__':
    parser=argparse.ArgumentParser(description=__doc__)
    parser.add_argument('对象',help='例如 行位、卡钩、水路、浇口')
    a=parser.parse_args()
    direct,nearby=related(read(),a.对象)
    if not direct:
        print('当前关系表没有匹配项，请回图核查。')
    for tag,group in [('直接关联',direct),('相邻经验，需另核适用性',nearby)]:
        for r in group:
            print(f"【{tag}】{r['对象']} → {r['关系']} → {r['关联对象']}　{r['证据']}。{r['变动后查什么']}。 见 {r['来源']} · {r['定位']}")
