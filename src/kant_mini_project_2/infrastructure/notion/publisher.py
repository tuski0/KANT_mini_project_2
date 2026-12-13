from ...application.state import CandidateScreeningState
from .client import create_notion_page


def build_notion_content(state: CandidateScreeningState) -> str:
    decision = state.get("final_decision") or "미정"
    consensus = "합의" if state["is_consensus"] else "미합의"
    attempts = state.get("reconciliation_attempts", 0)

    years = state["years_of_exp"]
    experience = f"{years}년" if years is not None else "미기재"
    salary = (
        state.get("resume_facts", {}).get("salary_check", {}).get("status", "확인 필요")
    )
    question = "\n".join(
        f"{i}. {question}" for i, question in enumerate(state["interview_questions"], 1)
    )

    content = f"""
# 채용 서류 심사 결과

## 지원자 정보

- 지원자 이름 : {state["applicant_name"]}
- 지원 직무 : {state["target_role"]}
- 총 경력 : {experience}

## 최종 심사 결과

<table header-row="true">
<tr><td>최종 판정</td><td>합의 여부</td><td>재심 횟수</td><td>연봉 밴드</td></tr>
<tr><td>{decision}</td><td>{consensus}</td><td>{attempts}회</td><td>{salary}</td></tr>
</table>

## 실무 리드 평가
{state["tech_review"]["text"]}

## HR 담당관 평가
{state["hr_review"]["text"]}

## 채용 위원장 평가
{state["final_review"]["text"]}

## 맞춤형 면접 질문
{question}
"""

    return content.strip()


async def publish_notion(state: CandidateScreeningState) -> dict[str, str]:
    """심사 카드 한 건을 발행하고 LangGraph에 반영할 상태를 반환한다."""
    if state.get("notion_url"):
        return {"notion_url": state["notion_url"]}
    title = f"{state['applicant_name']} - {state['target_role']}"
    url = await create_notion_page(title, build_notion_content(state))
    return {"notion_url": url}
