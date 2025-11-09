import streamlit as st
import json, os, subprocess, datetime
from semantic_and_summarize import generate_summary
from evaluator import evaluate_prompt
from metrics_utils import compute_metrics

MEMORY_FILE = "memory.json"

# -------------------- Helper Functions --------------------
def load_memory():
    if os.path.exists(MEMORY_FILE):
        try:
            return json.load(open(MEMORY_FILE))
        except Exception:
            return {"history": []}
    return {"history": []}

def save_memory(mem):
    with open(MEMORY_FILE, "w") as f:
        json.dump(mem, f, indent=2)

def add_to_memory(entry):
    mem = load_memory()
    mem["history"].append(entry)
    mem["history"] = mem["history"][-20:]
    save_memory(mem)

# -------------------- Page Setup --------------------
st.set_page_config(
    page_title="Prompt Optimizer",
    layout="wide",
    page_icon=" "
)

# Custom CSS Styling for Gradient Theme
st.markdown("""
    <style>
    body {
        background: linear-gradient(135deg, #0f2027, #203a43, #2c5364);
        color: white;
    }
    .stApp {
        background: linear-gradient(160deg, #0f0c29, #302b63, #24243e);
    }
    h1, h2, h3, h4 {
        color: #F3F4F6;
        text-align: center;
        font-family: 'Segoe UI', sans-serif;
        font-weight: 700;
    }
    .stTextArea textarea {
        background-color: rgba(255,255,255,0.07);
        color: white !important;
        border-radius: 15px;
        font-size: 16px;
        border: 1px solid #3E4C59;
    }
    .stButton button {
        background: linear-gradient(90deg, #1CB5E0, #000851);
        color: white;
        border-radius: 12px;
        font-size: 18px;
        padding: 10px 20px;
        border: none;
        transition: 0.3s;
    }
    .stButton button:hover {
        background: linear-gradient(90deg, #5EE7DF, #B490CA);
        transform: scale(1.05);
    }
    .metric-card {
        background: rgba(255,255,255,0.08);
        padding: 15px 20px;
        border-radius: 12px;
        box-shadow: 0 0 15px rgba(0,0,0,0.3);
        margin-bottom: 10px;
    }
    .expander-header {
        color: #9BE2E8;
        font-weight: bold;
    }
    </style>
""", unsafe_allow_html=True)

# -------------------- UI Components --------------------
st.markdown("<h1>Context-Aware Prompt Optimization Dashboard</h1>", unsafe_allow_html=True)
st.markdown("<p style='text-align:center;'>Enhance, analyze, and benchmark your prompts with semantic optimization and Gemini evaluation.</p>", unsafe_allow_html=True)

prompt = st.text_area(" Enter your prompt:", height=180, placeholder="Type or paste your long prompt here...")

if st.button("🚀 Optimize and Evaluate Prompt"):
    if not prompt.strip():
        st.warning("⚠️ Please enter a valid prompt.")
    else:
        # Run parser to generate AST
        with open("nlc_input.txt", "w") as f:
            f.write(prompt)
        try:
            with open("ast.json", "w") as out:
                subprocess.run(["./nlc", "nlc_input.txt"], stdout=out, stderr=subprocess.PIPE, check=True)
        except Exception as e:
            st.error(f" Parser failed. Ensure './nlc' is compiled and available. Error: {e}")
            st.stop()

        # Optimize Prompt
        optimized = generate_summary("ast.json")

        st.info("🔍 Evaluating both prompts using **Gemini API**...")

        config = {
            "mode": "gemini",
            "model_id": "gemini-2.5-flash",
            "max_new_tokens": 250
        }

        # Evaluate both
        orig_out = evaluate_prompt(prompt, config)
        opt_out = evaluate_prompt(optimized, config)

        # Compute metrics
        metrics = compute_metrics(reference=orig_out, candidate=opt_out)

        # -------------------- Results Display --------------------
        st.markdown("<h2>📊 Evaluation Results</h2>", unsafe_allow_html=True)

        col1, col2 = st.columns(2)
        with col1:
            st.markdown("###  Original Prompt")
            st.markdown(f"<div class='metric-card'>{prompt}</div>", unsafe_allow_html=True)
            st.markdown("###  Gemini Response")
            st.caption(orig_out)
        with col2:
            st.markdown("###  Optimized Prompt")
            st.markdown(f"<div class='metric-card'>{optimized}</div>", unsafe_allow_html=True)
            st.markdown("###  Gemini Response (Optimized)")
            st.caption(opt_out)

        st.markdown("### 📈 Comparative Metrics")
        st.json(metrics)

        # Save history
        entry = {
            "timestamp": datetime.datetime.now().isoformat(),
            "prompt": prompt,
            "optimized": optimized,
            "orig_output": orig_out,
            "opt_output": opt_out,
            "metrics": metrics
        }
        add_to_memory(entry)

st.markdown("---")
st.markdown("<h2> Prompt Optimization History</h2>", unsafe_allow_html=True)

mem = load_memory()
if not mem["history"]:
    st.info("No history yet. Run an optimization first 🚀")
else:
    for e in reversed(mem["history"]):
        with st.expander(f"🕒 {e['timestamp']} — {e['prompt'][:60]}..."):

            st.write("**Original Prompt:**")
            st.caption(e["prompt"])
            st.write("**Optimized Prompt:**")
            st.caption(e["optimized"])
            st.write("**Gemini Output (Original):**")
            st.caption(e["orig_output"])
            st.write("**Gemini Output (Optimized):**")
            st.caption(e["opt_output"])
            st.write("**Metrics:**")
            st.json(e["metrics"])
