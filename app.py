from __future__ import annotations

import pandas as pd
import streamlit as st
from dotenv import load_dotenv

from resume_screener import (
    baseline_keyword_score,
    extract_text_from_upload,
    genai_score_resume,
    results_to_dicts,
)

load_dotenv()

st.set_page_config(page_title="AI Resume Screening Assistant", page_icon="📄", layout="wide")

st.title("AI Resume Screening and Ranking Assistant")
st.caption("A narrow GenAI workflow for entry-level hiring. Human review is required for all decisions.")

with st.sidebar:
    st.header("Settings")
    method = st.radio(
        "Screening method",
        ["GenAI scoring", "Baseline keyword scoring"],
        help="Use baseline mode if you do not have an API key or want to compare against the status quo.",
    )
    model = st.text_input("OpenAI model", value="gpt-4o-mini")
    st.warning("Do not upload private data or PII for class demos. Use synthetic or anonymized resumes.")

st.subheader("1. Job description")
job_description = st.text_area(
    "Paste one entry-level job description",
    height=180,
    placeholder="Example: Entry-level Data Analyst role requiring SQL, Excel, Python, dashboards, communication...",
)

st.subheader("2. Upload resumes")
uploads = st.file_uploader(
    "Upload one or more resumes (.txt, .pdf, .docx)",
    type=["txt", "pdf", "docx"],
    accept_multiple_files=True,
)

run = st.button("Screen resumes", type="primary")

if run:
    if not job_description.strip():
        st.error("Please paste a job description first.")
    elif not uploads:
        st.error("Please upload at least one resume.")
    else:
        results = []
        errors = []
        progress = st.progress(0)
        for i, upload in enumerate(uploads, start=1):
            try:
                text = extract_text_from_upload(upload)
                if method == "Baseline keyword scoring":
                    result = baseline_keyword_score(text, job_description, upload.name)
                else:
                    result = genai_score_resume(text, job_description, upload.name, model=model)
                results.append(result)
            except Exception as exc:
                errors.append(f"{upload.name}: {exc}")
            progress.progress(i / len(uploads))

        if errors:
            st.error("Some files could not be processed:\n" + "\n".join(errors))

        if results:
            rows = results_to_dicts(results)
            df = pd.DataFrame(rows)[[
                "rank", "candidate_name", "score", "recommendation", "matched_skills", "strengths", "gaps", "explanation", "method"
            ]]
            st.subheader("3. Ranked candidate list")
            st.dataframe(df, use_container_width=True, hide_index=True)
            st.download_button(
                "Download CSV results",
                data=df.to_csv(index=False).encode("utf-8"),
                file_name="screening_results.csv",
                mime="text/csv",
            )

            st.subheader("4. Human review checklist")
            st.markdown(
                """
                - Check whether the explanation is supported by resume evidence.  
                - Review gaps and transferable experience manually.  
                - Do not use the score as a final hiring decision.  
                - Watch for bias, missing context, and overconfidence.
                """
            )
