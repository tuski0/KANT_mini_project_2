import operator  # 충돌 사유를 누적 할 때 사용
from typing import Annotated, TypedDict

from ..domain.screening import DecisionStatus


class CandidateScreeningState(TypedDict):
    applicant_name: str  # 지원자 이름
    target_role: str  # 지원 직무
    years_of_exp: int | None  # 경력
    resume_facts: dict  # 추출된 경력/학력
    tech_review: dict  # 실무팀 평가 의견
    hr_review: dict  # 인사팀 평가 의견
    final_review: dict  # 최종 평가
    conflict_reasons: Annotated[list, operator.add]  # 평가 불일치 사유
    reconciliation_attempts: int
    is_consensus: bool  # 합의 도달 여부
    final_decision: DecisionStatus | None  # 최종 합의 판정
    interview_questions: list  # 맞춤형 면접 질문 리스트
    notion_url: str  # Notion 발행 URL
