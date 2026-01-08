import smtplib
from email.mime.text import MIMEText
from email.mime.multipart import MIMEMultipart
from email.mime.base import MIMEBase
from email import encoders
import os
from src.state import AgentState
from config.settings import SENDER_EMAIL, GMAIL_APP_PASSWORD, SMTP_TIMEOUT

# You need to set this in config/settings.py or as environment variable
# Generate at: https://myaccount.google.com/apppasswords
# GMAIL_APP_PASSWORD is now imported from settings

def sender_node(state: AgentState) -> AgentState:
    print(f"--- SENDING EMAIL via SMTP ---")
    
    email_data = state.get('email_draft', {})
    
    # Extract subject/body
    subject = email_data.get('subject', 'Application for Role')
    body = email_data.get('body', '')
    
    # Recipient
    to_email = state.get('recruiter_email', 'unknown@example.com')
    
    if to_email == 'unknown@example.com':
        print("Warning: No email found. Skipping send.")
        return {**state, "status": "skipped_no_email"}
    
    if not GMAIL_APP_PASSWORD:
        error = "GMAIL_APP_PASSWORD not set! Generate one at https://myaccount.google.com/apppasswords"
        print(f"❌ {error}")
        return {**state, "error": error, "status": "failed_sending"}

    try:
        # Create message
        msg = MIMEMultipart()
        msg['From'] = SENDER_EMAIL
        msg['To'] = to_email
        msg['Subject'] = subject
        
        # Body
        msg.attach(MIMEText(body, 'plain'))
        
        # Attach Resume (if path provided)
        resume_path = state.get('resume_path')
        if resume_path and os.path.exists(resume_path):
            print(f"Attaching: {resume_path}")
            with open(resume_path, 'rb') as attachment:
                part = MIMEBase('application', 'octet-stream')
                part.set_payload(attachment.read())
            encoders.encode_base64(part)
            part.add_header(
                'Content-Disposition',
                f'attachment; filename= {os.path.basename(resume_path)}'
            )
            msg.attach(part)
        
        # Send via Gmail SMTP
        print(f"Connecting to Gmail SMTP...")
        with smtplib.SMTP_SSL('smtp.gmail.com', 465, timeout=SMTP_TIMEOUT) as server:
            server.login(SENDER_EMAIL, GMAIL_APP_PASSWORD)
            server.send_message(msg)
        
        print(f"✅ Email SENT to {to_email}!")
        return {**state, "status": "completed"}
        
    except Exception as e:
        error_msg = str(e)
        print(f"❌ SMTP Error: {error_msg}")
        return {**state, "error": error_msg, "status": "failed_sending"}
