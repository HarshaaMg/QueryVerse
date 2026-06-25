# AI Search + QA Agents

An intelligent multi-source Question Answering platform that enables users to query documents, websites, and GitHub repositories using Google's Gemini models.

Built using Streamlit and Python, the system implements a lightweight Retrieval-Augmented Generation (RAG) workflow to provide context-aware answers from user-provided data sources.

---

## Features

### Document Intelligence Agent

Analyze and ask questions across multiple document formats:

* PDF
* DOCX
* TXT
* CSV
* JSON
* Markdown
* PPTX
* XLSX
* HTML
* EPUB

### Website Knowledge Agent

* Extracts website content.
* Summarizes webpages.
* Answers questions based on webpage information.

### GitHub Repository Assistant

* Clones public repositories.
* Reads source code and documentation.
* Explains architecture, code structure, and implementation details.

---

## Architecture

```text
User Query
     │
     ▼
Streamlit Interface
     │
 ┌───┼───────────┐
 │   │           │
 ▼   ▼           ▼
Documents   Website   GitHub Repo
 │           │          │
 ▼           ▼          ▼
Content Extraction Layer
 │
 ▼
Prompt Construction
 │
 ▼
Gemini API
 │
 ▼
AI Generated Response
```

---

## Technology Stack

| Component           | Technology       |
| ------------------- | ---------------- |
| Frontend            | Streamlit        |
| Backend             | Python           |
| LLM                 | Gemini 2.0 Flash |
| PDF Processing      | PyMuPDF          |
| Word Processing     | docx2txt         |
| Web Scraping        | BeautifulSoup    |
| Spreadsheet Parsing | Pandas           |
| Git Integration     | GitPython        |
| Configuration       | python-dotenv    |

---

## Project Structure

```text
AI-Search-QA/
│
├── app.py
├── requirements.txt
├── .env
│
├── documents/
├── temp/
│
└── assets/
```

---

## Installation

### Clone the Repository

```bash
git clone <repository-url>
cd AI-Search-QA
```

### Create Virtual Environment

```bash
python -m venv venv
```

Windows:

```bash
venv\Scripts\activate
```

Linux/Mac:

```bash
source venv/bin/activate
```

### Install Dependencies

```bash
pip install -r requirements.txt
```

---

## Environment Variables

Create a `.env` file.

```env
GEMINI_API_KEY=your_api_key_here
```

---

## Run the Application

```bash
streamlit run app.py
```

The application will launch at:

```text
http://localhost:8501
```

---

## Retrieval Workflow

1. User selects a source.
2. Content is extracted.
3. Relevant context is collected.
4. Context and question are sent to Gemini.
5. The model generates a grounded response.

---

## Future Improvements

* Vector databases (FAISS, Chroma)
* Semantic search
* Embeddings
* Conversation memory
* Source citations
* Hybrid retrieval
* LangChain integration
* Docker deployment
* AWS deployment

---

## Challenges

* Large documents exceed context windows.
* Large repositories require extensive processing.
* Dynamic websites may block scraping.
* LLM responses may occasionally hallucinate.

---

## Applications

* Research assistants
* Document analysis systems
* Developer assistants
* Knowledge management systems
* Internal enterprise search
* Educational assistants

---

## License

This project is released under the MIT License.

---

## Author

Harsha M G

Computer Science Engineering Student

Siddaganga Institute of Technology, Tumakuru
