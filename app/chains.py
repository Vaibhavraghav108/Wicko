from langchain_ollama import ChatOllama
from app.config import OLLAMA_BASE_URL, OLLAMA_MODEL
from app.prompts import reply_prompt, gatekeeper_prompt

reply_llm: ChatOllama | None = None
gatekeeper_llm: ChatOllama | None = None
reply_chain = None
gatekeeper_chain = None


def init_chains():
    global reply_llm, gatekeeper_llm, reply_chain, gatekeeper_chain
    reply_llm = ChatOllama(
        base_url=OLLAMA_BASE_URL,
        model=OLLAMA_MODEL,
        temperature=0.85,
        num_predict=300,
    )
    gatekeeper_llm = ChatOllama(
        base_url=OLLAMA_BASE_URL,
        model=OLLAMA_MODEL,
        temperature=0.1,
        num_predict=10,
    )
    reply_chain = reply_prompt | reply_llm
    gatekeeper_chain = gatekeeper_prompt | gatekeeper_llm
