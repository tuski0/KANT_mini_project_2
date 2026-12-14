import asyncio
import json
import os
from urllib.parse import urlparse

from dotenv import load_dotenv
from fastmcp import Client



def create_notion_client() -> Client:
    load_dotenv()
    return Client(
        os.environ["NOTION_MCP_URL"],
        auth="oauth",
        init_timeout=300,
    )


def _created_page_url(result) -> str:
    """구조화된 응답과 JSON 텍스트에서 생성된 페이지의 URL만 읽는다."""
    payload = result.structured_content
    if not payload:
        for block in result.content:
            if block.type == "text":
                try:
                    payload = json.loads(block.text)
                    break
                except json.JSONDecodeError:
                    continue

    if isinstance(payload, dict):
        pages = payload.get("pages", payload.get("results", [payload]))
    else:
        pages = payload
    if isinstance(pages, list) and len(pages) == 1 and isinstance(pages[0], dict):
        url = pages[0].get("url")
        if isinstance(url, str):
            parsed = urlparse(url)
            if (
                parsed.scheme == "https"
                and parsed.hostname
                in {
                    "notion.so",
                    "www.notion.so",
                    "app.notion.com",
                    "www.notion.com",
                    "notion.com",
                }
                and parsed.path.strip("/")
            ):
                return url
    raise RuntimeError(
        "생성된 페이지 URL을 확인할 수 없습니다. 재시도 전에 채용 대시보드를 확인하세요."
    )


async def create_notion_page(title: str, content: str) -> str:
    client = create_notion_client()
    parent_id = os.environ["NOTION_PARENT_PAGE_ID"].strip()
    if not parent_id:
        raise ValueError("NOTION_PARENT_PAGE_ID를 설정하세요.")
    async with client:
        result = await client.call_tool(
            "notion-create-pages",
            {
                "parent": {"page_id": parent_id},
                "pages": [{"properties": {"title": title}, "content": content}],
            },
        )
        return _created_page_url(result)


async def test_notion_connection() -> None:
    async with create_notion_client() as client:
        # Notion MCP에서 ping 대신 실제로 필요한 도구 목록을 조회한다.
        tools = await client.list_tools()
        print(f"Notion MCP 연결 성공 (도구 {len(tools)}개)")
        for tool in tools:
            print(f"- {tool.name}")
            


if __name__ == "__main__":
    asyncio.run(test_notion_connection())
