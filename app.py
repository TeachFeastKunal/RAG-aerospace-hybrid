import warnings
warnings.filterwarnings("ignore")

import streamlit as st
from src.retriever import get_hybrid_retriever
from src.chain import get_rag_chain, format_docs

st.set_page_config(page_title="Aerospace Hybrid RAG", page_icon="🚀", layout="wide")
st.title("🚀 Aerospace & Deep-Space Hybrid RAG")
st.caption("Hybrid Search (Qdrant Dense + BM25 Sparse) powered by NVIDIA Nemotron")

@st.cache_resource
def load_pipeline():
    retriever = get_hybrid_retriever()
    chain = get_rag_chain()
    return retriever, chain

try:
    retriever, rag_chain = load_pipeline()
except FileNotFoundError as e:
    st.error(str(e))
    st.stop()

if "messages" not in st.session_state:
    st.session_state.messages = []

for msg in st.session_state.messages:
    with st.chat_message(msg["role"]):
        st.markdown(msg["content"])
        if "sources" in msg:
            with st.expander("View Retrieved Sources"):
                for i, src in enumerate(msg["sources"], 1):
                    st.markdown(f"**[{i}] Page {src['page']}**")
                    st.caption(src["content"])

if question := st.chat_input("Ask an aerospace or deep-space systems question..."):
    st.session_state.messages.append({"role": "user", "content": question})
    with st.chat_message("user"):
        st.markdown(question)

    with st.chat_message("assistant"):
        with st.spinner("Retrieving context and generating answer..."):
            docs = retriever.invoke(question)
            context, sources = format_docs(docs)
            answer = rag_chain.invoke({"context": context, "question": question})
            st.markdown(answer)
            with st.expander("View Retrieved Sources"):
                for i, src in enumerate(sources, 1):
                    st.markdown(f"**[{i}] Page {src['page']}**")
                    st.caption(src["content"])

    st.session_state.messages.append({
        "role": "assistant",
        "content": answer,
        "sources": sources,
    })