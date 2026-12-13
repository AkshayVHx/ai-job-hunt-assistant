import streamlit as st

from src.llm import extract_skills, tailor_bullets, write_cover_letter
from src.matcher import match_skills
from src.parser import extract_text_from_pdf

st.set_page_config(page_title="AI Job Hunt Assistant", page_icon="🎯")
st.title("🎯 AI Job Hunt Assistant")
st.caption("Upload your resume, paste a job description, then match, tailor, and write.")

resume_file = st.file_uploader("Resume (PDF)", type="pdf")
jd_text = st.text_area("Job description", height=250)
col_a, col_b = st.columns(2)
company = col_a.text_input("Company (optional)")
role = col_b.text_input("Role (optional)")

if st.button("Analyze", type="primary"):
    if not resume_file or not jd_text.strip():
        st.warning("Please upload a resume and paste a job description.")
        st.stop()

    with st.spinner("Reading your resume..."):
        resume_text = extract_text_from_pdf(resume_file)
    if not resume_text:
        st.error("Could not read text from this PDF. Is it a scanned image?")
        st.stop()

    with st.spinner("Extracting skills..."):
        resume_skills = extract_skills(resume_text, "resume")
        jd_skills = extract_skills(jd_text, "job description")

    # Keep everything in session_state, because Streamlit reruns the script on every click.
    st.session_state["analysis"] = {
        "resume_text": resume_text,
        "jd_text": jd_text,
        "result": match_skills(resume_skills, jd_skills),
    }
    st.session_state.pop("bullets", None)
    st.session_state.pop("letter", None)

analysis = st.session_state.get("analysis")
if analysis:
    tab_match, tab_bullets, tab_letter = st.tabs(["Match", "Tailored bullets", "Cover letter"])

    with tab_match:
        result = analysis["result"]
        st.metric("Match score", f"{result['score']}%")
        st.progress(result["score"] / 100)
        c1, c2 = st.columns(2)
        with c1:
            st.subheader("✅ You have")
            st.write(", ".join(result["matched"]) or "None found")
        with c2:
            st.subheader("⚠️ Missing")
            st.write(", ".join(result["missing"]) or "Nothing missing")

    with tab_bullets:
        st.caption("Built only from facts in your resume. Check every line before using it.")
        if st.button("Generate tailored bullets"):
            with st.spinner("Writing bullets..."):
                st.session_state["bullets"] = tailor_bullets(
                    analysis["resume_text"], analysis["jd_text"]
                )
        if "bullets" in st.session_state:
            st.markdown(st.session_state["bullets"])

    with tab_letter:
        st.caption("Edit the draft below. Make sure every claim is true before you send it.")
        if st.button("Write cover letter"):
            with st.spinner("Writing cover letter..."):
                st.session_state["letter"] = write_cover_letter(
                    analysis["resume_text"], analysis["jd_text"], company, role
                )
        if "letter" in st.session_state:
            st.text_area("Cover letter", key="letter", height=400)