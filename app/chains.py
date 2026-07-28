from langchain_ollama import ChatOllama
from app.config import OLLAMA_BASE_URL, OLLAMA_MODEL
from app.prompts import reply_prompt, gatekeeper_prompt

_llm: ChatOllama | None = None
reply_chain = None
gatekeeper_chain = None


def init_chains():
    global _llm, reply_chain, gatekeeper_chain
    _llm = ChatOllama(
        base_url=OLLAMA_BASE_URL,
        model=OLLAMA_MODEL,
        temperature=0.7,
        num_predict=512,
    )
    reply_chain = reply_prompt | _llm
    gatekeeper_chain = gatekeeper_prompt | _llm
