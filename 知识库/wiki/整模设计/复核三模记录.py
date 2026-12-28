"""仅检查三个指定的公开实验 CSV。输出原始读数，未换算单位。"""
import csv
import hashlib
import sys
from datetime import datetime
from pathlib import Path

FILES = {1:"709cabf385abc87b89d62aaf75db9106",10:"d9a1169ad0773f329dc2dd51838d7e8b",100:"d30f072ea7d01a821bf9bea34f0b909c"}

def check(folder):
    for n, published in FILES.items():
        f = folder / f"Pascoe_17_05_2022_Cycle{n}.csv"
        if hashlib.md5(f.read_bytes(),usedforsecurity=False).hexdigest()!=published:
            raise ValueError(f"第 {n} 模与公开目录的文件摘要不一致")
        with f.open(encoding="utf-8-sig",newline="") as inp:
            rows = list(csv.DictReader(inp))
        times = [datetime.strptime(row["Time"],"%H:%M:%S.%f") for row in rows]
        if any(a>b for a,b in zip(times,times[1:])):
            raise ValueError("时间倒退，请先确认顺序或跨日")
        dup = sum(t==u and rows[i]!=rows[i+1] for i,(t,u) in enumerate(zip(times,times[1:])))
        peaks = [max(float(row[col+"[IRT/Pascoe]"]) for row in rows)
                 for col in ["HydPressure","Pressure1","Pressure2"]]
        print(n,len(rows),(times[-1]-times[0]).total_seconds(),dup,*peaks)

if __name__=="__main__":
    if len(sys.argv)!=2:
        sys.exit("用法：python 复核三模记录.py 数据文件夹")
    print("模次 数据行 时间跨度秒 同刻相邻异值对数 液压峰值 读数一峰值 读数二峰值")
    check(Path(sys.argv[1]))
