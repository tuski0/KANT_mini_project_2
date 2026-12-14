from langchain.chat_models import init_chat_model
from langchain_community.document_loaders import PyMuPDFLoader
import pymupdf
from ..domain.screening import ResumeFacts


def load_resume_text(pdf_path: str) -> str:
    pages = PyMuPDFLoader(file_path=pdf_path).load()
    return "\n".join(page.page_content for page in pages)

def load_resume_text_from_bytes(pdf_bytes: bytes) -> str:
    
    with pymupdf.open(
        stream=pdf_bytes,
        filetype="pdf"
    ) as doc:
        return "\n".join(
            page.get_text().strip()
            for page in doc
        )


def extract_resume_facts(resume_text: str) -> dict:
    model = init_chat_model(
        model_provider="openai",
        model="gpt-6-luna",
    )

    extractor = model.with_structured_output(ResumeFacts)

    facts = extractor.invoke(
        """
    이력서에서 다음 정보를 추출하세요
    1. 지원자 이름
    2. 총 경력
    3. 희망 연봉 ( 만원 단위 정수 )
    4. 학력
    5. 보유 기술
    6. 회사별 경력 및 담당 업무
    7. 프로젝트별 정보
        - name : 프로젝트 이름
        - contribution: 지원자가 직접 수행한 업무
        - result : 프로젝트 성과 및 검증 결과

    주의 사항
    - 이력서에 명시된 사실만 추출하세요.
    - 수치로 표현된 성과는 원문의 수치를 유지하세요.
    - 확인할 수 없는 정보는 추출하지 마세요.
    - 없는 선택적 단일 값은 null로 반환하세요.
    - 없는 리스트 항목은 빈 리스트로 반환하세요.

    이력서 원문

    """
        f"{resume_text}"
    )

    return facts.model_dump()


def read_resume_facts(pdf_path: str) -> dict:
    return extract_resume_facts(load_resume_text(pdf_path))
