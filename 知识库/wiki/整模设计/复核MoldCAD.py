"""本地复核一套 MoldCAD 数据。只读取 metadata.txt 所列的毫米制单实体 STEP。"""

import argparse
import hashlib
import io
import itertools
import json
import math
import re
import sys
from pathlib import Path

try:
    import OCP
    from OCP.Bnd import Bnd_Box
    from OCP.BRepAlgoAPI import BRepAlgoAPI_Common, BRepAlgoAPI_Cut
    from OCP.BRepBndLib import BRepBndLib
    from OCP.BRepCheck import BRepCheck_Analyzer
    from OCP.BRepGProp import BRepGProp
    from OCP.BRepPrimAPI import BRepPrimAPI_MakeBox
    from OCP.GProp import GProp_GProps
    from OCP.IFSelect import IFSelect_RetDone
    from OCP.STEPControl import STEPControl_Reader
    from OCP.TColStd import TColStd_SequenceOfAsciiString as StringList
    from OCP.TopAbs import TopAbs_FACE, TopAbs_SOLID
    from OCP.TopExp import TopExp_Explorer
    from OCP.TopTools import TopTools_ListOfShape
    from OCP.gp import gp_Pnt
except ImportError as exc:
    raise SystemExit(f"请先安装 cadquery-ocp-novtk，再检查 OCP 依赖。{exc}")


def manifest(data):
    text = data.decode("utf-8-sig")
    names = re.findall(r"(?m)^\s*\[\d+\]\s+([A-Za-z0-9_-]+)\s*$", text)
    declared = [re.findall(rf"(?m)^\s*{tag}:\s*(\d+)\s*$", text)
                for tag in ("Solid numbers", "Success")]
    if not names or any(n != [str(len(names))] for n in declared):
        raise ValueError("metadata 的实体总数、读取成功数与清单不匹配")
    files, prefixes = {}, set()
    for name in names:
        prefix, _, role = name.rpartition("_")
        prefixes.add(prefix)
        files[role] = name
    if (len(files) != len(names) or len(prefixes) != 1 or "" in prefixes
            or not {"model", "lowermold", "uppermold"}.issubset(files)
            or any(not re.fullmatch(r"model|lowermold|uppermold|part\d+", r) for r in files)):
        raise ValueError("清单有重名、缺件、混合前缀或未知角色")
    box = []
    for tag in ("Min", "Max"):
        line, = re.findall(rf"(?m)^\s*{tag}:\s*\[([^\]]+)\]\s*$", text)
        point = [float(x) for x in line.split(",")]
        if len(point) != 3 or not all(map(math.isfinite, point)):
            raise ValueError("metadata 坐标无效")
        box.extend(point)
    if any(a >= b for a, b in zip(box[:3], box[3:])):
        raise ValueError("metadata 包络尺寸无效")
    return files, box


def count(shape, kind):
    explorer = TopExp_Explorer(shape, kind)
    n = 0
    while explorer.More():
        n += 1
        explorer.Next()
    return n


def bounds(shape):
    box = Bnd_Box()
    BRepBndLib.AddOptimal_s(shape, box, False, False)
    return box.Get()


def volume(shape):
    if not count(shape, TopAbs_SOLID):
        if count(shape, TopAbs_FACE):
            raise ValueError("结果含面但无实体，不能推断体积")
        return 0.0
    props = GProp_GProps()
    BRepGProp.VolumeProperties_s(shape, props, 1e-10, True)
    result = props.Mass()
    if not math.isfinite(result) or result <= 0:
        raise ValueError("实体的有向体积异常")
    return result


def load_solid(data, role):
    reader = STEPControl_Reader()
    if reader.ReadStream("part.step", io.BytesIO(data)) != IFSelect_RetDone:
        raise ValueError(f"{role} 未能解析 STEP")
    units = StringList()
    reader.FileUnits(units, StringList(), StringList())
    if units.Length() != 1 or units.Value(1).ToCString() != "millimetre":
        raise ValueError(f"{role} 未确认单一毫米单位")
    reader.SetSystemLengthUnit(1.0)
    if reader.NbRootsForTransfer() != 1 or reader.TransferRoots() != 1:
        raise ValueError(f"{role} 需要一个可完整转换的根")
    shape = reader.OneShape()
    if (shape.IsNull() or count(shape, TopAbs_SOLID) != 1
            or not BRepCheck_Analyzer(shape).IsValid()):
        raise ValueError(f"{role} 未通过单实体或几何有效性检查")
    return shape


def boolean(operation, left, right):
    args, tools = TopTools_ListOfShape(), TopTools_ListOfShape()
    args.Append(left)
    tools.Append(right)
    op = operation()
    op.SetArguments(args)
    op.SetTools(tools)
    op.SetNonDestructive(True)
    op.Build()
    if not op.IsDone() or op.Shape().IsNull() or not BRepCheck_Analyzer(op.Shape()).IsValid():
        raise ValueError(f"{operation.__name__} 未完成或结果无效，不能记为零")
    return op.Shape()


def inspect(directory):
    metadata = (directory / "metadata.txt").read_bytes()
    files, box = manifest(metadata)
    shapes, details = {}, {}
    for role, stem in files.items():
        data = (directory / (stem + ".step")).read_bytes()
        shape = shapes[role] = load_solid(data, role)
        details[role] = {"SHA256": hashlib.sha256(data).hexdigest(),
                         "有效实体数": 1, "面数": count(shape, TopAbs_FACE),
                         "包络_mm": bounds(shape), "体积_mm3": volume(shape)}
    boxes = [x["包络_mm"] for x in details.values()]
    combined = [(min if i < 3 else max)(b[i] for b in boxes) for i in range(6)]
    deviation = max(abs(a - b) for a, b in zip(combined, box))
    overlaps = {}
    for i, j in itertools.combinations(shapes, 2):
        common = boolean(BRepAlgoAPI_Common, shapes[i], shapes[j])
        overlaps[i + " × " + j] = volume(common)
    result = {"OCP": OCP.__version__, "metadata_SHA256": hashlib.sha256(metadata).hexdigest(),
              "各件": details, "联合包络_mm": combined, "元数据包络_mm": box,
              "包络最大偏差_mm": deviation, "静态相交体积_mm3": overlaps}
    if deviation <= 1e-6 and not any(overlaps.values()):
        rest = BRepPrimAPI_MakeBox(gp_Pnt(*box[:3]), gp_Pnt(*box[3:])).Shape()
        result["包络体积减各件体积和_mm3"] = volume(rest) - math.fsum(
            x["体积_mm3"] for x in details.values())
        for solid in shapes.values():
            if not count(rest, TopAbs_SOLID):
                raise ValueError("尚未扣完所有实体，包络已被清空")
            rest = boolean(BRepAlgoAPI_Cut, rest, solid)
        result["逐件差集余量_mm3"] = volume(rest)
        result["余量包络_mm"] = bounds(rest) if count(rest, TopAbs_SOLID) else None
        if not math.isclose(result["逐件差集余量_mm3"], result["包络体积减各件体积和_mm3"],
                            abs_tol=1e-6, rel_tol=1e-9):
            result["待核"] = "差集余量与体积减法不一致"
    else:
        result["待核"] = "包络偏差超过 0.000001 mm 或存在静态交叠，跳过差集复算"
    return result


if __name__ == "__main__":
    sys.stdout.reconfigure(encoding="utf-8")
    sys.stderr.reconfigure(encoding="utf-8")
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("directory", type=Path, help="含 metadata.txt 和各分件 STEP 的目录")
    args = parser.parse_args()
    try:
        report = inspect(args.directory)
        print(json.dumps(report, indent=2, ensure_ascii=False, allow_nan=False))
    except Exception as error:
        sys.exit(f"未完成复验，不能据此认定无干涉。{error}")
    sys.exit(2 if "待核" in report else 0)
