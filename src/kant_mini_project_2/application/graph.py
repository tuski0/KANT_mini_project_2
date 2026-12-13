from langgraph.graph import END, START, StateGraph

from ..domain.screening import ChairReview
from .state import CandidateScreeningState


def route_by_chair(state: CandidateScreeningState):
    if state["is_consensus"] or (state.get("reconciliation_attempts") or 0) >= 2:
        return "finish"
    return "retry"


def retry_node(state: CandidateScreeningState):
    return {"reconciliation_attempts": (state.get("reconciliation_attempts") or 0) + 1}


def review_inputs(state: CandidateScreeningState, *previous_reviews: str):
    inputs = {
        "applicant_name": state["applicant_name"],
        "target_role": state["target_role"],
        "years_of_exp": state["years_of_exp"],
        "resume_facts": state["resume_facts"],
        "conflict_reasons": state.get("conflict_reasons") or [],
        "reconciliation_attempts": state.get("reconciliation_attempts") or 0,
    }
    for key in previous_reviews:
        inputs[key] = state.get(key) or "아직 없음"
    return inputs


def build_graph(review, *, publish=None):
    """실제 모델과 테스트용 모델에 같은 심사 흐름을 적용한다."""

    def tech_node(state: CandidateScreeningState):
        text = review("tech_reader", review_inputs(state, "hr_review"))
        return {"tech_review": {"text": text}}

    def hr_node(state: CandidateScreeningState):
        text = review("hr_reader", review_inputs(state, "tech_review"))
        return {"hr_review": {"text": text}}

    def hiring_chair_node(state: CandidateScreeningState):
        inputs = review_inputs(state, "tech_review", "hr_review")
        result = review("hiring_chair", inputs, ChairReview)
        return {
            "final_review": {"text": result.text},
            "is_consensus": result.is_consensus,
            "final_decision": result.final_decision,
            "conflict_reasons": result.conflict_reasons,
            "interview_questions": result.interview_questions,
        }

    builder = StateGraph(CandidateScreeningState)
    builder.add_node("tech_node", tech_node)
    builder.add_node("hr_node", hr_node)
    builder.add_node("hiring_chair_node", hiring_chair_node)
    builder.add_node("retry", retry_node)
    builder.add_edge(START, "tech_node")
    builder.add_edge("tech_node", "hr_node")
    builder.add_edge("hr_node", "hiring_chair_node")
    builder.add_edge("retry", "tech_node")
    finish = END
    if publish is not None:
        builder.add_node("publish_notion", publish)
        builder.add_edge("publish_notion", END)
        finish = "publish_notion"
    builder.add_conditional_edges(
        "hiring_chair_node", route_by_chair, {"finish": finish, "retry": "retry"}
    )
    return builder.compile()
