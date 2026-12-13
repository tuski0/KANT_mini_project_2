from kant_mini_project_2.infrastructure.notion.publisher import build_notion_content

if __name__ == "__main__":
    test_state = {
        "applicant_name": "김가온",
        "target_role": "백엔드 개발자",
        "years_of_exp": 3,
        "resume_facts": {"salary_check": {"status": "부합"}},
        "tech_review": {"text": "API 성능 개선 경험 보유"},
        "hr_review": {"text": "연봉 밴드 부합"},
        "final_review": {"text": "추가 자료 확인 필요"},
        "is_consensus": True,
        "final_decision": None,
        "reconciliation_attempts": 0,
        "interview_questions": [
            "API 성능을 어떻게 개선했나요?",
            "동시성 문제를 어떻게 해결했나요?",
            "협업 경험을 설명해 주세요.",
        ],
    }

    print(build_notion_content(test_state))
