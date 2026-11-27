import streamlit as st
import numpy as np
import scipy.integrate as integrate
import sympy as sp
import plotly.graph_objects as go
import json
import re
import traceback
from groq import Groq

st.set_page_config(
    page_title="NexusSTEM Ethiopia | Autonomous Universal Knowledge & Simulation OS",
    page_icon="🇪🇹",
    layout="centered"
)

# --- FLAGSHIP HEADER ---
st.title("🇪🇹 NexusSTEM Universal OS")
st.caption("Autonomous Self-Healing Scientific Simulation, First-Principles Reasoning & National Innovation Infrastructure")

# --- SILENT BACKEND ENGINE INITIALIZATION ---
api_key = ""
try:
    if "GROQ_API_KEY" in st.secrets:
        api_key = st.secrets["GROQ_API_KEY"]
except Exception:
    pass

# --- AUTONOMOUS MODEL ROUTER ---
def select_optimal_reasoning_engine(client):
    preferred = [
        "openai/gpt-oss-120b",
        "qwen/qwen3.8-27b",
        "openai/gpt-oss-20b",
        "llama-3.3-70b-versatile",
        "llama-3.1-8b-instant"
    ]
    try:
        available = [m.id for m in client.models.list().data]
        for model_id in preferred:
            if model_id in available:
                return model_id
        for m_id in available:
            if not any(x in m_id.lower() for x in ["whisper", "guard", "orpheus"]):
                return m_id
    except Exception:
        pass
    return "openai/gpt-oss-120b"

# --- SELF-HEALING AUTONOMOUS SCIENTIFIC SYNTHESIZER ---
def synthesize_and_verify(client, query, domain, level, lang, max_retries=3):
    engine_id = select_optimal_reasoning_engine(client)

    language_rules = {
        "English": "Write all explanations, labels, titles, questions, and engineering insights in clear, authoritative academic English.",
        "Afaan Oromoo (Qubee)": (
            "Write all explanations, parameter labels, titles, questions, and insights in natural, fluent, grammatically accurate Afaan Oromoo (Qubee) "
            "using authentic Ethiopian academic terminology (e.g., Humni = Force, Saffisa = Velocity, Guutinsa = Acceleration, Anniyoo = Energy, "
            "Hanga = Mass, Ho'a = Heat, Elektiriikii = Electricity, Maagneetiizimii = Magnetism, Herrega = Mathematics, Keemistirii = Chemistry). "
            "Never produce broken word-for-word translations; write with the clarity of a native Oromo university professor."
        ),
        "Amharic (አማርኛ)": (
            "Write all explanations, parameter labels, titles, questions, and insights in natural, fluent, grammatically accurate Amharic (አማርኛ) "
            "using authentic Ethiopian academic terminology (e.g., ኃይል = Force, ፍጥነት = Velocity, ሽምጠጣ = Acceleration, ጉልበት = Energy, "
            "መጠነ-ቁስ = Mass, ሙቀት = Heat, ኤሌክትሪክ = Electricity, ሒሳብ = Mathematics, ኬሚስትሪ = Chemistry). "
            "Never produce broken literal translations; write with the clarity of a native Ethiopian university professor."
        ),
        "Trilingual (English + Afaan Oromoo + Amharic)": (
            "Present the explanation, Socratic question, and real-world impact cleanly structured in three distinct sections: "
            "1) English, 2) Fluent Native Afaan Oromoo (Qubee), and 3) Fluent Native Amharic (አማርኛ)."
        )
    }[lang]

    base_prompt = f"""
    You are NexusSTEM OS, an autonomous scientific discovery engine, self-healing computational simulator, and master educator created in Ethiopia.
    Target Discipline: {domain}
    Academic / Research Level: {level}
    Language Directive: {language_rules}
    User Problem / Phenomenon: "{query}"

    Reason deeply from first principles. Synthesize a completely custom, interactive 2D or 3D computational model using `numpy`, `scipy.integrate`, `sympy`, and `plotly.graph_objects` (`go`).
    - Choose clear, visual 2D interactive plots (`go.Scatter`, `go.Bar`) for Elementary/Middle School or inherently 1D/2D phenomena.
    - Choose interactive 3D visualizations (`go.Scatter3d`, `go.Surface`) for spatial physics fields, molecular structures, planetary orbits, wavefunctions, or multi-variable surfaces.

    Return ONLY valid JSON with these exact keys (no markdown fences, no extra text outside JSON):
    {{
      "title": "Clear title of the concept or system in the target language",
      "subject_detected": "Specific scientific or engineering subfield",
      "visualization_type": "2D Interactive Model or 3D Spatial Model",
      "first_principles_investigation": "Deep investigation in the target language: 1) Core phenomenon & mechanism, 2) Key assumptions & boundary conditions, 3) Step-by-step derivation from fundamental laws",
      "misconception_trap": "The exact conceptual trap where students or engineers make errors on this topic and how to avoid it (in the target language)",
      "ethiopia_global_impact": "Concrete engineering application to Ethiopian national infrastructure (GERD hydropower, solar microgrids, agriculture, telecom, healthcare, aerospace) and global innovation (in the target language)",
      "governing_equations": "Governing formula(s) or mathematical relationships in clean LaTeX format",
      "socratic_challenge": "Predictive thinking question challenging the learner to predict behavior before adjusting sliders (in the target language)",
      "parameters": {{
        "p1": {{"label": "Parameter 1 name with units (in target language)", "min": 0.1, "max": 10.0, "default": 2.0}},
        "p2": {{"label": "Parameter 2 name with units (in target language)", "min": 0.1, "max": 10.0, "default": 1.0}}
      }},
      "simulation_code": "Valid Python code defining `def run_sim(params):` using `np`, `integrate`, `sp`, and `go`. Read parameter values via `params['p1']`, etc., compute the mathematical/scientific model accurately, and return a Plotly Figure `fig`. Do NOT call `fig.show()`. Label all axes clearly with units."
    }}
    """

    error_feedback = ""
    for attempt in range(1, max_retries + 1):
        res = client.chat.completions.create(
            model=engine_id,
            messages=[
                {"role": "system", "content": "You are an autonomous scientific simulation synthesizer. Output strictly valid JSON only. Never wrap JSON in markdown fences."},
                {"role": "user", "content": base_prompt + error_feedback}
            ],
            temperature=0.2
        )
        raw_text = res.choices.message.content.strip()
        clean_json = re.sub(r"^```json|^```|```$", "", raw_text, flags=re.MULTILINE).strip()

        try:
            data = json.loads(clean_json)
            test_params = {k: float(v["default"]) for k, v in data["parameters"].items()}
            exec_env = {"np": np, "integrate": integrate, "sp": sp, "go": go}
            exec(data["simulation_code"], exec_env)
            test_fig = exec_env["run_sim"](test_params)
            if test_fig is None:
                raise ValueError("run_sim(params) returned None.")
            data["healing_attempts"] = attempt
            return data
        except Exception as e:
            tb = traceback.format_exc()
            error_feedback = f"""
            \n\nSELF-HEALING FIX REQUIRED (Attempt {attempt} failed):
            Error: {str(e)}
            Traceback: {tb}
            Fix the bug completely and return ONLY valid JSON.
            """
    raise RuntimeError("Self-healing engine could not converge on this phrasing. Try clarifying the physical or mathematical parameters.")

# --- MULTIDISCIPLINARY & TRILINGUAL INTERFACE ---
col1, col2, col3 = st.columns(3)
with col1:
    domain = st.selectbox(
        "🧬 Discipline:",
        ["Auto-Detect Any Subject", "Physics", "Mathematics", "Chemistry", "Biology & Medicine", "Computer Science & AI", "Engineering & Energy", "Economics & Systems"]
    )
with col2:
    level = st.selectbox(
        "🎓 Level:",
        ["Elementary (Grades 1-6)", "High School (Grades 7-12)", "University BSc", "Graduate / Research"]
    )
with col3:
    lang = st.selectbox(
        "🌍 Language:",
        ["English", "Afaan Oromoo (Qubee)", "Amharic (አማርኛ)", "Trilingual (English + Afaan Oromoo + Amharic)"]
    )

query = st.text_area(
    "🔬 Ask ANY Problem, Concept, or Engineering System:",
    value="3D spiral trajectory of a charged particle in a magnetic field"
)

if st.button("🧠 Investigate & Synthesize Autonomous Lab", use_container_width=True):
    if not api_key:
        st.error("System Notice: Server compute engine is awaiting initialization in administrator secrets.")
    else:
        with st.spinner("🔬 Reasoning from first principles & running self-healing verification..."):
            try:
                client = Groq(api_key=api_key)
                lab_data = synthesize_and_verify(client, query, domain, level, lang)
                st.session_state["nexus_lab"] = lab_data
            except Exception as e:
                st.error(f"Engine Notice: {e}")

# --- DISPLAY VERIFIED INTERACTIVE LAB & DOWNLOADABLE REPORT ---
if "nexus_lab" in st.session_state:
    lab = st.session_state["nexus_lab"]
    st.divider()
    st.subheader(f"🌐 {lab['title']}")
    st.caption(f"Discipline: **{lab['subject_detected']}** | Mode: **{lab['visualization_type']}** | Self-Healing Check: **Verified (Pass {lab.get('healing_attempts', 1)})**")

    st.latex(lab["governing_equations"])
    st.info(f"🤔 **Predict First (Scientific Mindset):** {lab['socratic_challenge']}")

    st.markdown("### 🎛️ Live Interactive Parameters")
    live_params = {}
    for key, meta in lab["parameters"].items():
        live_params[key] = st.slider(
            label=meta["label"],
            min_value=float(meta["min"]),
            max_value=float(meta["max"]),
            value=float(meta["default"])
        )

    try:
        exec_env = {"np": np, "integrate": integrate, "sp": sp, "go": go}
        exec(lab["simulation_code"], exec_env)
        fig = exec_env["run_sim"](live_params)
        fig.update_layout(height=520, margin=dict(l=10, r=10, b=10, t=40))
        st.plotly_chart(fig, use_container_width=True)
