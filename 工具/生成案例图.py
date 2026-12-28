"""从公开案例的数字记录生成三幅图和离线交互数据，不读取厂内项目。"""
import csv
import json
import math
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
DOCS = ROOT / 'docs'


def read(name):
    with (ROOT / '案例' / name).open(encoding='utf-8-sig', newline='') as f:
        reader = csv.reader(f)
        next(reader)
        return list(reader)


def output(name, data):
    p = DOCS / name
    if '--check' in sys.argv:
        if not p.exists() or p.read_text('utf-8') != data:
            raise ValueError(f'图表或离线数据与复核表不一致，核对 {name}')
    else:
        p.write_bytes(data.encode('utf-8'))


def text(x, y, label, size=23, fill='#d4e1ea', weight=500, anchor='start'):
    return f'<text x="{x}" y="{y}" font-size="{size}" text-anchor="{anchor}" fill="{fill}" font-weight="{weight}">{label}</text>'


def chart(title, body):
    return f"""<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 1000 420" width="1000" height="420" role="img">
<title>{title}</title>
<rect width="1000" height="420" fill="#071d31" rx="16"/>
<g font-family="Microsoft YaHei,PingFang SC,Noto Sans CJK SC,sans-serif">
{body}
</g></svg>
"""


def overlap(data, label, chosen, ticks):
    # 每个样点占一格，禁止暗示两个实测位置之间的结果。
    dx = 895 / len(data)
    focus = data[chosen]
    body = text(40, 48, label + '  /  交叠体积  mm³', 25, '#fafcff', 700)
    body += text(956, 48, '取样点等距排列，行程不等距', 20, '#a7c3d9', anchor='end')
    body += text(40, 128, '初版', 22, '#ff974f', 700)
    body += text(40, 289, '改版', 22, '#69e8d1', 700)
    body += '<path d="M94 215H975 M94 280H975" stroke="#375167" stroke-width="2"/>'
    peak = max(r[2] for r in data)
    for i,(dist,_,a,__,b) in enumerate(data):
        x = round(95 + (i+.5)*dx, 2)
        for v, y in [(a,215),(b,280)]:
            if v > 0:
                h = max(1.5, 128*v/peak)
                body += f'<rect x="{x-11}" y="{y-h:.2f}" width="22" height="{h:.2f}" fill="#ff9146" rx="3"/>'
            else:
                body += f'<circle cx="{x}" cy="{y}" r="6" fill="#66dfcb"/>'
        if i in ticks:
            body += text(x, 332, f'{dist:g}', 21, '#fff' if i==chosen else '#bad1df', 600, 'middle')
    body += text(40, 333, 'mm', 19)
    body += text(40, 389, f'示例  {focus[0]:g} mm  ·  初版 {focus[2]:.6f} mm³', 24, '#ffad76', 700)
    body += text(955, 389, '青点表示该样点未检出体积交叠', 20, '#70ead0', anchor='end')
    return chart(label,body)


def volume(part, sprue):
    total = part + sprue
    p = part / total
    x = 46 + 908*p
    body = text(46,57,'楔形锁板  /  一模一穴的胶量',28,'#fff',700)
    body += text(954,57, f'合计  {total:.3f} mm³',22,anchor='end')
    body += text(46,136,'锁板',25,'#73e7d4',700) + text(954,136,'料柄与流道',25,'#ff9d58',700,'end')
    body += text(43,208,f'{p:.2%}',63,'#73e7d4',700) + text(957,208,f'{1-p:.2%}',63,'#ff9d58',700,'end')
    body += f'<path d="M46 260H{x-2}" stroke="#6fdec9" stroke-width="40"/><path d="M{x+2} 260H954" stroke="#ff934a" stroke-width="40"/>'
    body += text(46,330,f'{part:.3f} mm³',25,'#fff') + text(954,330,f'{sprue:.3f} mm³',25,'#fff',anchor='end')
    body += text(46,386,'只比较两部分的模型体积。实际损耗取决于回用要求和生产记录。',21,'#a9c4d8')
    return chart('锁板与料柄的体积占比',body)


def main():
    cover = [[float(x) for x in r] for r in read('通风上盖/顶出对照.csv')]
    ring = [[float(x) for x in r] for r in read('导光环/退模对照.csv')]
    wedge = read('楔形锁板/动作抽查.csv')
    assembly = read('通风上盖/整模动作.csv')
    if len(assembly) != 80 or any(int(r[10]) != 0 or sum(map(int,r[8:10])) != math.comb(int(r[7]),2) for r in assembly):
        raise ValueError('上盖整模动作复核数量有变化')
    for rows,n,hits in ((cover,17,7),(ring,14,9)):
        if len(rows)!=n or sum(r[2]>0 for r in rows)!=hits or any(r[3] or r[4] for r in rows):
            raise ValueError('分型复验对照发生变化')
        if any(not all(math.isfinite(x) and x>=0 for x in r) for r in rows) or any(a[0]>=b[0] for a,b in zip(rows,rows[1:])):
            raise ValueError('抽样点的数值或位移顺序异常')
    if len(wedge)!=110 or any(sum(map(int,r[9:12]))!=int(r[8]) or r[11]!=r[12] or any(map(int,r[13:])) for r in wedge):
        raise ValueError('锁板动作抽查结果有变化')
    # 单位 mm³。按案例正文保留到小数点后三位。
    part,sprue = 1273.355,1389.443
    output('case-cover.svg',overlap(cover,'上盖顶出',5,[0,2,5,7,9,11,14,16]))
    output('case-ring.svg',overlap(ring,'导光环单侧退出',3,[0,1,3,5,7,9,11,13]))
    output('case-wedge.svg',volume(part,sprue))
    data = dict(cover=cover,ring=ring,wedge=[part,sprue])
    output('case-data.js','window.CASES = '+json.dumps(data,separators=(',',':'))+';\n')
    print(f'两组分型对照 {len(cover)+len(ring)} 行，整模抽查 {len(assembly)+len(wedge)} 行，料柄占比 {sprue/(part+sprue):.2%}。')


if __name__ == '__main__':
    main()