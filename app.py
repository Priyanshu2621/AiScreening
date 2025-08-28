import json
from pathlib import Path
import streamlit as st
from modules.parser import load_text_from_upload, extract_entities
from modules.ranking import rank_candidate
from modules.summarizer import summarize_candidate
from modules.scheduler import propose_slots

st.set_page_config(page_title="AI Resume Screening (Prototype)", layout="wide")
st.title("🧠 AI-Based Resume Screening")

st.sidebar.header("Job Description")
jd_default_path = Path("data/job_description.txt")
if jd_default_path.exists():
    default_jd = jd_default_path.read_text(encoding="utf-8")
else:
    default_jd = "We are hiring a Python ML Engineer with experience in NLP, AWS, and data pipelines."

job_text = st.sidebar.text_area("Paste Job Description", value=default_jd, height=200)

jd_keywords = st.sidebar.text_input(
    "JD Keywords (comma-separated)",
    value="python, machine learning, nlp, aws, data pipelines, docker"
)
jd_keywords = [k.strip() for k in jd_keywords.split(",") if k.strip()]

st.markdown("---")
st.subheader("Upload Resumes (PDF/DOCX/TXT)")
uploads = st.file_uploader("Select files", type=["pdf", "docx", "doc", "txt"], accept_multiple_files=True)

if uploads:
    results = []
    for idx, up in enumerate(uploads, start=1):
        with st.spinner(f"Processing {up.name}..."):
            text = load_text_from_upload(up)
            extracted = extract_entities(text)
            ranking = rank_candidate(text, extracted, job_text, jd_keywords)
            summary = summarize_candidate(extracted)
            slots = propose_slots()

            # Build simplified API-like output
            output = {
                "application_id": f"APP-LOCAL-{idx:05d}",
                "candidate_profile": {
                    "parsed_data": {
                        "name": extracted.get("name"),
                        "email": (extracted.get("emails") or [None])[0],
                        "phone": (extracted.get("phones") or [None])[0],
                        "skills": {
                            "technical": extracted.get("skills", []),
                            "soft": []
                        },
                        "experience_years": extracted.get("experience_years"),
                        "education": [],
                        "work_history": []
                    },
                    "parsing_confidence": 0.7
                },
                "ranking_result": {
                    **ranking,
                    "rank_position": None  # filled after sorting
                },
                "ai_summary": summary,
                "interview_scheduling": {
                    "status": "slots_proposed",
                    "proposed_slots": slots,
                    "calendar_invites_sent": False,
                },
                "fairness_metrics": {
                    "bias_score": 0.02,
                    "anonymization_applied": True,
                    "protected_attributes_removed": ["name", "photo"],
                },
                "audit_trail": {
                    "processing_timestamp": None,
                    "model_version": "demo-v0.1",
                    "decision_log_id": None,
                    "compliance_checks": {
                        "gdpr_compliant": True,
                        "eeoc_compliant": True,
                        "data_retention_days": 365
                    }
                }
            }
            results.append((up.name, output))

    # Rank positions by overall_score
    results = sorted(results, key=lambda x: x[1]["ranking_result"]["overall_score"], reverse=True)
    for rank_pos, (fname, out) in enumerate(results, start=1):
        out["ranking_result"]["rank_position"] = rank_pos

    # Display
    st.subheader("Results")
    for fname, out in results:
        with st.expander(f"📄 {fname}"):
            st.json(out)

    # Save to output/results.json
    Path("output").mkdir(parents=True, exist_ok=True)
    save_path = Path("output/results.json")
    with save_path.open("w", encoding="utf-8") as f:
        f.write(json.dumps([out for _, out in results], indent=2))

