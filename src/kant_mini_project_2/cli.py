import argparse
import asyncio

from dotenv import load_dotenv

from .application.graph import build_graph
from .application.resume import screen_resume
from .infrastructure.notion.publisher import publish_notion
from .infrastructure.resume import read_resume_facts
from .infrastructure.reviews import make_reviewer
from .infrastructure.salary.client import request_salary_check


def main():
    parser = argparse.ArgumentParser(description="채용 서류 심사")
    parser.add_argument(
        "--publish-notion",
        action="store_true",
        help="심사 종료 후 채용 대시보드에 카드 한 건 생성",
    )
    args = parser.parse_args()
    asyncio.run(run_screening(publish=args.publish_notion))


async def run_screening(*, publish: bool):
    load_dotenv()
    graph = build_graph(make_reviewer(), publish=publish_notion if publish else None)
    print("Langfuse 인증 성공")
    target_role = input("지원 직무 : ").strip()
    facts = await screen_resume(
        "resume_test.pdf",
        read_facts=read_resume_facts,
        check_salary=request_salary_check,
    )

    initial_state = {
        "applicant_name": facts["applicant_name"],
        "target_role": target_role,
        "years_of_exp": facts["years_of_exp"],
        "resume_facts": facts,
    }

    result = await graph.ainvoke(initial_state)

    print("\n===== 지원자 정보 =====")
    print(f"이 름 : {result['applicant_name']}")
    print(f"지원 직무 : {result['target_role']}")
    print(f"총 경력 : {result['years_of_exp']}년")

    print("\n===== 연봉 검증 =====")
    print(result["resume_facts"]["salary_check"])

    print("\n===== 실무 리드 평가 =====")
    print(result["tech_review"]["text"])

    print("\n===== HR 담당관 평가 =====")
    print(result["hr_review"]["text"])

    print("\n===== 채용 담당관 평가 =====")
    print(result["final_review"]["text"])

    print("\n===== 최종 결과 =====")
    print(f"재심 횟수 : {result.get('reconciliation_attempts', 0)}회")
    print(f"합의 여부 : {result['is_consensus']}")
    print(f"최종 판정 : {result['final_decision'] or '미정'}")

    print("\n===== 면접 질문 =====")
    for i, question in enumerate(result["interview_questions"], 1):
        print(f"{i}, {question}\n")

    if result.get("notion_url"):
        print(f"Notion 심사 카드 : {result['notion_url']}")
