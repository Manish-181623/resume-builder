import streamlit as st
from frontend.utils import upload_resume, generate_resume, convert_md_to_pdf

# Page Config
st.set_page_config(page_title="AI Resume Builder", layout="wide")

st.title("🚀 AI Resume Builder")
st.markdown("Generate a professional resume or upgrade your existing one with AI.")

# Sidebar
with st.sidebar:
    st.header("Settings")
    st.info("Using Groq LLM Backend (Configured via .env)")
    
    template_id = st.selectbox(
        "Choose Template",
        ["standard", "tech", "creative", "minimal"],
        help="Select the style and tone of your resume."
    )
    
    st.info("This tool uses a powerful LangGraph backend to structure your resume.")

# Tabs
tab1, tab2 = st.tabs(["✨ Create New", "📈 Upgrade Existing"])

# --- TAB 1: CREATE NEW ---
with tab1:
    st.header("Build from Scratch")
    col1, col2 = st.columns(2)
    
    with col1:
        name = st.text_input("Full Name")
        email = st.text_input("Email")
        phone = st.text_input("Phone")
        linkedin = st.text_input("LinkedIn URL")
    
    with col2:
        experience = st.text_area("Experience (List jobs, dates, duties)")
        education = st.text_area("Education (Degrees, Schools)")
        projects = st.text_area("Projects (Title, Description, Link)")
        skills = st.text_area("Skills (Comma separated)")
    
    job_desc_scratch = st.text_area("Target Job Description (Optional)", height=150)
    
    if st.button("Generate Resume", key="gen_scratch"):
        with st.spinner("AI is crafting your resume..."):
            profile = {
                "name": name,
                "email": email,
                "phone": phone,
                "linkedin": linkedin,
                "experience": [experience],
                "education": [education],
                "projects": [projects],
                "skills": [skills],
                "template_id": template_id,
                "raw_text": f"Experience: {experience}\nEducation: {education}\nProjects: {projects}"
            }
            result = generate_resume(profile, job_description=job_desc_scratch)
            
            if result:
                st.success("Resume Generated!")
                st.session_state["resume_md"] = result.get("markdown_content")
                st.session_state["template_id"] = template_id  # Store template for PDF generation
            else:
                st.error("Failed to generate resume. Check backend connection.")

# --- TAB 2: UPGRADE EXISTING ---
with tab2:
    st.header("Upgrade with AI")
    uploaded_file = st.file_uploader("Upload your current Resume (PDF)", type=["pdf"])
    job_desc_upgrade = st.text_area("Target Job Description (for tailoring)", height=150)
    
    if st.button("Upgrade Resume", key="gen_upgrade"):
        if uploaded_file:
            with st.spinner("Analyzing PDF..."):
                upload_res = upload_resume(uploaded_file)
            
            if upload_res:
                extracted_text = upload_res.get("extracted_text", "")
                st.success(f"PDF Parsed! ({len(extracted_text)} chars)")
                
                with st.spinner("AI is polishing your resume..."):
                    # We pass empty profile, relying on extracted text
                    profile = {
                        "raw_text": "Extracted from PDF",
                        "template_id": template_id
                    }
                    result = generate_resume(profile, current_resume_text=extracted_text, job_description=job_desc_upgrade)
                    
                    if result:
                        st.success("Resume Upgraded!")
                        st.session_state["resume_md"] = result.get("markdown_content")
                        st.session_state["template_id"] = template_id  # Store template
                    else:
                        st.error("Generation failed.")
            else:
                st.error("Upload failed.")
        else:
            st.warning("Please upload a PDF first.")

# --- PREVIEW SECTION ---
if "resume_md" in st.session_state:
    st.divider()
    st.header("📄 Resume Preview")
    
    md_content = st.session_state["resume_md"]
    
    col_prev, col_code = st.columns([2, 1])
    
    with col_prev:
        st.markdown(md_content)
    
    with col_code:
        st.text_area("Markdown Source", md_content, height=400)
        
        c1, c2 = st.columns(2)
        with c1:
            st.download_button("💾 Download MD", md_content, file_name="resume.md")
        with c2:
            if st.button("📄 Download PDF"):
                with st.spinner("Generating PDF..."):
                    template = st.session_state.get("template_id", "standard")
                    pdf_bytes = convert_md_to_pdf(md_content, template)
                    if pdf_bytes:
                        st.download_button(
                            label="Confirm Download PDF",
                            data=pdf_bytes,
                            file_name="resume.pdf",
                            mime="application/pdf"
                        )
                    else:
                        st.error("Failed to generate PDF.")

