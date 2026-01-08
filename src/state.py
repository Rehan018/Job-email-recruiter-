from typing import TypedDict, Optional, List, Dict, Any

class AgentState(TypedDict):
    company_name: str
    job_role_query: str
    candidate_experience: Optional[str] # new field
    recruiter_linkedin: Optional[str]   # new field: URL to recruiter profile
    
    # Research Data
    research_data: Optional[Dict[str, Any]]  # Stores found URLs, JD text, etc.
    job_description: Optional[str]
    job_id: Optional[str]
    job_url: Optional[str]
    recruiter_email: Optional[str]
    
    # Personalization Data
    resume_text: str
    resume_path: Optional[str]  # Path to PDF for attachment
    email_draft: Optional[Dict[str, str]] # {'subject': ..., 'body': ...}
    linkedin_note: Optional[str] # New: <300 char connection note
    
    # Execution Flags
    error: Optional[str]
    status: str  # 'researching', 'drafting', 'reviewing', 'sending', 'completed'
