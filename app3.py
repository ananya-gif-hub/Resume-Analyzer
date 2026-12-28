import streamlit as st
from demo_utils import MAX_TEXT_CHARS, MAX_PDF_BYTES, extract_pdf_text, review

SAMPLE_RESUME = """Student developer with Python, JavaScript and React projects.
Built a Streamlit dashboard for data analysis using SQL.
Used Git and GitHub to manage coursework and project code."""
SAMPLE_JOB = """Junior developer: Python, SQL, React, JavaScript and Git.
Familiarity with Docker and AWS is useful. Build web applications and document projects."""

st.set_page_config(page_title="Resume Analyzer", page_icon="📄", layout="wide")
st.title("Resume Analyzer")
st.caption("Portfolio demo · TF-IDF text similarity and rule-based skill matching")
st.info("Use fictional or redacted content only. Uploaded documents and pasted text are sent to the hosting service for processing. This app does not intentionally save or share them with an external AI model. Not a hiring decision or ATS predictor.")

mode = st.radio("Input method", ["Fictional sample", "Paste redacted text", "Upload redacted PDF"], horizontal=True)
resume = ""
uploaded = None
job = ""
if mode == "Fictional sample":
    left, right = st.columns(2)
    with left:
        st.subheader("Sample resume")
        st.code(SAMPLE_RESUME, language=None)
    with right:
        st.subheader("Sample job description")
        st.code(SAMPLE_JOB, language=None)
    resume, job = SAMPLE_RESUME, SAMPLE_JOB
else:
    acknowledged = st.checkbox("I will use only fictional or redacted information.")
    if acknowledged:
        if mode == "Paste redacted text":
            resume = st.text_area("Redacted resume text", max_chars=MAX_TEXT_CHARS, height=180)
        else:
            uploaded = st.file_uploader("Redacted text-based resume PDF (max 2 MB, 6 pages)", type=["pdf"])
        job = st.text_area("Job description (no personal information)", max_chars=MAX_TEXT_CHARS, height=180)
    else:
        st.stop()

if st.button("Analyze", type="primary"):
    try:
        if mode == "Upload redacted PDF":
            if not uploaded:
                raise ValueError("Choose a redacted PDF first.")
            if uploaded.size > MAX_PDF_BYTES:
                raise ValueError("Use a PDF no larger than 2 MB.")
            resume = extract_pdf_text(uploaded.getvalue())
        result = review(resume, job)
    except ValueError as exc:
        st.warning(str(exc))
    else:
        a, b = st.columns(2)
        a.metric("Text similarity", f"{result['text_similarity']:.1f}%")
        coverage = result["skill_coverage"]
        b.metric("Recognized job skills covered", "N/A" if coverage is None else f"{coverage:.1f}%")
        st.caption("Text similarity measures vocabulary overlap. Skill coverage is limited to the app's skill list; neither is a hiring score.")
        for heading, key in [("Resume skills", "resume_skills"), ("Job skills", "job_skills"), ("Matching skills", "matched"), ("Skills not detected", "missing")]:
            st.subheader(heading)
            st.write(", ".join(result[key]) or "None detected.")
        st.subheader("Self-review suggestions")
        for suggestion in result["suggestions"]:
            st.write("- " + suggestion)
