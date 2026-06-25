import io
import json
import os
import shutil
import tempfile
from typing import List

import docx2txt
import fitz
import git
import pandas as pd
import pptx
import requests
import streamlit as st
import google.generativeai as genai
from bs4 import BeautifulSoup
from dotenv import load_dotenv
from ebooklib import epub
from google.api_core.exceptions import ResourceExhausted

load_dotenv()

st.set_page_config(page_title="AI Search & QA Studio", layout="wide", page_icon="🧠")

CUSTOM_CSS = """
<style>
:root { color-scheme: dark; }
.stApp { background: #0f172a; }
[data-testid="stHeader"] { background: #111827; }
.block-container { padding-top: 1.2rem; padding-bottom: 2rem; }
div[data-testid="stVerticalBlock"] > div { padding-top: 0.1rem; }
</style>
"""
st.markdown(CUSTOM_CSS, unsafe_allow_html=True)

st.title("AI Search & QA Studio")
st.caption("Ask questions from documents, websites, or GitHub repositories.")

option = st.sidebar.selectbox(
    "Choose an agent",
    [
        "Document Intelligence",
        "Website Knowledge Assistant",
        "GitHub Repository Copilot",
    ],
)
api_key = os.getenv("GEMINI_API_KEY") or os.getenv("GOOGLE_API_KEY")
if api_key:
    try:
        genai.configure(api_key=api_key)
        model = genai.GenerativeModel("gemini-2.0-flash")
    except Exception as exc:
        st.error(f"Invalid Gemini API configuration: {exc}")
        model = None
else:
    model = None
    st.warning("No Gemini API key found. Set GEMINI_API_KEY or GOOGLE_API_KEY in your environment or .env file.")


def ask_gemini(prompt: str):
    if model is None:
        st.error("AI is unavailable because the Gemini API key is missing or invalid. Add a valid GEMINI_API_KEY and restart the app.")
        return None
    try:
        response = model.generate_content(prompt)
        return response.text
    except ResourceExhausted as e:
        st.error("Gemini quota exceeded. Wait a moment and try again, or use a billing-enabled key.")
        st.caption(str(e))
        return None
    except Exception as e:
        st.error(f"Gemini request failed: {e}")
        return None


@st.cache_data(show_spinner=False)
def process_uploaded_file(file_name: str, file_bytes: bytes) -> str:
    filename = file_name.lower()
    if filename.endswith((".txt", ".md")):
        return file_bytes.decode("utf-8", errors="ignore")

    if filename.endswith(".pdf"):
        with fitz.open(stream=file_bytes, filetype="pdf") as doc:
            return "\n".join(page.get_text() for page in doc)

    if filename.endswith(".docx"):
        with tempfile.NamedTemporaryFile(suffix=".docx", delete=False) as tmp:
            tmp.write(file_bytes)
            temp_path = tmp.name
        try:
            return docx2txt.process(temp_path)
        finally:
            if os.path.exists(temp_path):
                os.remove(temp_path)

    if filename.endswith(".csv"):
        df = pd.read_csv(io.BytesIO(file_bytes))
        return df.to_string(index=False)

    if filename.endswith(".json"):
        data = json.loads(file_bytes.decode("utf-8", errors="ignore"))
        return json.dumps(data, indent=2)

    if filename.endswith(".pptx"):
        prs = pptx.Presentation(io.BytesIO(file_bytes))
        text_chunks: List[str] = []
        for slide in prs.slides:
            for shape in slide.shapes:
                if hasattr(shape, "text"):
                    text_chunks.append(shape.text)
        return "\n".join(text_chunks)

    if filename.endswith(".xlsx"):
        df = pd.read_excel(io.BytesIO(file_bytes), sheet_name=None)
        chunks = []
        for sheet_name, sheet in df.items():
            chunks.append(f"Sheet: {sheet_name}\n" + sheet.to_string(index=False))
        return "\n".join(chunks)

    if filename.endswith(".html"):
        soup = BeautifulSoup(file_bytes.decode("utf-8", errors="ignore"), "html.parser")
        return soup.get_text(separator="\n")

    if filename.endswith(".epub"):
        with tempfile.NamedTemporaryFile(suffix=".epub", delete=False) as tmp:
            tmp.write(file_bytes)
            temp_path = tmp.name
        try:
            book = epub.read_epub(temp_path)
            chunks = []
            for item in book.get_items():
                if item.get_type() == epub.ITEM_DOCUMENT:
                    soup = BeautifulSoup(item.get_content(), "html.parser")
                    chunks.append(soup.get_text(separator="\n"))
            return "\n".join(chunks)
        finally:
            if os.path.exists(temp_path):
                os.remove(temp_path)

    return ""


@st.cache_data(show_spinner=False, ttl=600)
def fetch_web_content(url: str) -> str:
    response = requests.get(url, timeout=12)
    response.raise_for_status()
    soup = BeautifulSoup(response.text, "html.parser")
    return soup.get_text(separator="\n")


def build_context_prompt(context: str, question: str, role: str) -> str:
    return f"""You are a professional AI assistant for {role}.

Use the context below to answer the user's question clearly, concisely, and accurately.

Context:
{context}

Question: {question}
"""


if option == "Document Intelligence":
    st.subheader("📄 Document Intelligence")
    uploaded_files = st.file_uploader(
        "Upload one or more documents",
        accept_multiple_files=True,
        type=["pdf", "txt", "docx", "csv", "json", "md", "pptx", "xlsx", "html", "epub"],
        key="docs",
    )
    question = st.text_area("Ask a question about the uploaded content", height=90)
    if st.button("Analyze documents", use_container_width=True) and uploaded_files and question:
        with st.spinner("Preparing your document context..."):
            combined_text = ""
            for uploaded_file in uploaded_files:
                text = process_uploaded_file(uploaded_file.name, uploaded_file.getvalue())
                if text:
                    combined_text += f"\n\n--- {uploaded_file.name} ---\n{text}"
            if not combined_text.strip():
                st.warning("No readable content was extracted from the selected files.")
                st.stop()
        prompt = build_context_prompt(combined_text, question, "document analysis")
        answer = ask_gemini(prompt)
        if answer:
            st.success("Analysis complete")
            st.write(answer)

elif option == "Website Knowledge Assistant":
    st.subheader("🌐 Website Knowledge Assistant")
    url = st.text_input("Enter a website URL")
    question = st.text_area("What do you want to know from this page?", height=90)
    if st.button("Summarize website", use_container_width=True) and url and question:
        with st.spinner("Fetching and preparing the page content..."):
            try:
                content = fetch_web_content(url)
            except Exception as e:
                st.error(f"Unable to read the website: {e}")
                st.stop()
        prompt = build_context_prompt(content[:18000], question, "website analysis")
        answer = ask_gemini(prompt)
        if answer:
            st.success("Website analysis complete")
            st.write(answer)

else:
    st.subheader("🐙 GitHub Repository Copilot")
    repo_url = st.text_input("Enter a GitHub repository URL")
    question = st.text_area("Ask something about the repository", height=90)
    if st.button("Inspect repository", use_container_width=True) and repo_url and question:
        with st.spinner("Cloning and scanning the repository..."):
            try:
                temp_dir = tempfile.mkdtemp()
                git.Repo.clone_from(repo_url, temp_dir)
                combined_code = ""
                for root, dirs, files in os.walk(temp_dir):
                    for file_name in files:
                        if file_name.endswith((".py", ".md", ".txt", ".js", ".java", ".ts", ".json")):
                            path = os.path.join(root, file_name)
                            with open(path, "r", errors="ignore") as handle:
                                combined_code += handle.read() + "\n"
                shutil.rmtree(temp_dir, ignore_errors=True)
            except Exception as e:
                st.error(f"Unable to inspect the repository: {e}")
                st.stop()
        prompt = build_context_prompt(combined_code[:22000], question, "codebase review")
        answer = ask_gemini(prompt)
        if answer:
            st.success("Repository review complete")
            st.write(answer)
