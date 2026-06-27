import os
import shutil
from tkinter.ttk import Style
from turtle import width
from typing import Iterator
from agno.agent import Agent, RunResponseEvent
from agno.utils.pprint import pprint_run_response

# Importing Hugging Face Custom Embedder for your Docker TEI instance
from agno.embedder.huggingface import HuggingfaceCustomEmbedder 
from agno.knowledge.url import UrlKnowledge
from agno.models.groq import Groq 
from agno.vectordb.lancedb import LanceDb, SearchType
from dotenv import load_dotenv

load_dotenv()
import streamlit as st
import base64

from phoenix.otel import register

# Set environment variables for Arize Phoenix
os.environ["PHOENIX_CLIENT_HEADERS"] = f"api_key={os.getenv('ARIZE_PHOENIX_API_KEY')}"
os.environ["PHOENIX_COLLECTOR_ENDPOINT"] = "https://app.phoenix.arize.com"

# Configure the Phoenix tracer
tracer_provider = register(
    project_name="default", 
    auto_instrument=True,  
)

st.set_page_config(page_title="Agentic RAG", layout="wide")


def load_knowledge_base(urls: list[str] = None):
    """
    Returns the knowledge base using the local Docker HuggingFace TEI endpoint.
    """
    knowledge_base = UrlKnowledge(
        urls=urls or [],
        vector_db=LanceDb(
            table_name="mcp-docs-knowledge-base",
            uri="tmp/lancedb",
            search_type=SearchType.vector,
            # Configured to look for your Docker service at localhost:8080
            embedder=HuggingfaceCustomEmbedder(
                id="BAAI/bge-large-en-v1.5",
                dimensions=1024,
                endpoint_url="http://localhost:8080/v1"
            ), 
        ),  
    )
    knowledge_base.load()
    return knowledge_base


def agentic_rag_response(
    urls: list[str] = None, query: str = ""
) -> Iterator[RunResponseEvent]:
    knowledge_base = load_knowledge_base(urls)

    agent = Agent(
        model=Groq(id="llama-3.3-70b-versatile"), 
        knowledge=knowledge_base,
        search_knowledge=True,
        markdown=True,
    )

    response: Iterator[RunResponseEvent] = agent.run(query, stream=True)
    return response


# --- Streamlit Layout & UI ---
col1, col2 = st.columns([4, 1])
with col1:
    title_html = f"""
        <div style="display: flex; align-items: center; gap: 10px;">
            <h1 style="margin: 0;">
             Agentic RAG with Groq & Docker TEI
            </h1>
        </div>
        """
    st.markdown(title_html, unsafe_allow_html=True)

with col2:
    if st.button("🔄 Reset KB"):
        st.session_state.docs_loaded = False
        if 'loaded_urls' in st.session_state:
            del st.session_state['loaded_urls']
        st.success("Knowledge base reset!")
        st.rerun()

with st.sidebar:
    st.markdown("### 🧠 Knowledge Base URLs")
    if "urls" not in st.session_state:
        st.session_state.urls = [""]

    col1, col2 = st.columns([4, 1])
    with col1:
        for i, url in enumerate(st.session_state.urls):
            st.session_state.urls[i] = col1.text_input(
                f"URL {i+1}", value=url, key=f"url_{i}", label_visibility="collapsed"
            )
    if col2.button("➕"):
        if st.session_state.urls and st.session_state.urls[-1].strip() != "":
            st.session_state.urls.append("")

    urls = [u for u in st.session_state.urls if u.strip()]
    urls = list(dict.fromkeys(urls)) 

    if st.button("Load Knowledge Base"):
        if urls:
            with st.spinner("Loading knowledge base... This may take a moment."):
                try:
                    knowledge_base = load_knowledge_base(urls)
                    st.session_state.docs_loaded = True
                    st.session_state.loaded_urls = urls.copy() 
                    st.success(f"Knowledge base loaded successfully with {len(urls)} URL(s)!")
                except Exception as e:
                    st.error(f"Error loading knowledge base: {str(e)}")
                    st.session_state.docs_loaded = False
        else:
            st.warning("Please add at least one URL to the knowledge base.")
    
    if st.session_state.get('docs_loaded', False) and st.session_state.get('loaded_urls'):
        st.markdown("**📚 Currently Loaded URLs:**")
        for i, url in enumerate(st.session_state.loaded_urls, 1):
            st.markdown(f"{i}. {url}")
    
    st.markdown("---")

query = st.chat_input("Ask a question", width=1000)
if query:
    if not st.session_state.get('docs_loaded', False):
        st.warning("Please load the knowledge base first by adding URLs and clicking 'Load Knowledge Base'.")
    elif not st.session_state.get('loaded_urls'):
        st.warning("No URLs are currently loaded in the knowledge base.")
    else:
        loaded_urls = st.session_state.loaded_urls
        response = agentic_rag_response(loaded_urls, query)
        st.markdown("#### Answer", unsafe_allow_html=True)
        answer = ""
        answer_placeholder = st.empty()
        for content in response:
            if hasattr(content, 'event') and content.event == "RunResponseContent":
                answer += content.content
                answer_placeholder.markdown(answer, unsafe_allow_html=True)