HEAD
# 🔍 Research Assistant — LLM-Powered Tool

> An AI-powered research assistant built with Google Gemini that combines PDF summarization, sentiment analysis, and a context-aware research chatbot — all in one Streamlit app.

![Python](https://img.shields.io/badge/Python-3.10-blue?logo=python) ![Streamlit](https://img.shields.io/badge/Streamlit-1.32-red?logo=streamlit) ![Gemini](https://img.shields.io/badge/Google-Gemini-4285F4?logo=google) ![GenAI](https://img.shields.io/badge/GenAI-Powered-blueviolet) ![Status](https://img.shields.io/badge/Status-Complete-brightgreen)

---

## 📌 Overview

This project showcases practical **GenAI engineering** — the most in-demand skill in data science right now. It wraps Google Gemini's API into a polished, multi-mode research tool that can summarize documents, track sentiment across headlines, and hold intelligent research conversations with optional PDF context.

---

## ✨ Features

### 📄 Mode 1 — PDF Summarizer
- Upload any PDF (research paper, report, article)
- Choose summary style: Executive, Academic, Bullet Points, or ELI5
- Optional focus area — e.g. "summarize only the methodology"
- Follow-up Q&A on the same document

### 📰 Mode 2 — Sentiment Tracker
- Paste a single text or batch of headlines
- Returns structured JSON analysis: sentiment label, confidence score, detected emotions, key phrases, and reasoning
- Domain-aware: Financial, Social Media, Scientific, Product Reviews
- Summary metrics dashboard + one-click narrative report

### 💬 Mode 3 — Research Chatbot
- Multi-turn conversation with Gemini
- Upload a PDF to give the chatbot document context
- 4 selectable personas: Research Scientist, Data Analyst, Professor, Startup Advisor
- Suggested prompts for quick interaction
- Full conversation history within session

---

## 🗂️ Project Structure

```
research-assistant/
├── app_gemini.py          ← Main Streamlit app
├── requirements_gemini.txt
└── README.md
```

---

## ⚙️ Setup & Usage

### 1. Clone the repo
```bash
git clone https://github.com/yourusername/research-assistant.git
cd research-assistant
```

### 2. Install dependencies
```bash
pip install -r requirements_gemini.txt
```

### 3. Get your free Gemini API key
👉 [aistudio.google.com/app/apikey](https://aistudio.google.com/app/apikey) — free tier available, no credit card needed

### 4. Run the app
```bash
streamlit run app_gemini.py
```

### 5. Enter your API key in the sidebar and start researching!

---

## 🤖 Model Recommendations (Free Tier)

| Model | Best For | Free Tier Friendly |
|---|---|---|
| `gemini-2.5-flash-lite` | Sentiment, quick summaries | ✅ Best choice |
| `gemini-2.5-flash` | Chatbot, detailed summaries | ✅ Good |
| `gemini-2.5-pro` | Complex analysis | ⚠️ Use sparingly |

> 💡 **Tip:** Use `gemini-2.5-flash-lite` as your default to maximize free tier usage. The daily quota resets at midnight Pacific Time (12:30 PM IST).

---

## 🛠️ Tech Stack

| Tool | Purpose |
|---|---|
| `google-generativeai` | Gemini API client |
| `PyMuPDF (fitz)` | PDF text extraction |
| `streamlit` | Web app UI |
| `json` + `re` | Structured output parsing |

---

## 💡 How It Works

```
User Input (PDF / Text / Message)
        ↓
Prompt Engineering (system prompt + context)
        ↓
Gemini API Call (gemini-2.5-flash-lite)
        ↓
Response Parsing (text / JSON)
        ↓
Rendered UI (Streamlit)
```

The sentiment tracker uses **structured JSON prompting** — instructing Gemini to return a strict JSON schema — then parses and visualizes the output. This is a core GenAI engineering technique used in production systems.

---

## ☁️ Deployment

Deploy for free on **Streamlit Community Cloud** or **Hugging Face Spaces**:

```
# Streamlit Cloud
1. Push to GitHub
2. Go to share.streamlit.io → New app → select app_gemini.py
3. Add GEMINI_API_KEY in Secrets settings

# To use environment variable instead of sidebar input, replace:
api_key = st.text_input("Gemini API Key", ...)
# with:
import os
api_key = os.getenv("GEMINI_API_KEY", "")
```

---

## 🔐 API Key Security

- Never hardcode your API key in the source code
- For local use: enter it via the sidebar input (not saved anywhere)
- For deployment: use Streamlit's **Secrets** feature or environment variables

---

## 📚 References

- [Google Gemini API Docs](https://ai.google.dev/gemini-api/docs)
- [google-generativeai Python SDK](https://github.com/google-gemini/generative-ai-python)
- [PyMuPDF Documentation](https://pymupdf.readthedocs.io)

---

## 🙋 Author

**Your Name**
[GitHub](https://github.com/yourusername) · [LinkedIn](https://linkedin.com/in/yourprofile) · [Kaggle](https://kaggle.com/yourusername)

# Agent
An AI-powered research assistant built with Google Gemini
 cc1b0282a86d97ecd3849731770b1b163b81b263
