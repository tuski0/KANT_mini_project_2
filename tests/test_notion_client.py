import unittest
from contextlib import redirect_stdout
from io import StringIO
from types import SimpleNamespace
from unittest.mock import AsyncMock, MagicMock, patch

from mcp.shared.exceptions import MCPError

from kant_mini_project_2.infrastructure.notion import client


class NotionConnectionTests(unittest.IsolatedAsyncioTestCase):
    async def test_discovery_without_ping(self):
        session = MagicMock()
        session.ping = AsyncMock(
            side_effect=MCPError(code=-32601, message="Method not found")
        )
        session.list_tools = AsyncMock(
            return_value=[SimpleNamespace(name="notion-fetch")]
        )
        connection = MagicMock()
        connection.__aenter__.return_value = session
        output = StringIO()
        with (
            patch.object(client, "create_notion_client", return_value=connection),
            redirect_stdout(output),
        ):
            await client.test_notion_connection()
        session.list_tools.assert_awaited_once()
        session.ping.assert_not_awaited()
        self.assertIn("notion-fetch", output.getvalue())
