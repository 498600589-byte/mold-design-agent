"""只读检查示例和版本策略。无须安装 UG，不连接服务。Python 3.11+。"""
from pathlib import Path, PureWindowsPath
import sys
import tomllib
import json
import re
from unittest import TestCase, main

ROOT=Path(__file__).resolve().parents[1]
sys.path.insert(0,str(ROOT/'工具'))
from UG接入预检 import assess


class 接入测试(TestCase):
    def test_version(self):
        for version,server,expected in [
            ('2606.1700',True,False), ('2506',True,False), ('12.0.2',True,False),
            ('2612.1700',False,False), ('0.0.0.0',True,False), ('',True,False),
            ('2612',True,True), ('2612.1700',True,True), ('2706.1000',True,True),
            ('unknown',True,False), ('2612beta',True,False), ('9999',True,False)
        ]:
            with self.subTest(version=version,server=server):
                self.assertIs(assess(version,server)[0],expected)

    def test_sample(self):
        settings=tomllib.loads((ROOT/'上手'/'UG-MCP只读示例.toml').read_text('utf-8'))
        server=settings['mcp_servers']['designcenter']
        self.assertEqual(server['default_tools_approval_mode'],'prompt')
        self.assertEqual(server['args'],[])
        self.assertEqual(PureWindowsPath(server['command']).parent,PureWindowsPath(server['cwd']))
        self.assertEqual(server['env']['MCP_SERVER'],'designcenter')
        self.assertEqual(set(server['enabled_tools']),{'dc_connection_status','dcopen-list-namespaces',
            'dcopen-list-classes','dcopen-class-info','dcopen-member-info'})

    def test_guide(self):
        guide=(ROOT/'上手'/'UG与MCP接入.md').read_text('utf-8')
        examples=[json.loads(s) for s in re.findall(r'```json\n(.*?)\n```',guide,re.S)]
        self.assertEqual(examples[0],{'name':'dc_connection_status','arguments':{}})
        self.assertEqual(examples[1]['name'],'dcopen-member-info')
        for file in ['README.md','AGENTS.md','.agents/skills/mold-llm-wiki/SKILL.md']:
            content=(ROOT/file).read_text('utf-8')
            for term in ('2612','启动 MCP 服务器','UG与MCP接入.md'):
                self.assertIn(term,content)


if __name__=='__main__':
    main()