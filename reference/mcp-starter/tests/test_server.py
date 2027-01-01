"""Verify MCP discovery and calls without accounts, API keys or a network port."""
import sys
import unittest
from pathlib import Path

from mcp import Client, StdioServerParameters

STARTER = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(STARTER))
from server import server


class McpContractTests(unittest.IsolatedAsyncioTestCase):
    async def exercise(self, client):
        async with client as session:
            result = await session.list_tools()
            tools = {tool.name: tool for tool in result.tools}
            self.assertEqual(set(tools), {"list_projects", "get_project"})
            for tool in tools.values():
                self.assertTrue(tool.annotations.read_only_hint)
                self.assertFalse(tool.annotations.destructive_hint)
                self.assertFalse(tool.annotations.open_world_hint)
            self.assertIn("level", tools["list_projects"].input_schema["properties"])
            self.assertIn("project_id", tools["get_project"].input_schema["required"])
            all_projects = await session.call_tool("list_projects", {})
            self.assertFalse(all_projects.is_error)
            self.assertEqual(len(all_projects.structured_content["result"]), 3)
            advanced = await session.call_tool("list_projects", {"level": "advanced"})
            self.assertFalse(advanced.is_error)
            self.assertEqual(advanced.structured_content["result"][0]["id"], "agent-harness")
            selected = await session.call_tool("get_project", {"project_id": "csv-quality"})
            self.assertFalse(selected.is_error)
            # SDK returns dictionary-shaped outputs directly.
            self.assertEqual(selected.structured_content["id"], "csv-quality")
            for name, args in (
                ("get_project", {"project_id": "../example"}),
                ("get_project", {"project_id": "not-a-project"}),
                ("list_projects", {"level": "unknown"}),
                ("get_project", {}),
            ):
                with self.subTest(name=name, args=args):
                    invalid = await session.call_tool(name, args)
                    self.assertTrue(invalid.is_error)
            again = await session.call_tool("list_projects", {})
            self.assertEqual(again.structured_content, all_projects.structured_content)

    async def test_in_memory(self):
        await self.exercise(Client(server, read_timeout_seconds=5))

    async def test_real_stdio_subprocess(self):
        params = StdioServerParameters(command=sys.executable, args=[str(STARTER / "server.py")], env={})
        await self.exercise(Client(params, read_timeout_seconds=5))


if __name__ == "__main__":
    unittest.main()
