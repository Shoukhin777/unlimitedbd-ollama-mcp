# Created and owned by Shoukhin.
import unittest,sys
from pathlib import Path
try:from mcp import Client,StdioServerParameters
except ImportError:Client=None
P=Path(__file__).parent
def params():return StdioServerParameters(command=sys.executable,args=["-B",str(P/"server.py"),"--fixture",str(P/"example-fixture.json")],cwd=str(P))
@unittest.skipIf(Client is None,"MCP SDK unavailable")
class ProtocolTests(unittest.IsolatedAsyncioTestCase):
    async def test_discovery(self):
        async with Client(params(),read_timeout_seconds=10) as c:
            r=await c.list_tools();self.assertEqual({x.name for x in r.tools},set(["read_ollama_version","list_installed_models","list_running_models"]));self.assertTrue(all(t.annotations.read_only_hint is True for t in r.tools))
    async def test_call_1(self):
        async with Client(params(),read_timeout_seconds=10) as c:
            r=await c.call_tool("read_ollama_version",{});self.assertFalse(r.is_error);result=r.structured_content;self.assertEqual(result["version"],"demo")
    async def test_call_2(self):
        async with Client(params(),read_timeout_seconds=10) as c:
            r=await c.call_tool("list_installed_models",{});self.assertFalse(r.is_error);result=r.structured_content;self.assertEqual(result["model_count"],1)
    async def test_call_3(self):
        async with Client(params(),read_timeout_seconds=10) as c:
            r=await c.call_tool("list_running_models",{});self.assertFalse(r.is_error);result=r.structured_content;self.assertEqual(result["models"][0]["size_vram_bytes"],500)
    async def test_unknown_denied(self):
        async with Client(params(),read_timeout_seconds=10) as c:
            r=await c.call_tool("execute_command",{});self.assertTrue(r.is_error)
