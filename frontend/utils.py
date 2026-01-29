import requests

API_URL = "http://localhost:8000"

def upload_resume(file):
    """
    Uploads a PDF resume to the backend and returns the extraction result.
    """
    files = {"file": (file.name, file, "application/pdf")}
    try:
        response = requests.post(f"{API_URL}/upload", files=files)
        response.raise_for_status()
        return response.json()
    except Exception as e:
        print(f"Error uploading file: {e}")
        return None

def generate_resume(profile_data: dict, current_resume_text: str = "", job_description: str = ""):
    """
    Sends data to backend to generate a new resume.
    """
    payload = {
        "profile": profile_data,
        "template_id": "default",
        "job_description": job_description,
        "current_resume_text": current_resume_text
    }
    try:
        response = requests.post(f"{API_URL}/generate", json=payload)
        response.raise_for_status()
        return response.json()
    except Exception as e:
        print(f"Error generating resume: {e}")
        return None

def convert_md_to_pdf(markdown_text: str, template_id: str = "standard"):
    """
    Sends markdown to backend to get PDF bytes.
    """
    try:
        response = requests.post(
            f"{API_URL}/convert-pdf", 
            json={"markdown": markdown_text, "template_id": template_id}
        )
        response.raise_for_status()
        return response.content
    except Exception as e:
        print(f"Error converting to PDF: {e}")
        return None
