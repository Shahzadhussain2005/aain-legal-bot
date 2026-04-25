# ⚖️ AAIN — Pakistan Legal AI

> **Know Your Rights, In Your Language**

AAIN is an AI-powered legal assistant built specifically for Pakistan. It allows anyone to ask legal questions in plain English or Urdu and receive instant, accurate, cited answers drawn directly from official Pakistani legal documents — completely free.

---

## 📌 Table of Contents

- [About](#about)
- [Features](#features)
- [Tech Stack](#tech-stack)
- [Legal Documents Covered](#legal-documents-covered)
- [Project Structure](#project-structure)
- [Getting Started](#getting-started)
- [Running the Project](#running-the-project)
- [How It Works](#how-it-works)
- [API Endpoints](#api-endpoints)
- [Upcoming Features](#upcoming-features)
- [Contributing](#contributing)
- [Disclaimer](#disclaimer)

---

## 📖 About

In Pakistan, over 240 million citizens face legal challenges daily — from unlawful arrests and property disputes to traffic violations and labor rights abuse. The legal system remains completely inaccessible to the common person because laws are written in complex formal English, buried in hundreds of pages of government documents, and entirely disconnected from everyday life.

**AAIN fixes this.**

Using Retrieval Augmented Generation (RAG) technology, AAIN searches a verified database of official Pakistani legal documents and generates context-aware responses tailored to two distinct audiences:

- **Common Citizens** — Simple, jargon-free explanations of their rights
- **Legal Professionals** — Formal, precisely cited legal analysis with amendment references

---

## ✨ Features

- 🔍 **RAG-Powered Search** — Retrieves most relevant legal chunks before generating answers
- ⚡ **Dual Mode** — Simple mode for citizens, Lawyer mode for professionals
- 🌐 **Bilingual** — Ask in English or Urdu, get answers in the same language
- 📚 **Exact Citations** — Every answer cites exact Article and Section numbers
- 🏛️ **Historical Comparison** — Compare laws across all three Pakistani Constitutions
- 🚗 **Traffic Law Coverage** — Know your rights during traffic stops
- 💬 **Conversation Memory** — Remembers last 10 exchanges per session
- 🔎 **Document Filtering** — Filter answers by document type or year
- 📋 **Source Excerpts** — View exact text excerpts used to generate answers
- 💡 **Suggested Questions** — Mode-specific question suggestions for new users

---

## 🛠️ Tech Stack

| Layer | Technology |
|-------|-----------|
| Frontend | Streamlit |
| Backend | FastAPI + Uvicorn |
| LLM | Groq (LLaMA 3.3 70B) |
| Vector Database | ChromaDB |
| Embeddings | SentenceTransformers (all-MiniLM-L6-v2) |
| PDF Parsing | PyMuPDF |
| RAG Framework | LangChain |
| Language | Python 3.10+ |

---

## 📜 Legal Documents Covered

| Document | Type | Year |
|----------|------|------|
| Constitution of Islamic Republic of Pakistan | Constitution | 1973 |
| Constitution of Islamic Republic of Pakistan | Constitution | 1962 |
| Constitution of Islamic Republic of Pakistan | Constitution | 1956 |
| Pakistan Penal Code | Criminal Law | 1860 |
| Code of Criminal Procedure | Criminal Procedure | 1898 |
| Motor Vehicles Ordinance | Traffic Law | 1965 |
| Motor Vehicles Rules | Traffic Law | 1969 |
| National Highway Safety Ordinance | Traffic Law | 2000 |
| Revised Traffic Fines Schedule | Traffic Fines | 2019 |

All documents are sourced from official Government of Pakistan websites including **na.gov.pk**, **cci.gov.pk**, and **pakistancode.gov.pk**.

---

## 📁 Project Structure

```
AAIN-AI/
├── data/
│   ├── raw/                    # Downloaded PDF documents
│   ├── processed/              # Extracted plain text files
│   └── chunks/                 # JSON chunks with metadata
├── embeddings/
│   └── chroma_db/              # ChromaDB vector database
├── backend/
│   ├── RAG_pipeline.py         # Core RAG logic + Groq integration
│   └── FastApi_backend.py      # FastAPI server + endpoints
├── frontend/
│   └── app.py                  # Streamlit chat interface
├── scripts/
│   ├── parse_pdfs.py           # PDF → clean text
│   ├── chunk_docs.py           # Text → JSON chunks
│   └── build_index.py          # Chunks → ChromaDB vectors
├── .env                        # API keys (never commit this)
├── .gitignore
└── README.md
```

---

## 🚀 Getting Started

### Prerequisites

- Python 3.10 or higher
- Git

### 1. Clone the Repository

```bash
git clone https://github.com/yourusername/AAIN-AI.git
cd AAIN-AI
```

### 2. Create Virtual Environment

```bash
python -m venv venv

# Windows
venv\Scripts\activate

# Mac/Linux
source venv/bin/activate
```

### 3. Install Dependencies

```bash
pip install pymupdf langchain langchain-community chromadb sentence-transformers fastapi uvicorn python-dotenv groq streamlit requests
```

### 4. Set Up Environment Variables

Create a `.env` file in the root directory:

```
GROQ_API_KEY=your_groq_api_key_here
```

Get your free Groq API key at: **console.groq.com/keys**

### 5. Download Legal Documents

Download the following PDFs and place them in `data/raw/`:

| File Name | Source |
|-----------|--------|
| `const-1973.pdf` | na.gov.pk |
| `const-1962.pdf` | cci.gov.pk |
| `const-1956.pdf` | cci.gov.pk |
| `ppc.pdf` | pakistancode.gov.pk |
| `crpc.pdf` | pakistancode.gov.pk |
| `mvo_1965.pdf` | sindhinvestment.gos.pk |
| `mvr_1969.pdf` | ptc.punjab.gov.pk |
| `nhso_2000.pdf` | nhmp.gov.pk |
| `nhso_fines_2019.pdf` | Official traffic fines schedule |

---

## ▶️ Running the Project

### Step 1 — Parse PDFs

```bash
python scripts/parse_pdfs.py
```

Extracts and cleans text from all PDFs → saves to `data/processed/`

### Step 2 — Chunk Documents

```bash
python scripts/chunk_docs.py
```

Splits text into overlapping chunks with metadata → saves to `data/chunks/`

### Step 3 — Build Vector Index

```bash
python scripts/build_index.py
```

Converts chunks to vectors and stores in ChromaDB → saves to `embeddings/chroma_db/`

### Step 4 — Start Backend (Terminal 1)

```bash
cd backend
python FastApi_backend.py
```

FastAPI server runs at: `http://localhost:8000`

### Step 5 — Start Frontend (Terminal 2)

```bash
cd frontend
streamlit run app.py
```

Streamlit app opens at: `http://localhost:8501`

---

## ⚙️ How It Works

```
User asks a question
        ↓
Question is converted to a vector (embedding)
        ↓
ChromaDB searches for top 5 most relevant legal chunks
        ↓
Retrieved chunks are formatted as context
        ↓
Context + question sent to Groq LLaMA 3.3 70B
        ↓
AI generates answer with exact article/section citations
        ↓
Answer + sources returned to user
```

### Two Response Modes

**Simple Mode** — For common citizens:
- Plain English or Urdu
- Avoids legal jargon
- Friendly and accessible tone
- Explains terms when necessary

**Lawyer Mode** — For legal professionals:
- Formal legal language
- Exact Article and Section citations
- Amendment references included
- Professional legal formatting

---

## 🔌 API Endpoints

| Method | Endpoint | Description |
|--------|----------|-------------|
| GET | `/health` | Check server status |
| POST | `/ask` | Ask a legal question |
| GET | `/sources` | List all available documents |

### POST `/ask` — Request Body

```json
{
  "question": "Can police arrest me without a warrant?",
  "mode": "simple",
  "doc_type": "constitution",
  "year": 1973,
  "session_id": "user_123"
}
```

### POST `/ask` — Response

```json
{
  "question": "Can police arrest me without a warrant?",
  "answer": "According to Article 9 and Article 10...",
  "sources": ["Constitution of Pakistan 1973 (1973)"],
  "citations": [
    {
      "source": "Constitution of Pakistan 1973",
      "year": 1973,
      "preview": "Article 10. Safeguards as to arrest..."
    }
  ],
  "mode": "simple",
  "chunks_used": 5,
  "session_id": "user_123"
}
```

---

## 🔮 Upcoming Features

### 🏛️ Pakistani Court Case Database *(Coming Soon)*

The most significant upcoming addition to AAIN will be a comprehensive database of Pakistani Supreme Court and High Court judgments. This feature will transform AAIN from a legal reference tool into a complete legal intelligence platform.

**What this means for users:**

- **Common Citizens** will be able to see real examples of how cases similar to their situation were handled by Pakistani courts — understanding not just what the law says but how it has actually been applied in practice
- **Lawyers and Legal Professionals** will be able to search for precedents, find judgments relevant to their case, understand how specific articles have been interpreted by courts over time, and build stronger legal arguments backed by actual case history

**Features planned:**

- Full text search across Supreme Court and High Court judgments
- Filter by court, year, judge, and legal topic
- AI-generated case summaries in plain English and Urdu
- Precedent linking — see which articles were cited in which cases
- Case outcome analysis — understand how courts typically rule on specific issues
- Timeline view showing how judicial interpretation of laws has evolved

**Data Sources planned:**

- Supreme Court of Pakistan judgments (supremecourt.gov.pk)
- Sindh High Court judgments
- Lahore High Court judgments
- Peshawar High Court judgments
- Balochistan High Court judgments
- CommonLII Pakistan database (commonlii.org)

### Other Upcoming Features

- 🌍 **Expanded Coverage** — Family law, property law, labor law, cyber crime
- 📄 **Document Drafting** — Generate bail applications, legal notices, and contracts
- 🔄 **Real-time Law Updates** — Automatic detection of new amendments
- 📊 **Legal Analytics Dashboard** — Most searched topics, trending legal issues

---

## 🤝 Contributing

Contributions are welcome! If you want to add more legal documents, improve the RAG pipeline, or enhance the frontend, feel free to open a pull request.

1. Fork the repository
2. Create your feature branch (`git checkout -b feature/AmazingFeature`)
3. Commit your changes (`git commit -m 'Add AmazingFeature'`)
4. Push to the branch (`git push origin feature/AmazingFeature`)
5. Open a Pull Request

---

## ⚠️ Disclaimer

AAIN is an AI-powered legal information tool and is **not a substitute for professional legal advice**. While we strive for accuracy by sourcing directly from official government documents, laws change and AI can make mistakes. Always consult a qualified lawyer for specific legal matters. AAIN is intended to help people understand their rights and the law — not to replace licensed legal professionals.

---

## 📬 Contact

For queries, partnerships, or incubation inquiries:

- 📧 Email: shahzadhussain9680@gmail.com


---

<p align="center">Built with ❤️ for Pakistan — Making justice accessible to everyone</p>
