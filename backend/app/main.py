from fastapi import FastAPI, UploadFile, File, HTTPException
from dotenv import load_dotenv
import os

# Load env from .env file
load_dotenv(dotenv_path="backend/.env")

from fastapi.responses import Response
from backend.app.models import ResumeRequest, ResumeResponse, UserProfile
from backend.app.graph import app_graph
from backend.app.utils import extract_text_from_pdf, convert_markdown_to_pdf

app = FastAPI(title="Resume Builder API")

@app.post("/convert-pdf")
async def convert_pdf(request: dict):
    md_content = request.get("markdown")
    template_id = request.get("template_id", "standard")
    
    if not md_content:
        raise HTTPException(status_code=400, detail="No markdown content provided")
    
    pdf_bytes = convert_markdown_to_pdf(md_content, template_id)
    if not pdf_bytes:
        raise HTTPException(status_code=500, detail="Failed to convert PDF")
    
    return Response(
        content=pdf_bytes,
        media_type="application/pdf",
        headers={"Content-Disposition": "attachment; filename=resume.pdf"}
    )

@app.post("/upload")
async def upload_resume(file: UploadFile = File(...)):
    if not file.filename.endswith(".pdf"):
        raise HTTPException(status_code=400, detail="Only PDF files are supported")
    
    content = await file.read()
    text = extract_text_from_pdf(content)
    return {"filename": file.filename, "extracted_text": text}

@app.post("/generate", response_model=ResumeResponse)
async def generate_resume_endpoint(request: ResumeRequest):
    # Construct initial state for LangGraph
    initial_state = {
        "user_input": request.profile.dict(),
        "resume_text": request.current_resume_text or "",
        "job_description": request.job_description or "",
        "generated_resume": "",
        "suggestions": [],
        "current_step": "start"
    }
    
    # Run the graph
    result = app_graph.invoke(initial_state)
    
    return ResumeResponse(
        markdown_content=result.get("generated_resume", ""),
        suggestions=result.get("suggestions", [])
    )

@app.get("/health")
def health_check():
    return {"status": "ok"}

if __name__ == "__main__":
    import uvicorn
    uvicorn.run(app, host="0.0.0.0", port=8000)
