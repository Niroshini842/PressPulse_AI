# PressPulse AI — Print & Regional Media Automation Engine

> **Hackathon MVP Solution** for the Problem Statement:
> *"Print & Regional Media Automation — Automating ePaper + Regional Language Workflows to Eliminate Manual, Multi-Step Processing."*

---

## 🎯 Executive Overview & Problem Statement

Print and regional media monitoring in India faces severe manual bottlenecks:
- Analysts spend **6+ hours/day** manually downloading and inspecting ePaper PDFs across dozens of publications.
- Regional ePapers are scanned/image-only PDFs where keyword search fails entirely.
- Regional-language articles (Hindi, Telugu, Tamil, Marathi, Bengali) create severe delays (**24+ hours time-to-alert**) due to manual translation.
- Regional bureaus transmit physical clipping attachments via email without a chain of custody.
- **PressPulse AI** automates this entire pipeline into a real-time, traceable intelligence workflow.

### Official Success Targets vs Hackathon MVP Results:
| Target Metric | Legacy Manual Process | PressPulse AI MVP Target |
| :--- | :--- | :--- |
| **Manual PDF & Email Processing Time** | 6 hours / day | **< 30 minutes / day** (Automated Ingestion) |
| **Regional Language Time-to-Alert** | 24 hours | **< 3 minutes** (Real-Time Pipeline) |
| **OCR Accuracy & Confidence** | Manual transcription | **92% - 98.8%** (Tesseract Native / Fallback) |

---

## 🏗️ System Architecture & Workflow Pipeline

```
ePaper / Email Clipping Attachment
              ↓
  [1] Document Ingestion (PDF / Image)
              ↓
  [2] PDF Classifier (Text Stream vs Scanned PDF → OCR Required)
              ↓
  [3] Regional OCR Engine (Tesseract Native / High-Fidelity Provider)
              ↓
  [4] Language Detection (Devanagari Hindi, Telugu, Tamil, English)
              ↓
  [5] Regional → English NMT (Named Entity Guard: PayU, Nirmala Sitharaman, RBI)
              ↓
  [6] Brand & Risk Analysis (Monitored Brand: PayU, Sentiment, Risk Score)
              ↓
  [7] Crisis Alert Engine (Rule-based escalation: Negative + PayU OR High Risk)
              ↓
  [8] Full Traceability Evidence Chain
```

---

## 🚀 How to Run the Application Locally

### 1. Prerequisites
- Python 3.10+
- Node.js v18+ & npm
- SQLite3 (built-in)

### 2. Quick Start Commands

#### **Step 1: Start Backend API Server**
```bash
cd backend
python -m uvicorn main:app --host 0.0.0.0 --port 8000
```
*Backend API server will run at `http://localhost:8000`.*
*Interactive API documentation is available at `http://localhost:8000/docs`.*

#### **Step 2: Start Frontend Dashboard**
```bash
cd frontend
npm run dev
```
*Frontend Next.js application will run at `http://localhost:3000`.*

---

## 📦 Project Structure

```
c:\Users\Niroshini\FashionAi\
├── backend/
│   ├── main.py               # FastAPI REST API endpoints
│   ├── database.py           # SQLite schema & database connection
│   ├── ingestion.py          # PDF inspection & type classifier
│   ├── ocr_service.py        # OCR abstraction & fallback engine
│   ├── language_service.py   # Regional script language detector
│   ├── translation_service.py# NMT engine with named entity preservation
│   ├── analysis_service.py   # Sentiment, risk scoring & crisis flags
│   ├── alert_service.py      # Automated alert generator
│   ├── pipeline.py           # End-to-end processing orchestrator
│   └── seed_data.py          # Demo data seeding script
├── frontend/
│   ├── app/                  # Next.js App Router & main page
│   ├── components/           # Enterprise SaaS React UI components
│   │   ├── Navbar.tsx
│   │   ├── OverviewTab.tsx
│   │   ├── SourcesTab.tsx
│   │   ├── ProcessingTab.tsx
│   │   ├── EmailInboxTab.tsx
│   │   ├── AlertsTab.tsx
│   │   └── EvidenceView.tsx
│   └── lib/api.ts            # REST API client
├── data/                     # SQLite database & local media assets
│   ├── app.db
│   ├── pages/                # Newspaper page PNG snapshots
│   ├── clippings/            # Regional bureau email attachments
│   ├── pdfs/                 # Uploaded ePaper PDFs
│   └── evidence/             # Audit packages
├── scripts/
│   ├── generate_sample_assets.py # Sample newspaper page generator
│   └── test_api_endpoints.py    # Automated API verification test suite
└── README.md
```

---

## 🌟 Core Features Implemented

1. **Configurable Media Sources**:
   - Includes demo adapters for *Dainik Jagran (Hindi)*, *Dainik Bhaskar (Hindi)*, *Eenadu (Telugu)*, *The Hindu (English)*, and *Times of India (English)*.
   - **"Run Harvest" Action**: Simulates source retrieval from local demo files while running real OCR & document processing.

2. **Document Ingestion & Classification**:
   - Detects whether a PDF contains readable text streams or is a scanned image requiring OCR.
   - Visibly labels documents: `"Text PDF detected"` or `"Scanned PDF detected → OCR required"`.

3. **OCR & Regional Language Pipeline**:
   - Supports Hindi, Telugu, Tamil, and English.
   - Preserves original page image snapshots with spatial bounding and confidence scores.

4. **Named Entity Preservation Engine**:
   - Guarantees proper nouns like **PayU**, **Nirmala Sitharaman**, **RBI**, and **Dainik Jagran** are NEVER silently corrupted during machine translation.
   - Low-confidence translations (<85%) are automatically tagged with `status = "REVIEW_REQUIRED"`.

5. **Brand Intelligence & Crisis Alerts**:
   - Monitored Brand: **PayU**.
   - Evaluates Sentiment (*Positive, Neutral, Negative*), Risk Level (*Low, Medium, High*), and Risk Score (*0-100*).
   - Triggers high-priority crisis alerts when PayU brand is detected with negative sentiment or high risk.

6. **Simulated Regional Bureau Email Inbox**:
   - Simulated inbox for `bureau@chennai.com` with attachment `payu_clipping.jpg`.
   - **"Process Clipping" Button**: Ingests attachment through the exact same processing pipeline as ePapers.

7. **Full Traceability Chain**:
   - Complete end-to-end evidence chain:
     $$\text{ALERT} \rightarrow \text{ANALYSIS} \rightarrow \text{ENGLISH TRANSLATION} \rightarrow \text{ORIGINAL OCR} \rightarrow \text{PAGE SNAPSHOT} \rightarrow \text{SOURCE PDF}$$
   - Side-by-side view comparing original page image, raw regional OCR, and English translation with entity highlights.

---

## 🔒 MVP Strategy & Known Limitations

- **Simulated Source Harvesting**: To avoid reliance on live web scraping or CAPTCHA solving, the ePaper harvest adapters fetch bundled local sample pages while executing real OCR, translation, and analysis.
- **Local OCR Fallback**: Includes a native Tesseract wrapper with a transparent fallback regional provider for local windows environments where Tesseract binaries are not pre-installed in PATH.
- **No External LLM Secrets Required**: Uses rule-based NLP fallback logic so the hackathon demo runs 100% offline without requiring paid API keys.

---

## 📊 Demo Timeline Story

- **06:05 AM** — Scheduled ePaper harvest executed for *Dainik Jagran* and *Eenadu*.
- **06:06 AM** — Scanned PDF page detected (`Dainik Jagran Page 5`).
- **06:07 AM** — OCR completed (94.5% confidence score).
- **06:08 AM** — Devanagari Hindi language detected.
- **06:09 AM** — Translation to English completed with PayU & RBI entity preservation.
- **06:10 AM** — PayU brand detected in article text.
- **06:11 AM** — Negative sentiment flagged (*"PayU payment server outage, merchant funds stuck"*).
- **06:12 AM** — High-risk alert `ALT-8A2F9B` generated & escalated to dashboard.
