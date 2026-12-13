from langchain.chat_models import init_chat_model
from langchain_core.output_parsers import StrOutputParser
from langchain_core.prompts import ChatPromptTemplate
from langfuse import get_client
from langfuse.langchain import CallbackHandler

TARGET_LABEL = "latest"


def make_reviewer():
    langfuse = get_client()
    if not langfuse.auth_check():
        raise RuntimeError("Langfuse API Key 또는 BASE_URL을 확인하세요")
    handler = CallbackHandler()

    def review(prompt_name, inputs, output_schema=None):
        chain = build_review_chain(langfuse, prompt_name, output_schema)
        return chain.invoke(inputs, config={"callbacks": [handler]})

    return review


def build_review_chain(langfuse, prompt_name: str, output_schema=None):
    lf_prompt = langfuse.get_prompt(
        name=prompt_name,
        label=TARGET_LABEL,
        type="chat",
        cache_ttl_seconds=0,  # 변경사항을 즉시 확인
    )

    lc_prompt = ChatPromptTemplate.from_messages(lf_prompt.get_langchain_prompt())
    lc_prompt.metadata = {"langfuse_prompt": lf_prompt}

    # langfuse config 파라미터 주입하여 LCEL 체인 조립

    model = init_chat_model(
        model_provider=lf_prompt.config.get("model_provider", "openai"),
        model=lf_prompt.config.get("model", "gpt-6-luna"),
        reasoning_effort=lf_prompt.config.get("reasoning_effort", "low"),
    )
    if output_schema:
        return lc_prompt | model.with_structured_output(output_schema)
    else:
        return lc_prompt | model | StrOutputParser()
