from typing import TypedDict, Optional, List, Dict, Any

class AgentState(TypedDict):
    company_name: str
    job_role_query: str
    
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
    
    # Execution Flags
    error: Optional[str]
    status: str  # 'researching', 'drafting', 'reviewing', 'sending', 'completed'
