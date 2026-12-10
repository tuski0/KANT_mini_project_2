from typing import TypedDict, List
from dotenv import load_dotenv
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

lf_prompt = langfuse.get_prompt(
    name = "tech_reader",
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

chain = lc_prompt | model | StrOutputParser()

