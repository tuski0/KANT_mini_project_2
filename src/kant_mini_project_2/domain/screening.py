from enum import StrEnum

from pydantic import BaseModel, Field


class DecisionStatus(StrEnum):
    PASS = "PASS"
    FAIL = "FAIL"
    CONDITIONAL_PASS = "CONDITIONAL_PASS"


class ProjectFact(BaseModel):
    name: str
    contribution: str | None
    result: str | None


class ResumeFacts(BaseModel):
    applicant_name: str
    years_of_exp: int | None
    expected_salary: int | None
    education: list[str]
    skills: list[str]
    work_experience: list[str]
    projects: list[ProjectFact]


class ChairReview(BaseModel):
    is_consensus: bool
    final_decision: DecisionStatus | None
    text: str
    conflict_reasons: list[str]
    interview_questions: list[str] = Field(
        min_length=3, max_length=3, description="지원자 맞춤형 면접 질문 3가지"
    )
