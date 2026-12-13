import unittest
from unittest.mock import AsyncMock

from pydantic import ValidationError

from kant_mini_project_2.application.graph import build_graph
from kant_mini_project_2.application.resume import screen_resume
from kant_mini_project_2.domain.salary import check_salary
from kant_mini_project_2.domain.screening import ChairReview
from kant_mini_project_2.infrastructure.notion.publisher import build_notion_content


class ScreeningTests(unittest.IsolatedAsyncioTestCase):
    def test_salary(self):
        for salary, status in [
            (3999, "하한 미달"),
            (4000, "부합"),
            (5500, "부합"),
            (5501, "초과"),
        ]:
            self.assertEqual(check_salary(3, salary)["status"], status)

    async def test_missing_salary(self):
        lookup = AsyncMock()
        result = await screen_resume(
            "sample.pdf",
            read_facts=lambda _: {"years_of_exp": 3, "expected_salary": None},
            check_salary=lookup,
        )
        lookup.assert_not_awaited()
        self.assertEqual(result["salary_check"]["status"], "확인 필요")

    def test_question_count(self):
        for n in (0, 2, 4):
            with self.assertRaises(ValidationError):
                ChairReview(
                    is_consensus=True,
                    final_decision=None,
                    text="미정",
                    conflict_reasons=[],
                    interview_questions=["질문"] * n,
                )

    async def test_graph_and_preview(self):
        for rounds, consensus in [(1, True), (2, True), (3, False)]:
            with self.subTest(rounds=rounds):
                await self.check_flow(rounds, consensus)

    async def check_flow(self, rounds, consensus):
        calls = []

        def review(name, inputs, schema=None):
            calls.append(name)
            if name == "tech_reader":
                self.assertEqual(
                    inputs["hr_review"],
                    {"text": "인사"}
                    if inputs["reconciliation_attempts"]
                    else "아직 없음",
                )
                return "기술"
            self.assertEqual(inputs["tech_review"]["text"], "기술")
            if name == "hr_reader":
                return "인사"
            agreed = consensus and inputs["reconciliation_attempts"] == rounds - 1
            return schema(
                is_consensus=agreed,
                final_decision=None,
                text="추가 확인",
                conflict_reasons=[] if agreed else ["충돌"],
                interview_questions=["A", "B", "C"],
            )

        url = "https://app.notion.com/p/" + "a" * 32
        publish = AsyncMock(return_value={"notion_url": url})
        result = await build_graph(review, publish=publish).ainvoke(
            {
                "applicant_name": "테스트",
                "target_role": "개발",
                "years_of_exp": 3,
                "resume_facts": {},
            }
        )
        publish.assert_awaited_once()
        card = publish.await_args.args[0]
        self.assertEqual(card["final_review"]["text"], "추가 확인")
        self.assertEqual(card.get("reconciliation_attempts", 0), rounds - 1)
        self.assertEqual(result["notion_url"], url)
        self.assertEqual(calls, ["tech_reader", "hr_reader", "hiring_chair"] * rounds)
        self.assertEqual(result["is_consensus"], consensus)
        self.assertEqual(result.get("reconciliation_attempts", 0), rounds - 1)
        preview = build_notion_content(result)
        self.assertIn("미정", preview)
        self.assertIn("1. A\n2. B\n3. C", preview)

    def test_default_graph_does_not_publish(self):
        self.assertNotIn("publish_notion", build_graph(None).nodes)
