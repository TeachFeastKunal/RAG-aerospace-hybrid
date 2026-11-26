from langchain_nvidia_ai_endpoints import ChatNVIDIA
from langchain_core.prompts import ChatPromptTemplate
from langchain_core.output_parsers import StrOutputParser

from src.config import (
    NVIDIA_API_KEY,
    LLM_MODEL,
    LLM_TEMPERATURE,
    LLM_MAX_TOKENS,
)

def get_rag_chain():
    llm = ChatNVIDIA(
        model=LLM_MODEL,
        nvidia_api_key=NVIDIA_API_KEY,
        temperature=LLM_TEMPERATURE,
        max_completion_tokens=LLM_MAX_TOKENS,
    )

    prompt = ChatPromptTemplate.from_messages([
        (
            "system",
            "You are an aerospace engineering and deep-space systems tutor. "
            "Answer accurately using ONLY the provided context. "
            "The context may cover orbital mechanics, astrodynamics, propulsion, "
            "spacecraft subsystems, planetary science, space missions, and "
            "cross-domain mission architecture. For multi-domain questions, "
            "explain how the retrieved engineering constraints interact. "
            "Preserve units and distinguish stated facts from assumptions. "
            "Cite relevant PDF page numbers from the context when available. "
            "If the answer cannot be found in the context, say that you don't know.\n\n"
            "Context:\n{context}"
        ),
        ("human", "{question}"),
    ])

    return prompt | llm | StrOutputParser()

def format_docs(docs):
    context_blocks = []
    sources = []
    for doc in docs:
        page_num = doc.metadata.get("page", "Unknown")
        if isinstance(page_num, int):
            page_num += 1
        context_blocks.append(f"[PDF page {page_num}]\n{doc.page_content}")
        sources.append({"page": page_num, "content": doc.page_content.strip()})
    return "\n\n".join(context_blocks), sources