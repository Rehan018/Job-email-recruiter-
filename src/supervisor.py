from langgraph.graph import StateGraph, END
from src.state import AgentState
from src.agents.researcher import researcher_node
from src.agents.personalizer import personalizer_node
from src.agents.sender import sender_node
from src.utils import read_pdf_text
from src.logger import logger, log_email, was_email_sent
import os
import sys
import csv

# Graph Construction
workflow = StateGraph(AgentState)

# Nodes
workflow.add_node("researcher", researcher_node)
workflow.add_node("personalizer", personalizer_node)
workflow.add_node("sender", sender_node)

# Edges
workflow.set_entry_point("researcher")
workflow.add_edge("researcher", "personalizer")
workflow.add_edge("personalizer", "sender")
workflow.add_edge("sender", END)

# Compile
app = workflow.compile(interrupt_before=["sender"])

def process_single_company(company, email, resume_text, resume_path, role, location, experience):
    # Check for duplicates
    if was_email_sent(company, email):
        logger.warning(f"SKIPPING {company}: Email already sent to {email}")
        print(f"⚠️  SKIPPING {company}: Already sent.")
        return
    
    logger.info(f"Processing: {company} ({email})")
    print(f"\n\n{'#'*60}")
    print(f"PROCESSING: {company} ({email})")
    print(f"{'#'*60}")
    
    # Construct unified query for researcher
    job_query = f"{role} {location}"
    
    initial_state = {
        "company_name": company,
        "job_role_query": job_query, 
        "recruiter_email": email,
        "resume_text": resume_text,
        "resume_path": resume_path,
        "status": "start",
        # Pass context to personalizer via state if needed, or just embed in resume analysis
        "candidate_experience": experience 
    }

    for event in app.stream(initial_state):
        for key, value in event.items():
            # print(f"Finished: {key}")
            
            if key == "personalizer":
                draft = value.get('email_draft', {})
                issues = draft.get('validation_issues', [])
                
                print("\n" + "-"*40)
                print(f"   DRAFT GENERATED FOR {company.upper()}   ")
                print("-"*40)
                print(f"Subject: {draft.get('subject')}")
                print(f"To: {email}")
                print("." * 40)
                print(draft.get('body'))
                print("-" * 40)
                
                li_note = value.get('linkedin_note')
                recruiter_url = value.get('recruiter_linkedin', 'N/A')
                
                if li_note:
                    print(f"\n🔗 LINKEDIN ACTION:")
                    print(f"   Target Profile: {recruiter_url}")
                    print(f"   Connection Note ({len(li_note)} chars):")
                    print(f'   "{li_note}"')
                    print("-" * 40)
                
                if issues:
                    print("\n⚠️  QUALITY WARNINGS:")
                    for issue in issues:
                        print(f" - {issue}")
                
                # In batch mode, we might want to auto-approve or still ask.
                # For safety, we ask.
                user_input = input(f"Send email to {company}? (y/n/skip): ")
                if user_input.lower() == 'y':
                     print("Sending...")
                     try:
                         result = sender_node(value)
                         if result.get('error'):
                             print(f"❌ SEND FAILED: {result.get('error')}")
                             log_email(company, email, draft.get('subject'), 'failed', result.get('error'))
                         else:
                             print(f"✅ Email sent successfully!")
                             log_email(company, email, draft.get('subject'), 'completed')
                     except Exception as e:
                         print(f"❌ EXCEPTION during send: {e}")
                         import traceback
                         traceback.print_exc()
                         log_email(company, email, draft.get('subject'), 'exception', str(e))
                else:
                     print(f"Skipping {company}.")

if __name__ == "__main__":
    resume_path = "./Rehan_AI_Resume.pdf"
    targets_path = "./data/targets.csv"
    
    # 1. Load Resume
    try:
        resume_text = read_pdf_text(resume_path)
        print(f"Resume Loaded: {len(resume_text)} chars")
    except Exception as e:
        print(f"Resume Error: {e}")
        sys.exit(1)
        
    # 2. Load Targets
    targets = []
    if os.path.exists(targets_path):
        with open(targets_path, 'r') as f:
            reader = csv.DictReader(f)
            for row in reader:
                targets.append(row)
    else:
        print("No targets csv found. Using mock.")
        targets = [{"Company": "Anthropic", "Email": "jobs@anthropic.com"}]

    # 3. Interactive Configuration
    print("\n--- 🎯 JOB OUTREACH CONFIGURATION ---")
    user_role = input("Enter Target Job Role (e.g., AI Engineer): ").strip() or "Generative AI Engineer"
    user_location = input("Enter Target Location (e.g., India, Remote): ").strip() or "India"
    user_experience = input("Enter Your Years of Experience (e.g., 2): ").strip() or "1.8"
    
    # 4. Loop
    print(f"\nFound {len(targets)} companies to process.")
    for target in targets:
        process_single_company(
            company=target['Company'], 
            email=target['Email'], 
            resume_text=resume_text, 
            resume_path=resume_path,
            role=user_role,
            location=user_location,
            experience=user_experience
        )
