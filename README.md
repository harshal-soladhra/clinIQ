# ClinIQ — AI Clinical Decision Support

ClinIQ is a multi-agent clinical decision support system that helps doctors analyze patient data using evidence-based reasoning anchored in real medical literature.

## 🚀 Why ClinIQ?
Unlike generic LLMs that may hallucinate, ClinIQ is grounded in verified medical guidelines (WHO, NIH, CDC). Every diagnosis and recommendation is cited from source documents.

## 🧱 Tech Stack
- **Frontend**: React, Tailwind CSS, Vite
- **Backend**: FastAPI, LangGraph, ChromaDB
- **LLM**: Groq (Llama-3-70b)
- **RAG**: Hybrid Search (Semantic + BM25), Smart Chunking
- **Database**: MongoDB (Session Storage)

## 🤖 Multi-Agent Pipeline
1. **Parser Agent**: Structures raw medical input.
2. **Retrieval Agent**: Fetches relevant guideline chunks.
3. **Diagnosis Agent**: Clinically reasons through evidence.
4. **Risk Agent**: Flags red flags and drug interactions.
5. **Recommendation Agent**: Suggests tests and specialist follow-up.
6. **ClinIQ Assistant (NEW)**: A session-based RAG chatbot for general medical queries.

## 📂 Project Structure
```
cliniq/
├── backend/
│   ├── agents/      # Specialized AI agents (including chat_agent.py)
│   ├── graph/       # LangGraph orchestration
│   ├── rag/         # PDF ingestion and retrieval
│   └── main.py      # FastAPI entry point
├── frontend/        # React + Vite application
│   ├── src/hooks/   # Custom hooks (e.g., useSession.js)
│   └── src/components/ # UI components (e.g., ChatWidget.jsx)
└── data/            # Source medical PDFs
```

## 🛠️ Setup & Run

### 1. Environment Setup
Navigate to the project root directory (`cliniq/`) and run:
```bash
# Create virtual environment
python -m venv venv

# Activate virtual environment

# On Windows (CMD):
.\venv\Scripts\activate.bat

# Install dependencies
pip install -r backend/requirements.txt
```
Create a `.env` file in the root directory (`cliniq/`) with your `GROQ_API_KEY` and `MONGO_URI`.
*Note: Ensure `rank_bm25` is installed for hybrid retrieval.*

### 2. PDF Ingestion
Place your medical PDFs in `data/medical_pdfs/` (nested inside the root) and run:
```bash
python backend/rag/ingest.py
```

### 3. Start Backend
Run the backend server from the root directory:
```bash
python -m uvicorn backend.main:app --reload
```

### 4. Start Frontend
From the root directory, navigate to the frontend folder and start the dev server:
```bash
cd frontend
npm install
npm run dev
```

## 🛡️ No-Hallucination Policy
The system follows a strict "Insufficient Evidence" gate. If medical guidelines do not cover the patient's symptoms or if confidence is below 35%, the system will refuse to speculate and recommend specialist consultation.

---
**Summary of Recent Updates:**
Integrated a session-based RAG medical chatbot with citation-grounded responses, stateless conversation memory, and a floating chat widget — answering general medical queries from WHO/NIH guidelines with zero persistent storage.


pdf that used is =====>

WHO Documents :

WHO Guidelines for the Pharmacological Treatment of Hypertension
WHO Pocket Book of Hospital Care for Children
WHO Guidelines on Diabetes — Diagnosis and Management
WHO Guidelines for Treatment of Tuberculosis
WHO Consolidated Guidelines on HIV (2023)
WHO Guidelines on Malaria Treatment
WHO Mental Health Gap Action Programme (mhGAP) Guidelines


NIH / NLM Documents :

NIH — JNC 8 Hypertension Guidelines
NIH — National Asthma Education and Prevention Guidelines
NIH — Chronic Kidney Disease Clinical Guidelines
NIH — Diabetes Prevention Program Guidelines
NIH — Heart Failure Clinical Guidelines (ACC/AHA)
NIH — Chest Pain Evaluation Protocol