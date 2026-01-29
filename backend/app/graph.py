import os
from typing import TypedDict, Annotated, List
from langgraph.graph import StateGraph, END
from langchain_core.messages import SystemMessage, HumanMessage
from langchain_groq import ChatGroq
from pydantic import BaseModel, Field

# Define State
class ResumeState(TypedDict):
    current_step: str
    user_input: dict
    resume_text: str
    job_description: str
    generated_resume: str
    suggestions: List[str]

# Initialize LLM
if not os.environ.get("GROQ_API_KEY"):
    raise ValueError("GROQ_API_KEY environment variable not set")

llm = ChatGroq(
    model_name=os.getenv("GROQ_MODEL_NAME", "llama3-70b-8192"),
    temperature=0.7
)

# Nodes
def parse_resume(state: ResumeState):
    """
    Parses raw text or performs initial cleanup.
    If we had a file path, we'd extract text here, but we'll assume text is passed from API.
    """
    print("--- PARSING RESUME ---")
    resume_text = state.get("resume_text", "")
    # strict parsing logic could go here
    return {"current_step": "parsed"}

def generate_resume(state: ResumeState):
    """
    Generates a resume based on the input and job description.
    """
    print("--- GENERATING RESUME ---")
    user_input = state.get("user_input", {})
    resume_text = state.get("resume_text", "")
    job_desc = state.get("job_description", "")
    
    # Extract template preference (default to standard)
    template_id = user_input.get("template_id", "standard")
    
    # Template-specific prompts with distinct formatting instructions
    templates = {
        "standard": {
            "style": "Professional and balanced corporate resume",
            "structure": """
# [Full Name]
[Email] | [Phone] | [LinkedIn]

## Professional Summary
[2-3 sentences highlighting key qualifications and career objectives]

## Work Experience
### [Job Title] - [Company Name]
*[Start Date] - [End Date]*
- [Achievement/responsibility with metrics]
- [Achievement/responsibility with metrics]
- [Achievement/responsibility with metrics]

## Projects
### [Project Name]
- [Brief description with technologies and impact]

## Education
### [Degree] - [University]
*[Graduation Year]*

## Skills
- **Technical:** [List]
- **Soft Skills:** [List]
""",
            "tone": "Use formal language. Focus on achievements with quantifiable metrics. Keep descriptions concise and professional."
        },
        "tech": {
            "style": "Technical resume emphasizing skills and projects",
            "structure": """
# [Full Name]
**[Job Title/Role]** | [Email] | [LinkedIn] | [GitHub]

## Technical Skills
**Languages:** [List]
**Frameworks:** [List]
**Tools & Technologies:** [List]
**Databases:** [List]

## Featured Projects
### [Project Name] | [Tech Stack]
- [Technical challenge solved]
- [Implementation details and architecture]
- [Results/metrics]

### [Project Name] | [Tech Stack]
- [Technical challenge solved]
- [Implementation details]

## Professional Experience
### [Title] @ [Company] | [Duration]
**Tech Stack:** [Technologies used]
- [Technical contribution]
- [System/feature built]
- [Performance improvement]

## Education & Certifications
- [Degree] - [University] ([Year])
- [Certification] - [Issuer]
""",
            "tone": "Use technical terminology. Emphasize tech stack, architecture decisions, and technical impact. Include GitHub links if available."
        },
        "creative": {
            "style": "Modern creative resume with personality",
            "structure": """
# [Full Name]
*[Creative Title/Tagline]*

📧 [Email] | 📱 [Phone] | 🔗 [Portfolio/LinkedIn]

## About Me
[3-4 sentences showcasing personality, passion, and unique value proposition]

## What I Bring
- ✨ [Key strength with example]
- 🎯 [Key strength with example]
- 🚀 [Key strength with example]

## Experience Highlights
**[Company/Role]** - *[Duration]*
> [Impactful story or achievement]
- [Creative contribution]
- [Innovative solution]

## Portfolio & Projects
🎨 **[Project Name]**
[Description focusing on creative process and outcome]

## Skills & Expertise
**Core:** [List] | **Tools:** [List] | **Interests:** [List]

## Education
[Degree] from [University] | [Year]
""",
            "tone": "Use engaging, personality-driven language. Include emojis sparingly. Focus on storytelling and unique contributions."
        },
        "minimal": {
            "style": "Concise, no-frills resume",
            "structure": """
# [Full Name]
[Email] | [Phone] | [LinkedIn]

## Experience
**[Title]**, [Company] ([Dates])
- [Key achievement]
- [Key responsibility]

**[Title]**, [Company] ([Dates])
- [Key achievement]
- [Key responsibility]

## Projects
**[Project]** - [Brief description, 1 line]
**[Project]** - [Brief description, 1 line]

## Education
**[Degree]**, [University] ([Year])

## Skills
[Comma-separated list of key skills]
""",
            "tone": "Be extremely concise. Use bullet points. No elaboration. Facts only. Maximum 1 line per point."
        }
    }
    
    selected_template = templates.get(template_id, templates["standard"])
    
    prompt = f"""
You are an expert Resume Writer specializing in {selected_template['style']}.

CRITICAL INSTRUCTIONS:
1. Follow this EXACT structure and formatting:
{selected_template['structure']}

2. Tone & Style: {selected_template['tone']}

3. Content Guidelines:
- Use the user's information to fill in the template
- Maintain the markdown formatting shown above
- Keep section headers exactly as shown
- For {template_id} template, ensure the distinctive style is evident

USER DATA:
{user_input}

EXISTING RESUME (if upgrading):
{resume_text}

TARGET JOB:
{job_desc}

Generate ONLY the markdown resume following the template structure above. Do not add explanations or comments.
"""
    
    messages = [
        SystemMessage(content=f"You are a professional resume writer. Return ONLY the markdown content in the {template_id} template style."),
        HumanMessage(content=prompt)
    ]
    
    response = llm.invoke(messages)
    return {"generated_resume": response.content, "current_step": "generated"}

def refinance_resume(state: ResumeState):
    """
    Optional step to critique and refine the resume.
    """
    # Simply pass through for now, or add critique logic
    return {"current_step": "refined"}

# Graph Construction
workflow = StateGraph(ResumeState)

workflow.add_node("parser", parse_resume)
workflow.add_node("generator", generate_resume)
workflow.add_node("refiner", refinance_resume)

workflow.set_entry_point("parser")
workflow.add_edge("parser", "generator")
workflow.add_edge("generator", "refiner")
workflow.add_edge("refiner", END)

app_graph = workflow.compile()
