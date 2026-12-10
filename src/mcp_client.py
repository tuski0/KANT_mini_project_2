import asyncio
from mcp.client.streamable_http import streamable_http_client
from mcp.client.session import ClientSession

SERVER_URL = "http://127.0.0.1:8001/mcp"

async def request_salary_check(years_of_exp : int, expected_salary : int) -> dict:
    async with streamable_http_client(SERVER_URL) as (read_stream, write_stream):
        async with ClientSession(read_stream, write_stream) as session:
            await session.initialize()
            result = await session.call_tool(
                "check_salary",
                arguments={
                    "years_of_exp" : years_of_exp,
                    "expected_salary" : expected_salary,
                },
            )
            if result.is_error or result.structured_content is None:
                raise RuntimeError("연봉 MCP 응답을 받지 못했습니다.")
            return result.structured_content
            
            
            
    
            