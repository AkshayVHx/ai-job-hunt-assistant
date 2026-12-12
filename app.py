import streamlit as st

from src.llm import extract_skills
from src.matcher import match_skills
from src.parser import extract_text_from_pdf

st.set_page_config(page_title="AI Job Hunt Assistant", page_icon="🎯")
st.title("🎯 AI Job Hunt Assistant")
st.caption("Upload your resume, paste a job description, see how well you match.")

resume_file = st.file_uploader("Resume (PDF)", type="pdf")
jd_text = st.text_area("Job description", height=250)

if st.button("Analyze", type="primary"):
    if not resume_file or not jd_text.strip():
        st.warning("Please upload a resume and paste a job description.")
        st.stop()

    with st.spinner("Reading your resume..."):
        resume_text = extract_text_from_pdf(resume_file)
    if not resume_text:
        st.error("Could not read text from this PDF. Is it a scanned image?")
        st.stop()

    with st.spinner("Extracting skills with Claude..."):
        resume_skills = extract_skills(resume_text, "resume")
        jd_skills = extract_skills(jd_text, "job description")

    result = match_skills(resume_skills, jd_skills)

    st.metric("Match score", f"{result['score']}%")
    st.progress(result["score"] / 100)

    col1, col2 = st.columns(2)
    with col1:
        st.subheader("✅ You have")
        st.write(", ".join(result["matched"]) or "None found")
    with col2:
        st.subheader("⚠️ Missing")
        st.write(", ".join(result["missing"]) or "Nothing missing")
