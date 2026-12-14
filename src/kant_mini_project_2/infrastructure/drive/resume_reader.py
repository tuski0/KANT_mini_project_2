import base64
import asyncio
import json
from fastmcp import Client
from .client import create_drive_client
from ..resume import load_resume_text_from_bytes, extract_resume_facts
from .client import create_drive_client

async def search_resume_files(client: Client) -> list[dict]:
    result = await client.call_tool(
        "search_files",
        {
            "query":(
                "title contains 'resume_test' "
                "and mimeType = 'application/pdf' "
                "and trashed = false"
            ),
            "pageSize": 10,
            "excludeContentSnippets" : True,
        },
    )
    
    if result.structured_content is None:
        raise RuntimeError("Drive 검색 응답을 확인할 수 없습니다.")
    
    return result.structured_content.get("files", [])

async def download_resume_pdf(
    client: Client,
    file_id: str,
) -> bytes:
    
    result = await client.call_tool(
        "download_file_content",
        {
            "fileId": file_id,
        },
    )
    
    if result.structured_content is None:
        raise RuntimeError("PDF 다운로드 응답을 확인할 수 없습니다.")
    
    content = result.structured_content.get("content")
    
    if not content:
        raise RuntimeError("PDF 내용이 비어 있습니다.")
    
    pdf_bytes = base64.b64decode(content, validate=True)
    
    if not pdf_bytes.startswith(b"%PDF-"):
        raise ValueError("PDF 형식의 파일이 아닙니다.")

    return pdf_bytes


async def read_drive_resume_facts(
    client: Client,
    file_id: str,
) -> dict:
    pdf_bytes = await download_resume_pdf(client)
    
    resume_text = load_resume_text_from_bytes(pdf_bytes)
    
    if not resume_text.strip():
        raise ValueError("이력서에서 텍스트를 추출할 수 없음")
    
    facts = await asyncio.to_thread(
        extract_resume_facts,
        resume_text,
    )
    
    return facts

async def test_search_resume():

    async with create_drive_client() as client:

        files = await search_resume_files(client)

        print(f"검색된 이력서 : {len(files)}개")

        matches = [
            file for file in files
            if file["title"] == "resume_test.pdf"
        ]

        if len(matches) != 1:
            print("대상 파일을 하나로 특정할 수 없습니다.")
            return

        file = matches[0]

        print(f"파일명 : {file['title']}")
        print(f"파일 형식 : {file['mimeType']}")

        pdf_bytes = await download_resume_pdf(
            client,
            file["id"],
        )

        print(f"데이터 타입 : {type(pdf_bytes)}")
        print(f"파일 크기 : {len(pdf_bytes)} bytes")
        print(f"파일 헤더 : {pdf_bytes[:5]}")
        
        facts = await read_drive_resume_facts(
            client,
            file["id"],
        )

        print("\n===== 이력서 추출 결과 =====")

        print(
            json.dumps(
                facts,
                ensure_ascii=False,
                indent=4,
            )
        )
            
if __name__ == "__main__":
    asyncio.run(test_search_resume())