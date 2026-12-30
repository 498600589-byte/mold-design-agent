"""从公开汇总检查两班首答、30 项清单、四件案例和关联路径。无需 CAD 或联网。"""
import csv
import json
from decimal import Decimal
from pathlib import Path

root = Path(__file__).resolve().parents[1]
base = root / '知识库/wiki/整模设计'


def rows(name):
    with (base / name).open(encoding='utf-8-sig', newline='') as f:
        return list(csv.DictReader(f))


def check(condition, reason):
    if not condition:
        raise ValueError(reason)


def verify():
    data = json.loads((root / '项目日报/每日统计.json').read_text('utf8'))
    reports = [x for x in data['班报'] if x['日期'] == '2026-12-30']
    check({s['班次'] for s in reports} == {'白班', '夜班'} and len(reports) == 2, '结报范围')
    paired = rows('两班首答分项.csv')
    gates = ['实体', '闭模', '成型面', '全段运动', '离场及复位']
    classes = '难中易'
    check(len(paired) == 15 and {(r['档'], r['检查']) for r in paired} ==
          {(a, b) for a in classes for b in gates}, '分项缺行或重复')
    before = after = gained = lost = 0
    for r in paired:
        n = sum(s['双卷']['实作'][classes.index(r['档'])] for s in reports)
        both, plain, method, neither = [int(r[k]) for k in
                                         ['均核清', '仅对照组核清', '仅方法组核清', '均未核清']]
        check(min(both, plain, method, neither) >= 0 and
              both + plain + method + neither == n == int(r['实作数']), '配对总数')
        before += both + plain
        after += both + method
        gained += method
        lost += plain
    check([before, after, gained, lost] == [sum(s['双卷'][k] for s in reports)
          for k in ['对照', '方法', '新增核清', '转未决']] == [583, 579, 12, 16], '双卷合计')
    print(f'两班首答核清 {before} → {after}，新增 {gained} 项，转未决 {lost} 项。')
    checklist = rows('六项设计检查清单.csv')
    axes = ['分型与倒扣', '行位', '斜顶', '顶出', '进胶', '水路']
    check(len(checklist) == 30 and len({r['检查点'] for r in checklist}) == 30, '检查点缺失或重复')
    for axis, first, later in zip(axes, [4, 2, 0, 0, 0, 0], [0, 0, 0, 3, 0, 0]):
        pts = [r['本批记录'] for r in checklist if r['方向'] == axis]
        check(len(pts) == 5 and pts.count('首答实例') == first and
              pts.count('开卷后补练') == later and pts.count('无实作证据') == 5-first-later, axis)
    examples = rows('四件拆法对照.csv')
    check(sum(s['难'] for s in reports) == len({x['产品'] for x in examples}) == len(examples) == 4, '四件范围')
    rel = [r for r in rows('设计关系.csv') if r['来源'] == '32-退芯取件与回位.md']
    body = (base / '32-退芯取件与回位.md').read_text('utf8')
    check(len(rel) >= 6 and all(r['定位'] in body for r in rel), '本体引用')
    check(all(x['产品'] in body for x in examples), '案例引用')
    clearance = Decimal('8') - Decimal('2.55')
    check(str(clearance) + ' mm' in body and Decimal('5.35') < clearance < Decimal('5.55'), '局部相切示例')
    print(f'四件案例，{len(rel)} 条关联，首答 6 点，另补 3 点。示例相切位置 {clearance} mm。')
    print('只复算公开计数和示例算式。没有重做求交，没有给正式盲测计分。')


if __name__ == '__main__':
    verify()
