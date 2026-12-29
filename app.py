import os
import fitz  # PyMuPDF
import google.generativeai as genai
import streamlit as st

st.set_page_config(page_title="AI Resume Analyzer", page_icon="📄", layout="centered")

st.title("📄 AI Resume Analyzer & ATS Scorer")
st.write("Upload your PDF resume and paste a job description to get an ATS score, skill gap analysis, and bullet-point improvements.")

api_key = st.text_input(
    "Google Gemini API Key",
    type="password",
    value=os.getenv("GEMINI_API_KEY", ""),
    help="Get your key from Google AI Studio. Never commit API keys to GitHub.",
)

uploaded_file = st.file_uploader("Upload Resume (PDF)", type=["pdf"])
job_description = st.text_area("Paste Job Description", height=180)


def extract_text_from_pdf(pdf_bytes: bytes) -> str:
    doc = fitz.open(stream=pdf_bytes, filetype="pdf")
    text = []
    for page in doc:
        text.append(page.get_text())
    return "\n".join(text).strip()


if st.button("Analyze Resume", type="primary"):
    if not api_key:
        st.error("Please enter your Google Gemini API key.")
    elif not uploaded_file:
        st.error("Please upload a PDF resume.")
    elif not job_description.strip():
        st.error("Please paste the target job description.")
    else:
        with st.spinner("Extracting text and analyzing with Gemini..."):
            resume_text = extract_text_from_pdf(uploaded_file.read())
            if not resume_text:
                st.error("Could not extract text from the PDF. Try a text-based PDF.")
            else:
                try:
                    genai.configure(api_key=api_key)
                    model = genai.GenerativeModel("gemini-1.5-flash")
                    prompt = f"""
You are an expert ATS (Applicant Tracking System) reviewer and technical recruiter.
Analyze the resume against the job description below and provide:

1. **ATS Match Score (0–100%)** with a short justification.
2. **Matching Skills** found in both the resume and job description.
3. **Missing Skills / Skill Gaps** to add or highlight.
4. **Bullet-Point Optimization**: Rewrite 3 weak bullet points from the resume into stronger, impact-driven bullets with action verbs and metrics.

### Resume:
{resume_text}

### Job Description:
{job_description}
"""
                    response = model.generate_content(prompt)
                    st.subheader("Analysis Result")
                    st.markdown(response.text)
                except Exception as exc:
                    st.error(f"Error calling Gemini API: {exc}")
