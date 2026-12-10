import asyncio
from langchain.chat_models import init_chat_model
from pydantic import BaseModel
from src.resume_loader import load_resume_text
from src.mcp_client import request_salary_check



class ResumeFacts(BaseModel):
    applicant_name : str
    years_of_exp : int | None
    expected_salary: int | None
    projects : list[str]
    
def extract_resume_facts(resume_text: str) -> dict:
    model = init_chat_model(
        model_provider="openai",
        model="gpt-6-luna",
    )

    extractor = model.with_structured_output(ResumeFacts)
    
    facts = extractor.invoke(
        "이력서에 명시된 이름, 희망 직무, 총 경력, 희망 연봉, 프로젝트를 추출하세요."
        "희망 연봉은 만원 단위 정수로 반환하세요"
        "경력이나 연봉이 없으면 null, 프로젝트가 없으면 빈 리스트를 반환하세요\n\n"
        f"{resume_text}"
    )
    return facts.model_dump()

async def screen_resume(pdf_path : str) -> dict :
    facts = extract_resume_facts(load_resume_text(pdf_path)) # 이력서에 추출한 값을 fact에 담음
    years = facts['years_of_exp'] # fact에 담긴 지원자의 총 경력
    salary = facts['expected_salary'] # fact에 담긴 지원자의 희망 연봉
    
    if years is None or salary is None:
        return {**facts, "salary_check" : {"status" : "확인 필요"}} 
        # 총 경력이나, 희망 연봉이 비어 있는 경우에 확인이 필요하다고 반환
    
    # # 연봉 MCP에 연차와 희망 연봉을 넘기고, 응답을 salary_check에 붙인다
    salary_check = await request_salary_check(years, salary)
    return {**facts, "salary_check":salary_check}
    

if __name__ == "__main__":
    print(asyncio.run(screen_resume("resume_test.pdf")))