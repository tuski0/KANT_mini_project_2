from dotenv import load_dotenv
from src.state import CandidateScreeningState
from langchain.chat_models import init_chat_model
from langgraph.graph import StateGraph, START, END
from langfuse import get_client
from langfuse.langchain import CallbackHandler
from langchain_core.prompts import ChatPromptTemplate
from langchain_core.output_parsers import StrOutputParser

TARGET_LABEL = "latest" # 변경을 통해서 버전별 비교 가능

load_dotenv()

# 프롬프트 제어용 SDK 클라이언트
langfuse = get_client()
is_authenticated = langfuse.auth_check()

print(f"langfuse Auth Check : {is_authenticated}")
assert is_authenticated, "Langfuse API Key 또는 BASE_URL을 확인하세요"

# LangChain / LangGraph 자동 트레이싱용 CallbackHandler
langfuse_handler = CallbackHandler()

class ReviewState(CandidateScreeningState):
    chair_review: str  # 위원장 응답 원문


def run_review(prompt_name: str, state: ReviewState) -> str:
    lf_prompt = langfuse.get_prompt(
        name=prompt_name,
        label=TARGET_LABEL,
        type="chat",
        cache_ttl_seconds=0,
    )
    lc_prompt = ChatPromptTemplate.from_messages(lf_prompt.get_langchain_prompt())
    lc_prompt.metadata = {"langfuse_prompt": lf_prompt}

    model = init_chat_model(
        model_provider=lf_prompt.config.get("model_provider", "openai"),
        model=lf_prompt.config.get("model", "gpt-6-luna"),
        reasoning_effort=lf_prompt.config.get("reasoning_effort", "low"),
    )
    chain = lc_prompt | model | StrOutputParser()

    # 첫 검토 때 없는 값만 기본값으로 채운다. 기존 state는 건드리지 않는다.
    inputs = {
        "hr_review": "아직 없음",
        "conflict_reasons": [],
        "reconciliation_attempts": 0,
        **state,
    }
    return chain.invoke(inputs, config={"callbacks": [langfuse_handler]})


def review_tech(state: ReviewState):
    return {"tech_review": {"text": run_review("tech_reader", state)}}


def review_hr(state: ReviewState):
    return {"hr_review": {"text": run_review("hr_reader", state)}}


def review_chair(state: ReviewState):
    return {"chair_review": run_review("hiring_chair", state)}


builder = StateGraph(ReviewState)
builder.add_node("tech", review_tech)
builder.add_node("hr", review_hr)
builder.add_node("chair", review_chair)
builder.add_edge(START, "tech")
builder.add_edge("tech", "hr")
builder.add_edge("hr", "chair")
builder.add_edge("chair", END)
graph = builder.compile()


if __name__ == "__main__":
    result = graph.invoke({
        "applicant_name": "가상 지원자",
        "target_role": "Python 개발자",
        "years_of_exp": 1,
        "resume_facts": {"project": "학습용 API 개발"},
    })
    print(result["chair_review"])
