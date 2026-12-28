"""只读预检。读取所选 UG 主程序的文件版本与路径，不启动 UG 或 MCP，不修改配置。"""
import argparse
import ctypes
import json
import os
from pathlib import Path
import re
import sys

MAIN = Path("NXBIN/ugraf.exe")
SERVER = Path("UGII/dcmcpserver/DcMcpServer.exe")


def get_version(path):
    """Windows 文件属性的 ProductVersion。只读取版本资源，不加载目标程序。"""
    if os.name != 'nt':
        raise OSError('该预检仅适用于 Windows。其他平台可以查阅离线资料。')
    from ctypes import wintypes as w
    lib = ctypes.WinDLL('version.dll', winmode=0x00000800)
    size = lib.GetFileVersionInfoSizeW
    size.argtypes = [w.LPCWSTR, ctypes.POINTER(w.DWORD)]
    size.restype = w.DWORD
    read = lib.GetFileVersionInfoW
    read.argtypes = [w.LPCWSTR, w.DWORD, w.DWORD, w.LPVOID]
    read.restype = w.BOOL
    query = lib.VerQueryValueW
    query.argtypes = [w.LPCVOID, w.LPCWSTR, ctypes.POINTER(w.LPVOID), ctypes.POINTER(w.UINT)]
    query.restype = w.BOOL
    length = size(str(path),None)
    if not length or length > 16*1024*1024:
        raise ValueError('主程序没有可用的版本资源')
    buf = ctypes.create_string_buffer(length)
    if not read(str(path),0,length,buf):
        raise OSError('无法读取主程序版本信息')
    def value(key):
        ptr,n = w.LPVOID(),w.UINT()
        if not query(buf,key,ctypes.byref(ptr),ctypes.byref(n)) or not ptr.value or not n.value:
            raise ValueError('主程序缺少产品版本字段')
        return ptr.value,n.value
    ptr,n = value(r'\VarFileInfo\Translation')
    if n < 4:
        raise ValueError('版本语言字段不完整')
    lang,cp = (w.WORD*2).from_address(ptr)
    ptr,n = value(f'\\StringFileInfo\\{lang:04x}{cp:04x}\\ProductVersion')
    return ctypes.wstring_at(ptr,n).rstrip('\x00').strip()


def assess(version, has_server):
    """版本只按四位发布号判断，不把补丁号当版本，后续版本仍待验证。"""
    m = re.fullmatch(r'([1-9]\d{3})(?:\.\d+)*', version.strip())
    if not m:
        return False,'版本未确认，先核对当前 UG 的产品版本。'
    release = int(m[1])
    if release < 2612:
        return False,'低于 2612。本项目只提供离线评审，不连接 UG。'
    if release % 100 not in range(1,13):
        return False,'发布号格式未确认，请人工核对版本。'
    if not has_server:
        return False,'同一安装目录缺少官方 MCP 组件，暂停连接。'
    if release == 2612:
        return True,'达到本指南的版本起点。请核对当前运行版本并手动启用服务，再查连接。'
    return True,'后续版本仅进入候选。核对本版菜单、工具定义和审批后再做只读验证。'


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('--root', required=True, type=Path, help='本机可信 UG 安装根目录，包含 NXBIN 与 UGII')
    args = parser.parse_args()
    info = {'candidate': False, 'connection_tested': False, 'can_write_verified': False}
    try:
        if os.name!='nt' or not re.fullmatch(r'[A-Za-z]:',args.root.drive) or not args.root.is_absolute():
            raise ValueError('请使用 Windows 本机安装盘的绝对路径。')
        base = args.root.resolve(strict=True)
        exe = base/MAIN
        if not exe.is_file():
            raise ValueError('此目录没有 NXBIN 下的 ugraf.exe，请重新选择安装根目录。')
        version = get_version(exe)
        server = (base/SERVER).is_file()
        candidate,why = assess(version,server)
        info.update(version=version,server_present=server,candidate=candidate,message=why)
    except (OSError,ValueError) as e:
        info['message']=str(e)
    print(json.dumps(info,ensure_ascii=False,indent=2))
    return 0 if info['candidate'] else 2


if __name__=='__main__':
    sys.exit(main())