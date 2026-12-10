import asyncio
from dotenv import load_dotenv
from langgraph.graph import StateGraph, START, END
from langchain.chat_models import init_chat_model
from langfuse import get_client
from langfuse.langchain import CallbackHandler
from langchain_core.prompts import ChatPromptTemplate
from langchain_core.output_parsers import StrOutputParser
from src.resume_extractor import screen_resume
from src.state import CandidateScreeningState
from pydantic import BaseModel
from src.enum import DecisionStatus

TARGET_LABEL = "latest" # 변경을 통해서 버전별 비교 가능

load_dotenv()

# 프롬프트 제어용 SDK 클라이언트
langfuse = get_client()
is_authenticated = langfuse.auth_check()

print(f"langfuse Auth Check : {is_authenticated}")
assert is_authenticated, "Langfuse API Key 또는 BASE_URL을 확인하세요"

# LangChain / LangGraph 자동 트레이싱용 CallbackHandler
langfuse_handler = CallbackHandler()

def build_review_chain(prompt_name : str, output_schema : str = None):
    lf_prompt = langfuse.get_prompt(
        name = prompt_name,
        label = TARGET_LABEL,
        type="chat",
        cache_ttl_seconds=0, # 변경사항을 즉시 확인
    )

    lc_prompt = ChatPromptTemplate.from_messages(lf_prompt.get_langchain_prompt())
    lc_prompt.metadata = {"langfuse_prompt" : lf_prompt}

    # langfuse config 파라미터 주입하여 LCEL 체인 조립

    model = init_chat_model (
        model_provider=lf_prompt.config.get("model_provider", "openai"),
        model=lf_prompt.config.get("model", "gpt-6-luna"),
        reasoning_effort=lf_prompt.config.get("reasoning_effort", "low"),
    )
    if output_schema:
        return lc_prompt | model.with_structured_output(output_schema)
    else :
        return lc_prompt | model | StrOutputParser()

def tech_node(state : CandidateScreeningState):
    
    chain = build_review_chain("tech_reader")
    
    review = chain.invoke(
        {
            "applicant_name" : state['applicant_name'],
            "target_role" : state['target_role'],
            "years_of_exp" : state['years_of_exp'],
            "resume_facts" : state['resume_facts'],
            "hr_review" : state.get("hr_review") or "아직 없음",
            "conflict_reasons" : state.get("conflict_reasons") or [],
            "reconciliation_attempts" : state.get("reconciliation_attempts") or 0,
        },
        config = {"callbacks" : [langfuse_handler]}
    )
    
    return {"tech_review" : {"text" : review}}
    
def hr_node(state : CandidateScreeningState):
    chain = build_review_chain("hr_reader")
    
    review = chain.invoke(
        {
            "applicant_name" : state['applicant_name'],
            "target_role" : state['target_role'],
            "years_of_exp" : state['years_of_exp'],
            "resume_facts" : state['resume_facts'],
            "tech_review" : state.get("tech_review") or "아직 없음",
            "conflict_reasons" : state.get("conflict_reasons") or [],
            "reconciliation_attempts" : state.get("reconciliation_attempts") or 0,
        },
        config = {"callbacks" : [langfuse_handler]}
    )
    
    return {"hr_review" : {"text" : review}}
    
class chair_review(BaseModel):
    is_consensus: bool
    final_decision : DecisionStatus | None
    text: str
    conflict_reasons: list[str]
    
def hiring_chair_node(state : CandidateScreeningState):
    chain = build_review_chain("hiring_chair", chair_review)
    
    review = chain.invoke(
        {
            "applicant_name" : state['applicant_name'],
            "target_role" : state['target_role'],
            "years_of_exp" : state['years_of_exp'],
            "resume_facts" : state['resume_facts'],
            "hr_review" : state.get("hr_review") or "아직 없음",
            "tech_review" : state.get("tech_review") or "아직 없음",
            "conflict_reasons" : state.get("conflict_reasons") or [],
            "reconciliation_attempts" : state.get("reconciliation_attempts") or 0
        },
        config = {"callbacks" : [langfuse_handler]}
    )
    
    is_consensus = review.is_consensus and review.final_decision is not None
    return {
        "final_review" : {"text" : review.text},
        "is_consensus" : is_consensus,
        "final_decision" : review.final_decision,
        "conflict_reasons" : review.conflict_reasons
    }

def route_by_chair(state: CandidateScreeningState):
    attempts = state.get("reconciliation_attempts" ) or 0
    if attempts >= 2:
        return "finish"
    else :
        if state['is_consensus']:
            return 'finish'
        else :
            return 'retry'

def retry_node(state: CandidateScreeningState):
    attempts = state.get("reconciliation_attempts" ) or 0
    return {"reconciliation_attempts" : attempts + 1}

builder = StateGraph(CandidateScreeningState)
builder.add_node("tech_node", tech_node)
builder.add_node("hr_node", hr_node)
builder.add_node("hiring_chair_node", hiring_chair_node)
builder.add_node("retry", retry_node)
builder.add_edge(START, "tech_node")
builder.add_edge("tech_node", "hr_node")
builder.add_edge("hr_node", "hiring_chair_node")
builder.add_edge("retry", "tech_node")
builder.add_conditional_edges(
    "hiring_chair_node",
    route_by_chair,
    {
        "finish" : END,
        "retry" : "retry"
    }
)


# builder.add_edge("hiring_chair_node", END)
graph = builder.compile()


if __name__ == "__main__":
    target_role = input("지원 직무 : ").strip()
    facts = asyncio.run(screen_resume("resume_test.pdf"))
    
    initial_state = {
        "applicant_name" : facts['applicant_name'],
        "target_role" : target_role,
        "years_of_exp" : facts['years_of_exp'],
        "resume_facts" : facts
    }
    
    print(graph.invoke(initial_state))
    
