from pydantic import BaseModel, Field
from typing import Optional, List

class UserProfile(BaseModel):
    name: Optional[str] = None
    email: Optional[str] = None
    phone: Optional[str] = None
    linkedin: Optional[str] = None
    experience: Optional[List[str]] = None
    education: Optional[List[str]] = None
    projects: Optional[List[str]] = None
    skills: Optional[List[str]] = None
    summary: Optional[str] = None
    raw_text: Optional[str] = Field(None, description="Raw text input from user")

class ResumeRequest(BaseModel):
    profile: UserProfile
    template_id: str = "default"
    job_description: Optional[str] = None
    current_resume_text: Optional[str] = None # Text extracted from uploaded PDF

class ResumeResponse(BaseModel):
    markdown_content: str
    suggestions: List[str] = []
