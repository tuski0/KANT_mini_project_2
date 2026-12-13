import os
import unittest
from unittest.mock import patch

from fastmcp import Client, FastMCP

from kant_mini_project_2.infrastructure.notion import client, publisher

URL = "https://app.notion.com/p/" + "a" * 32
STATE = {
    "applicant_name": "테스트",
    "target_role": "개발",
    "years_of_exp": None,
    "resume_facts": {"salary_check": {"status": "부합"}},
    "tech_review": {"text": "기술 의견"},
    "hr_review": {"text": "인사 의견"},
    "final_review": {"text": "추가 확인"},
    "is_consensus": True,
    "final_decision": None,
    "interview_questions": ["A", "B", "C"],
}


class PublishTests(unittest.IsolatedAsyncioTestCase):
    async def publish(self, response):
        server = FastMCP("local-test")
        calls = []

        @server.tool(name="notion-create-pages")
        def create_pages(parent: dict, pages: list[dict]):
            calls.append((parent, pages))
            return response

        with (
            patch.dict(os.environ, NOTION_PARENT_PAGE_ID="test-parent"),
            patch.object(client, "create_notion_client", return_value=Client(server)),
        ):
            result = await publisher.publish_notion(STATE)
        self.assertEqual(result, {"notion_url": URL})
        self.assertEqual(len(calls), 1)
        parent, pages = calls[0]
        self.assertEqual(parent, {"page_id": "test-parent"})
        self.assertEqual(len(pages), 1)
        self.assertEqual(pages[0]["properties"]["title"], "테스트 - 개발")
        for text in [
            "부합",
            "미정",
            "미기재",
            "기술 의견",
            "인사 의견",
            "추가 확인",
            "3. C",
        ]:
            self.assertIn(text, pages[0]["content"])

    async def test_local_mcp(self):
        await self.publish({"pages": [{"url": URL}]})

    async def test_json_text(self):
        await self.publish('{"results":[{"url":"' + URL + '"}]}')

    async def test_missing_url(self):
        with self.assertRaisesRegex(RuntimeError, "대시보드"):
            await self.publish({"pages": []})

    async def test_existing_url(self):
        with patch.object(publisher, "create_notion_page") as create:
            result = await publisher.publish_notion({**STATE, "notion_url": URL})
            create.assert_not_awaited()
            self.assertEqual(result, {"notion_url": URL})
