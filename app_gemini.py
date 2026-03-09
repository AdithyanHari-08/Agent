import streamlit as st
import google.generativeai as genai
import fitz  # PyMuPDF
import json
import re
from collections import Counter

# ── Page config ────────────────────────────────────────────────────────────────
st.set_page_config(
    page_title="Research Assistant — Gemini",
    page_icon="🔍",
    layout="wide",
    initial_sidebar_state="expanded",
)

# ── CSS ────────────────────────────────────────────────────────────────────────
st.markdown("""
<style>
@import url('https://fonts.googleapis.com/css2?family=JetBrains+Mono:wght@300;400;600;700&family=Outfit:wght@300;400;600;700;800&display=swap');

html, body, [class*="css"] { font-family: 'Outfit', sans-serif; background-color: #080c14; color: #c9d1e0; }
.main { background: #080c14; }
h1,h2,h3 { font-family: 'Outfit', sans-serif !important; font-weight: 800 !important; }

.hero {
    background: #0d1117; border: 1px solid #1e2d45;
    border-radius: 16px; padding: 36px 44px; margin-bottom: 28px;
    position: relative; overflow: hidden;
}
.hero::after {
    content: ''; position: absolute; top: 0; left: 0; right: 0; height: 2px;
    background: linear-gradient(90deg, #00c6ff, #0072ff, #7b2ff7, #00c6ff);
    background-size: 200% 100%; animation: shimmer 3s linear infinite;
}
@keyframes shimmer { 0%{background-position:0% 0%} 100%{background-position:200% 0%} }
.hero-title {
    font-size: 2.4rem; font-weight: 800;
    background: linear-gradient(135deg, #00c6ff 0%, #7b2ff7 100%);
    -webkit-background-clip: text; -webkit-text-fill-color: transparent;
    margin: 0 0 6px 0; line-height: 1.1;
}
.hero-sub { color: #4a6080; font-size: 14px; font-family: 'JetBrains Mono', monospace; }

.result-card {
    background: #0d1117; border: 1px solid #1e2d45;
    border-radius: 14px; padding: 24px 28px; margin: 12px 0;
}
.result-card h4 {
    font-family: 'JetBrains Mono', monospace; font-size: 11px; font-weight: 600;
    letter-spacing: 2px; text-transform: uppercase; color: #00c6ff; margin: 0 0 12px 0;
}
.badge { display: inline-block; padding: 4px 12px; border-radius: 20px; font-size: 12px;
    font-weight: 700; font-family: 'JetBrains Mono', monospace; letter-spacing: 1px; text-transform: uppercase; }
.badge-positive { background: #0d2b1a; color: #4ade80; border: 1px solid #166534; }
.badge-negative { background: #2b0d0d; color: #f87171; border: 1px solid #991b1b; }
.badge-neutral  { background: #1a1a2b; color: #a78bfa; border: 1px solid #4c1d95; }
.badge-mixed    { background: #2b1f0d; color: #fbbf24; border: 1px solid #92400e; }

.chat-user {
    background: #0a1628; border: 1px solid #1e3a5f;
    border-radius: 12px 12px 4px 12px; padding: 14px 18px;
    margin: 8px 0; margin-left: 15%; color: #c9d1e0; font-size: 15px;
}
.chat-ai {
    background: #0d1117; border: 1px solid #1e2d45;
    border-radius: 12px 12px 12px 4px; padding: 14px 18px;
    margin: 8px 0; margin-right: 15%; color: #c9d1e0; font-size: 15px; line-height: 1.7;
}
.chat-label { font-family: 'JetBrains Mono', monospace; font-size: 10px;
    letter-spacing: 2px; text-transform: uppercase; margin-bottom: 6px; }
.chat-label-user { color: #0072ff; }
.chat-label-ai   { color: #7b2ff7; }

[data-testid="stSidebar"] { background: #060a10; border-right: 1px solid #1e2d45; }
[data-testid="stSidebar"] label { color: #4a6080 !important; font-size: 11px !important;
    letter-spacing: 1.5px; text-transform: uppercase; }

.stTextInput input, .stTextArea textarea {
    background: #0d1117 !important; border: 1px solid #1e2d45 !important;
    border-radius: 10px !important; color: #c9d1e0 !important;
}
.gem-divider { height: 1px; background: linear-gradient(90deg, transparent, #1e2d45, transparent); margin: 24px 0; }
.token-pill {
    background: #0d1117; border: 1px solid #1e2d45; border-radius: 20px;
    padding: 4px 12px; font-family: 'JetBrains Mono', monospace;
    font-size: 11px; color: #4a6080; display: inline-block;
}
</style>
""", unsafe_allow_html=True)

# ── Sidebar ────────────────────────────────────────────────────────────────────
with st.sidebar:
    st.markdown("<p style='color:#00c6ff; font-family:JetBrains Mono,monospace; font-size:11px; letter-spacing:2px; text-transform:uppercase;'>Configuration</p>", unsafe_allow_html=True)
    st.markdown("<div style='height:1px; background:#1e2d45; margin-bottom:16px;'></div>", unsafe_allow_html=True)

    api_key = st.text_input("Gemini API Key", type="password", placeholder="AIza...")
    st.caption("Get your key at [aistudio.google.com](https://aistudio.google.com/app/apikey)")

    st.markdown("<div style='height:1px; background:#1e2d45; margin:16px 0;'></div>", unsafe_allow_html=True)
    model_choice = st.selectbox("Model", ["gemini-2.5-flash-lite","gemini-2.5-flash","gemini-2.5-pro",])
    temperature  = st.slider("Temperature", 0.0, 1.0, 0.3, 0.1)
    max_tokens   = st.slider("Max Output Tokens", 256, 4096, 1024, 128)

    st.markdown("<div style='height:1px; background:#1e2d45; margin:16px 0;'></div>", unsafe_allow_html=True)
    st.markdown("<p style='color:#4a6080; font-size:11px; text-align:center;'>Research Assistant v1.0<br>Powered by Google Gemini</p>", unsafe_allow_html=True)

# ── Hero ───────────────────────────────────────────────────────────────────────
st.markdown("""
<div class='hero'>
    <div class='hero-title'>Research Assistant</div>
    <div class='hero-sub'>// pdf_summarizer · sentiment_tracker · chat_interface · powered_by_gemini</div>
</div>
""", unsafe_allow_html=True)

# ── Init Gemini client ─────────────────────────────────────────────────────────
client = None
if api_key:
    try:
        genai.configure(api_key=api_key)
        client = genai.GenerativeModel(
            model_name=model_choice,
            generation_config=genai.types.GenerationConfig(
                temperature=temperature,
                max_output_tokens=max_tokens,
            )
        )
    except Exception as e:
        st.error(f"Gemini init error: {e}")

def call_gemini(prompt: str, system: str = "") -> str:
    if not client:
        return "Please enter your Gemini API key in the sidebar."
    try:
        full_prompt = f"{system}\n\n{prompt}" if system else prompt
        response = client.generate_content(full_prompt)
        return response.text
    except Exception as e:
        return f"API error: {e}"

# ── Mode selector ──────────────────────────────────────────────────────────────
MODES = {"PDF Summarizer": "pdf", "Sentiment Tracker": "sentiment", "Research Chatbot": "chat"}
mode_label = st.radio("Select Mode", list(MODES.keys()), horizontal=True, label_visibility="collapsed")
mode = MODES[mode_label]
st.markdown("<div class='gem-divider'></div>", unsafe_allow_html=True)

# ══════════════════════════════════════════════════════════════════════════════
# MODE 1 — PDF SUMMARIZER
# ══════════════════════════════════════════════════════════════════════════════
if mode == "pdf":
    st.markdown("<h3 style='color:#c9d1e0;'>PDF Summarizer</h3>", unsafe_allow_html=True)
    st.markdown("<p style='color:#4a6080; font-size:14px; margin-bottom:20px;'>Upload any PDF — research paper, report, article — and get an instant structured summary.</p>", unsafe_allow_html=True)

    uploaded = st.file_uploader("Drop your PDF here", type=["pdf"])

    col_a, col_b = st.columns(2)
    with col_a:
        summary_style = st.selectbox("Summary Style", [
            "Executive Summary (concise)",
            "Detailed Academic Summary",
            "Bullet Points & Key Facts",
            "ELI5 — Explain Like I'm 5",
        ])
    with col_b:
        focus_area = st.text_input("Focus on (optional)", placeholder="e.g. methodology, results...")

    if uploaded:
        with st.spinner("Extracting text from PDF..."):
            try:
                pdf_doc   = fitz.open(stream=uploaded.read(), filetype="pdf")
                pages     = [page.get_text() for page in pdf_doc]
                full_text = "\n\n".join(pages)
                word_count = len(full_text.split())
                st.markdown(f"<span class='token-pill'>📄 {pdf_doc.page_count} pages · ~{word_count:,} words extracted</span>", unsafe_allow_html=True)
            except Exception as e:
                st.error(f"PDF extraction failed: {e}")
                full_text = ""

        if full_text.strip():
            truncated = " ".join(full_text.split()[:12000])
            if word_count > 12000:
                st.warning("Document is large — summarizing first 12,000 words.")

            if st.button("Generate Summary", type="primary"):
                focus_str = f"\nSpecifically focus on: {focus_area}" if focus_area else ""
                style_map = {
                    "Executive Summary (concise)":  "Write a concise executive summary (200-300 words) with a 1-sentence TL;DR at the top.",
                    "Detailed Academic Summary":    "Write a detailed academic summary covering: Background, Objectives, Methodology, Key Findings, Conclusions, and Limitations.",
                    "Bullet Points & Key Facts":    "Summarize using structured bullet points. Include: Main Topic, Key Arguments (5-8 bullets), Important Data/Stats, and Takeaways.",
                    "ELI5 — Explain Like I'm 5":    "Explain this document as if talking to a curious 10-year-old. Use simple words and analogies.",
                }
                system = "You are an expert research analyst. Be precise, insightful, and well-structured."
                prompt = f"{style_map[summary_style]}{focus_str}\n\nDocument content:\n\"\"\"\n{truncated}\n\"\"\""

                with st.spinner("Gemini is reading and summarizing..."):
                    result = call_gemini(prompt, system)

                st.markdown("<div class='result-card'><h4>// Summary Output</h4>", unsafe_allow_html=True)
                st.markdown(result)
                st.markdown("</div>", unsafe_allow_html=True)

                st.markdown("<div class='gem-divider'></div>", unsafe_allow_html=True)
                st.markdown("<p style='color:#4a6080; font-size:13px;'>Ask a follow-up question about this document:</p>", unsafe_allow_html=True)
                followup = st.text_input("Your question", placeholder="What were the main limitations?")
                if followup and st.button("Ask"):
                    fq_prompt = f"Based on this document:\n\"\"\"\n{truncated}\n\"\"\"\n\nAnswer this question: {followup}"
                    with st.spinner("Thinking..."):
                        fq_result = call_gemini(fq_prompt, system)
                    st.markdown("<div class='result-card'><h4>// Answer</h4>", unsafe_allow_html=True)
                    st.markdown(fq_result)
                    st.markdown("</div>", unsafe_allow_html=True)

# ══════════════════════════════════════════════════════════════════════════════
# MODE 2 — SENTIMENT TRACKER
# ══════════════════════════════════════════════════════════════════════════════
elif mode == "sentiment":
    st.markdown("<h3 style='color:#c9d1e0;'>Sentiment Tracker</h3>", unsafe_allow_html=True)
    st.markdown("<p style='color:#4a6080; font-size:14px; margin-bottom:20px;'>Paste news headlines, tweets, reviews, or any text — get deep sentiment analysis with reasoning.</p>", unsafe_allow_html=True)

    input_mode = st.radio("Input type", ["Paste Text", "Multiple Headlines (one per line)"], horizontal=True)

    if input_mode == "Paste Text":
        user_text = st.text_area("Paste your text here", height=180, placeholder="Paste a news article, review, social media post...")
        texts = [user_text] if user_text.strip() else []
    else:
        raw   = st.text_area("Enter headlines (one per line)", height=180, placeholder="Markets rally as inflation surprises\nTech layoffs continue...")
        texts = [t.strip() for t in raw.split("\n") if t.strip()]

    domain = st.selectbox("Domain context", ["General / News", "Financial Markets", "Product Reviews", "Social Media", "Scientific / Research"])

    if texts and st.button("Analyze Sentiment", type="primary"):
        system = f"""You are an expert sentiment analysis engine for {domain}.
For each text, respond ONLY with a valid JSON array. Each object must have:
- "text": original input truncated to 80 chars
- "sentiment": one of Positive, Negative, Neutral, Mixed
- "score": confidence 0.0 to 1.0
- "emotions": list of up to 3 emotions
- "key_phrases": list of up to 3 influential phrases
- "reasoning": 1-2 sentence explanation
Return ONLY the JSON array, no markdown, no extra text."""

        items_str = "\n".join([f"{i+1}. {t}" for i, t in enumerate(texts)])
        prompt    = f"Analyze the sentiment of these {len(texts)} text(s):\n\n{items_str}"

        with st.spinner("Analyzing sentiment..."):
            raw_result = call_gemini(prompt, system)

        try:
            clean   = re.sub(r"```json|```", "", raw_result).strip()
            results = json.loads(clean)
            if not isinstance(results, list):
                results = [results]
        except Exception:
            st.error("Could not parse structured response. Raw output:")
            st.code(raw_result)
            results = []

        if results:
            sentiments  = [r.get("sentiment", "Neutral") for r in results]
            sent_counts = Counter(sentiments)

            m1, m2, m3, m4 = st.columns(4)
            def sent_metric(col, label, count, color):
                col.markdown(f"""
                <div style='background:#0d1117; border:1px solid #1e2d45; border-radius:12px; padding:16px; text-align:center;'>
                    <div style='font-size:11px; font-family:JetBrains Mono,monospace; letter-spacing:2px; color:{color}; text-transform:uppercase;'>{label}</div>
                    <div style='font-size:2rem; font-weight:800; color:{color}; margin-top:4px;'>{count}</div>
                </div>""", unsafe_allow_html=True)

            sent_metric(m1, "Positive", sent_counts.get("Positive", 0), "#4ade80")
            sent_metric(m2, "Negative", sent_counts.get("Negative", 0), "#f87171")
            sent_metric(m3, "Neutral",  sent_counts.get("Neutral",  0), "#a78bfa")
            sent_metric(m4, "Mixed",    sent_counts.get("Mixed",    0), "#fbbf24")

            st.markdown("<div class='gem-divider'></div>", unsafe_allow_html=True)

            badge_map = {"Positive": "badge-positive", "Negative": "badge-negative",
                         "Neutral": "badge-neutral", "Mixed": "badge-mixed"}

            for i, r in enumerate(results):
                sent      = r.get("sentiment", "Neutral")
                score     = r.get("score", 0)
                emotions  = r.get("emotions", [])
                phrases   = r.get("key_phrases", [])
                reason    = r.get("reasoning", "")
                badge_cls = badge_map.get(sent, "badge-neutral")
                orig_text = texts[i] if i < len(texts) else r.get("text", "")

                emotions_html = " ".join([f"<span style='background:#1a1a2b;border:1px solid #2d2d4a;border-radius:20px;padding:3px 10px;font-size:11px;color:#a78bfa;font-family:JetBrains Mono,monospace;'>{e}</span>" for e in emotions])
                phrases_html  = " ".join([f"<span style='background:#0d2218;border:1px solid #14532d;border-radius:20px;padding:3px 10px;font-size:11px;color:#4ade80;font-family:JetBrains Mono,monospace;'>\"{p}\"</span>" for p in phrases])

                st.markdown(f"""
                <div class='result-card'>
                    <div style='display:flex;justify-content:space-between;align-items:flex-start;margin-bottom:10px;'>
                        <div style='color:#c9d1e0;font-size:14px;flex:1;margin-right:12px;'>{orig_text[:200]}</div>
                        <div>
                            <span class='badge {badge_cls}'>{sent}</span>
                            <span style='font-family:JetBrains Mono,monospace;font-size:11px;color:#4a6080;margin-left:8px;'>{score:.0%}</span>
                        </div>
                    </div>
                    <div style='margin-bottom:8px;'>{emotions_html}</div>
                    <div style='margin-bottom:8px;'>{phrases_html}</div>
                    <div style='color:#4a6080;font-size:13px;font-style:italic;'>{reason}</div>
                </div>""", unsafe_allow_html=True)

            st.markdown("<div class='gem-divider'></div>", unsafe_allow_html=True)
            if st.button("Generate Overall Narrative"):
                narr_prompt = f"Given these {len(results)} analyzed texts in the {domain} domain, write a 3-4 sentence narrative summary of the overall sentiment landscape, key themes, and notable patterns."
                with st.spinner("Writing narrative..."):
                    narrative = call_gemini(narr_prompt, "You are a senior analyst writing a concise narrative report.")
                st.markdown("<div class='result-card'><h4>// Narrative Summary</h4>", unsafe_allow_html=True)
                st.markdown(narrative)
                st.markdown("</div>", unsafe_allow_html=True)

# ══════════════════════════════════════════════════════════════════════════════
# MODE 3 — RESEARCH CHATBOT
# ══════════════════════════════════════════════════════════════════════════════
elif mode == "chat":
    st.markdown("<h3 style='color:#c9d1e0;'>Research Chatbot</h3>", unsafe_allow_html=True)
    st.markdown("<p style='color:#4a6080; font-size:14px; margin-bottom:20px;'>Chat with Gemini about any research topic. Upload a PDF for context-aware conversation.</p>", unsafe_allow_html=True)

    with st.expander("Attach PDF context (optional)"):
        chat_pdf    = st.file_uploader("Upload PDF for context", type=["pdf"], key="chat_pdf")
        pdf_context = ""
        if chat_pdf:
            try:
                doc         = fitz.open(stream=chat_pdf.read(), filetype="pdf")
                pdf_context = "\n\n".join([p.get_text() for p in doc])
                pdf_context = " ".join(pdf_context.split()[:8000])
                st.success(f"PDF loaded — {doc.page_count} pages as context")
            except Exception as e:
                st.error(f"PDF error: {e}")

    persona = st.selectbox("Assistant Persona", [
        "Research Scientist — rigorous and precise",
        "Data Analyst — quantitative and evidence-based",
        "Professor — educational and thorough",
        "Startup Advisor — practical and action-oriented",
    ])
    persona_prompts = {
        "Research Scientist — rigorous and precise":      "You are a rigorous research scientist. Be precise, cite reasoning, and acknowledge uncertainty.",
        "Data Analyst — quantitative and evidence-based": "You are a senior data analyst. Prioritize data, numbers, and evidence. Be concise.",
        "Professor — educational and thorough":           "You are a university professor. Explain thoroughly with examples and step-by-step reasoning.",
        "Startup Advisor — practical and action-oriented":"You are a startup advisor. Be direct, focus on practical implications and action steps.",
    }
    system_persona = persona_prompts[persona]
    if pdf_context:
        system_persona += f"\n\nYou have access to this document as context:\n\"\"\"\n{pdf_context}\n\"\"\"\nReference it when relevant."

    if "chat_history" not in st.session_state:
        st.session_state.chat_history = []

    # Render history
    if not st.session_state.chat_history:
        st.markdown("""
        <div style='text-align:center;padding:40px;color:#2a3a50;'>
            <div style='font-size:48px;margin-bottom:12px;'>⬡</div>
            <div style='font-family:JetBrains Mono,monospace;font-size:12px;letter-spacing:2px;'>ASK ANYTHING TO BEGIN</div>
        </div>""", unsafe_allow_html=True)

    for msg in st.session_state.chat_history:
        if msg["role"] == "user":
            st.markdown(f"""
            <div class='chat-user'>
                <div class='chat-label chat-label-user'>// you</div>
                {msg["content"]}
            </div>""", unsafe_allow_html=True)
        else:
            st.markdown(f"""
            <div class='chat-ai'>
                <div class='chat-label chat-label-ai'>// gemini · {model_choice}</div>
                {msg["content"]}
            </div>""", unsafe_allow_html=True)

    st.markdown("<div style='height:12px;'></div>", unsafe_allow_html=True)
    c_input, c_btn, c_clear = st.columns([8, 1.2, 1.2])
    with c_input:
        user_input = st.text_input("", placeholder="Ask a research question...", label_visibility="collapsed", key="chat_input")
    with c_btn:
        send = st.button("Send", type="primary", use_container_width=True)
    with c_clear:
        if st.button("Clear", use_container_width=True):
            st.session_state.chat_history = []
            st.rerun()

    st.markdown("<p style='color:#2a3a50;font-size:12px;margin:8px 0 4px 0;font-family:JetBrains Mono,monospace;letter-spacing:1px;'>SUGGESTED</p>", unsafe_allow_html=True)
    sugg_cols = st.columns(4)
    suggestions = ["Summarize the key findings", "What are the limitations?", "Explain the methodology", "What are the implications?"]
    for i, sugg in enumerate(suggestions):
        if sugg_cols[i].button(sugg, key=f"sugg_{i}", use_container_width=True):
            user_input = sugg
            send = True

    if send and user_input.strip():
        st.session_state.chat_history.append({"role": "user", "content": user_input})

        history_str = ""
        for msg in st.session_state.chat_history[:-1][-10:]:
            role = "User" if msg["role"] == "user" else "Assistant"
            history_str += f"{role}: {msg['content']}\n\n"

        full_prompt = f"""{system_persona}

Conversation history:
{history_str}
User: {user_input}
Respond helpfully and concisely."""

        with st.spinner("Gemini is thinking..."):
            reply = call_gemini(full_prompt)

        st.session_state.chat_history.append({"role": "assistant", "content": reply})
        st.rerun()

# ── Footer ─────────────────────────────────────────────────────────────────────
st.markdown("""
<div style='text-align:center; color:#2a3a50; font-size:12px; margin-top:40px;
            padding-top:20px; border-top:1px solid #1e2d45;
            font-family:JetBrains Mono,monospace; letter-spacing:1px;'>
    RESEARCH ASSISTANT · POWERED BY GOOGLE GEMINI ·
    <a href='https://aistudio.google.com' style='color:#00c6ff; text-decoration:none;'>GET API KEY</a>
</div>
""", unsafe_allow_html=True)
