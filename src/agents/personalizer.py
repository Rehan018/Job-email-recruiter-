from langchain_ollama import ChatOllama
from src.state import AgentState
from config.settings import WRITER_MODEL, OLLAMA_BASE_URL
import json
import os

llm = ChatOllama(model=WRITER_MODEL, base_url=OLLAMA_BASE_URL)

def validate_email(email_data):
    """Checks for common quality issues in the drafted email."""
    issues = []
    subject = email_data.get('subject', '')
    body = email_data.get('body', '')
    
    # 1. Placeholder Check
    if '[' in body or ']' in body or '[Your Name]' in body:
        issues.append("Generic Playholders found (e.g., [Your Name])")
        
    # 2. Length Check
    if len(subject) > 60:
        issues.append(f"Subject line too long ({len(subject)} chars > 60)")
        
    # 3. Attachment Check
    if 'resume' not in body.lower() and 'attached' not in body.lower():
        issues.append("Body does not mention 'resume' or 'attached'")
        
    return issues

def personalizer_node(state: AgentState) -> AgentState:
    print(f"--- DRAFTING EMAIL: {state['company_name']} ---")
    
    # Context
    resume = state['resume_text']
    job_info = state['job_description']
    job_id = state.get('job_id', 'N/A')
    job_url = state.get('job_url', 'N/A')
    research = state['research_data']
    
    # Load Template
    template_path = os.path.join(os.path.dirname(os.path.dirname(__file__)), 'config', 'email_template.txt') # relative to src/agents
    # Adjust path if needed or hardcode absolute for prototype
    template_path = "./config/email_template.txt"
    
    base_template = ""
    if os.path.exists(template_path):
        with open(template_path, 'r') as f:
            base_template = f.read()

    # Improved Prompt based on User Feedback
    prompt = f"""
    You are an expert career agent writing a cold email for a job application.
    
    JOB CONTEXT:
    {job_info}
    Job ID: {job_id}
    Job URL: {job_url}
    
    RESEARCH FINDINGS:
    {research}
    
    CANDIDATE RESUME:
    {resume}
    
    BASE TEMPLATE (GUIDE ONLY):
    {base_template}
    
    INSTRUCTIONS:
    1. Analyze the Resume to find the candidate's ACTUAL NAME.
    2. Identify 2-3 specific achievements or projects from the resume that matches the Job Description.
    3. Generate a subject line under 60 characters.
    4. Write a professional, concise body (approx 150 words). Value-driven.
    5. Mention that the resume is attached.
    6. IF a Job ID is found (not N/A), YOU MUST include it in the email subject or first sentence (e.g., "Application for [Role] - ID: [Job ID]").
    7. IF a Job URL is found (not N/A), YOU MUST include it in the body for reference.
    8. DO NOT use placeholders like [Your Name] or [Hiring Manager] if you can find the name, otherwise use "Hiring Team".
    9. Use the Candidate's actual name in the signature.
    10. GENERATE A LINKEDIN NOTE: Write a short connection request (< 300 chars) for the recruiter.
        - "Hi [Name], I'm a Gen AI Engineer..."
        - Mention the specific role.
    
    Return valid JSON:
    {{
        "subject": "...",
        "body": "Dear Hiring Team,\\n\\nI am writing...",
        "linkedin_note": "Hi [Name], I recently applied..."
    }}
    """
    
    try:
        response = llm.invoke(prompt)
        email_content = response.content
        
        # Robust JSON Extraction
        import re
        # Try to find a JSON-like block
        json_match = re.search(r'\{.*\}', email_content, re.DOTALL)
        if json_match:
            json_str = json_match.group(0)
            # Attempt to fix common LLM newline errors in JSON
            # This regex looks for newlines that are NOT escaped, inside quotes (simplified)
            # A safer way is simply to trust the prompt first, but fallback to strict=False
            try:
                email_json = json.loads(json_str, strict=False)
            except json.JSONDecodeError:
                # Fallback: try to cleanup newlines or bad chars
                try:
                    corrected_json = json_str.replace('\n', '\\n')
                    email_json = json.loads(corrected_json, strict=False)
                except:
                    # Final Fallback: Regex extract individual fields
                    import re
                    subject_match = re.search(r'"subject":\s*"(.*?)"', json_str, re.IGNORECASE)
                    body_match = re.search(r'"body":\s*"(.*?)"', json_str, re.DOTALL | re.IGNORECASE)
                    li_match = re.search(r'"linkedin_note":\s*"(.*?)"', json_str, re.DOTALL | re.IGNORECASE)
                    
                    s_val = subject_match.group(1) if subject_match else "Error parsing subject"
                    b_val = body_match.group(1) if body_match else email_content
                    l_val = li_match.group(1) if li_match else ""
                    
                    # Clean up body if it captured closing quote/brace by accident due to DOTALL
                    # A simple heuristic: if it ends with "}", chop it
                    if b_val.strip().endswith('"}'): 
                         b_val = b_val.strip()[:-2]
                    
                    email_json = {"subject": s_val, "body": b_val, "linkedin_note": l_val}
        else:
             email_json = {"subject": "No JSON found", "body": email_content, "linkedin_note": ""}

        # Run Validation
        validation_issues = validate_email(email_json)
        
        return {
            **state,
            "email_draft": {
                **email_json, 
                "validation_issues": validation_issues
            },
            "linkedin_note": email_json.get('linkedin_note', ''),
            "status": "reviewing"
        }
    except Exception as e:
        return {**state, "error": str(e), "status": "failed_drafting"}
