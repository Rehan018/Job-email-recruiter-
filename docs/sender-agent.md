# Sender Agent 📧

## Overview

The Sender Agent is the final step in the workflow, responsible for formatting, validating, and delivering the personalized email with resume attachment via **Gmail SMTP**. It also logs sent emails to **SQLite** to prevent duplicates.

**Tech Stack**: smtplib, email.mime, SQLite, Gmail SMTP, Python

---

## Workflow Diagram

```mermaid
graph TD
    A["Start<br/>Receive state from Personalizer"] --> B["⏸️ INTERRUPT POINT<br/>Human Review & Approval"]
    
    B --> B1["User reviews<br/>draft email"]
    B1 --> B2{User<br/>approves?}
    
    B2 -->|Rejects| C["❌ Skip sending<br/>Move to next company"]
    B2 -->|Approves| D["Resume workflow<br/>in Supervisor"]
    
    D --> E["Format Email Message"]
    E --> E1["Create MIME message"]
    E1 --> E2["Set From, To, Subject"]
    E2 --> E3["Attach body as<br/>plain text"]
    
    E3 --> F["Attach Resume"]
    F --> F1["Check if resume path<br/>exists"]
    F1 --> F2{File<br/>exists?}
    
    F2 -->|No| F3["Log warning<br/>Continue without"]
    F2 -->|Yes| F4["Read PDF binary<br/>encode as base64"]
    F4 --> F5["Attach to MIME<br/>as application/<br/>octet-stream"]
    
    F3 --> G["SMTP Connection"]
    F5 --> G
    
    G --> G1["Connect to<br/>smtp.gmail.com:465<br/>SSL encryption"]
    G1 --> G2["Authenticate with<br/>SENDER_EMAIL &<br/>GMAIL_APP_PASSWORD"]
    G2 --> G3{Auth<br/>successful?}
    
    G3 -->|Auth failed| G4["❌ Authentication error<br/>status: failed_sending"]
    G3 -->|Auth success| H["Send Email"]
    
    H --> H1["server.send_message(msg)"]
    H1 --> H2{Delivery<br/>successful?}
    
    H2 -->|SMTP error| H3["❌ Delivery failed<br/>Log error"]
    H2 -->|Success| H4["✅ Email sent"]
    
    H4 --> I["Log to Database"]
    I --> I1["Insert into SQLite:<br/>company_name,<br/>recruiter_email,<br/>timestamp"]
    I1 --> I2["Duplicate prevention<br/>for future runs"]
    
    H3 --> J["Return state<br/>with error"]
    I2 --> K["Return state<br/>status: completed"]
    G4 --> J
    C --> L["Return state<br/>status: skipped"]
    
    K --> M["Supervisor<br/>next company"]
    J --> M
    L --> M
    
    style A fill:#e3f2fd
    style B fill:#ffd54f
    style H4 fill:#c8e6c9
    style H3 fill:#ffccbc
    style K fill:#c8e6c9
```

---

## Detailed Process Flow

### Phase 1: MIME Message Formatting

```mermaid
graph TB
    A["Email Data"] --> B["Extract fields<br/>subject, body"]
    B --> B1["Extract recipient<br/>recruiter_email"]
    B1 --> B2["Get sender email<br/>SENDER_EMAIL"]
    
    A --> C["Create MIMEMultipart"]
    C --> C1["msg = MIMEMultipart()"]
    C1 --> C2["msg['From'] = SENDER_EMAIL"]
    C2 --> C3["msg['To'] = recruiter_email"]
    C3 --> C4["msg['Subject'] = subject"]
    
    C4 --> D["Add body<br/>MIMEText"]
    D --> D1["msg.attach(<br/>MIMEText(body, 'plain'))"]
    D1 --> D2["Email body ready"]
    
    style C1 fill:#fff9c4
    style D2 fill:#c8e6c9
```

### Phase 2: Resume Attachment

```mermaid
graph TD
    A["Resume Path"] --> B{File<br/>exists?}
    
    B -->|No path provided| C["Skip attachment<br/>Log warning"]
    B -->|Path invalid| C
    B -->|File found| D["Open file<br/>read binary"]
    
    D --> E["Read PDF bytes"]
    E --> F["Create MIMEBase<br/>application/octet-stream"]
    F --> G["Set payload<br/>with PDF bytes"]
    
    G --> H["Base64 encode<br/>for email"]
    H --> I["Add header:<br/>Content-Disposition<br/>attachment"]
    I --> I1["filename = basename"]
    
    I1 --> J["msg.attach(part)"]
    J --> K["Resume attached<br/>to email"]
    
    C --> L["Email without<br/>attachment"]
    K --> L
    
    style D fill:#fff9c4
    style K fill:#c8e6c9
```

### Phase 3: SMTP Connection & Authentication

```mermaid
sequenceDiagram
    participant Agent as Sender Agent
    participant Gmail as Gmail SMTP<br/>smtp.gmail.com:465
    participant Auth as Authentication
    participant DB as SQLite
    
    Agent->>Agent: Check credentials
    Note over Agent: SENDER_EMAIL<br/>GMAIL_APP_PASSWORD
    
    Agent->>Gmail: SMTP_SSL connection<br/>port 465
    Gmail->>Gmail: TLS handshake
    
    Gmail-->>Agent: Connection established
    
    Agent->>Auth: LOGIN command
    Auth->>Auth: Verify credentials
    Auth-->>Agent: Authentication successful
    
    Note over Agent,Gmail: Encrypted channel ready
```

### Phase 4: Email Delivery

```mermaid
graph TD
    A["Formatted MIME Message<br/>With attachments"] --> B["Send message<br/>server.send_message()"]
    
    B --> C{Gmail<br/>accepts?}
    
    C -->|Syntax error| D["❌ Invalid message<br/>format"]
    C -->|Rate limit| E["❌ Too many emails<br/>per minute"]
    C -->|Rejected| F["❌ Email flagged<br/>as spam"]
    C -->|Success| G["✅ Message queued"]
    
    G --> H["Gmail processes<br/>& delivers"]
    H --> H1["Mail sent to<br/>recruiter_email"]
    
    D --> I["Log error<br/>Return failed status"]
    E --> I
    F --> I
    H1 --> J["✅ Email delivered"]
    
    J --> K["Log to SQLite"]
    K --> K1["Insert record:<br/>company_name,<br/>recruiter_email,<br/>timestamp"]
    K1 --> L["Prevent duplicate<br/>in future"]
    
    I --> M["Return error state"]
    L --> N["Return success state"]
    
    style G fill:#c8e6c9
    style J fill:#c8e6c9
    style I fill:#ffccbc
```

---

## Implementation Details

### Code Structure

```python
def sender_node(state: AgentState) -> AgentState:
    """
    Final email sending agent.
    
    Inputs (from AgentState):
    - email_draft: Dict[subject, body]
    - recruiter_email: str
    - resume_path: str (optional)
    - company_name: str
    
    Outputs (updated AgentState):
    - status: str ("completed" | "failed_sending" | "skipped_no_email")
    - error: Optional[str] (if failed)
    
    Side effects:
    - Sends email via Gmail SMTP
    - Logs to SQLite database
    """
    
    # Step 1: Extract data
    email_data = state.get('email_draft', {})
    subject = email_data.get('subject', 'Application for Role')
    body = email_data.get('body', '')
    to_email = state.get('recruiter_email')
    
    # Step 2: Create MIME message
    msg = create_mime_message(subject, body, to_email)
    
    # Step 3: Attach resume
    if resume_path and os.path.exists(resume_path):
        attach_resume(msg, resume_path)
    
    # Step 4: Send via SMTP
    try:
        with smtplib.SMTP_SSL('smtp.gmail.com', 465) as server:
            server.login(SENDER_EMAIL, GMAIL_APP_PASSWORD)
            server.send_message(msg)
    except Exception as e:
        return error_state(e)
    
    # Step 5: Log to database
    log_email_sent(state['company_name'], to_email)
    
    return success_state()
```

---

## MIME Message Structure

The email follows the MIME (Multipurpose Internet Mail Extensions) standard:

```
From: sender@gmail.com
To: recruiter@company.com
Subject: Generative AI Engineer Application - ID: GGL-2024-98765
MIME-Version: 1.0
Content-Type: multipart/mixed

--boundary_12345
Content-Type: text/plain; charset="utf-8"

Dear Hiring Team,

[Email body text here...]

--boundary_12345
Content-Type: application/octet-stream
Content-Disposition: attachment; filename="resume.pdf"
Content-Transfer-Encoding: base64

[Base64 encoded PDF bytes...]

--boundary_12345--
```

---

## Key Technologies

### 1. Gmail SMTP Configuration

```mermaid
graph TB
    A["Gmail SMTP Configuration"] --> B["Host: smtp.gmail.com<br/>Port: 465<br/>Security: SSL/TLS"]
    
    B --> C["Requires:<br/>- Gmail account<br/>- 2-Factor Authentication<br/>- App Password"]
    
    C --> D["Generate App Password:<br/>1. Enable 2FA<br/>2. Go to myaccount.google.com/apppasswords<br/>3. Select Mail + Device<br/>4. Copy 16-char password"]
    
    D --> E["Store in config/<br/>settings.py or .env<br/>NOT in code"]
    
    style B fill:#fff9c4
    style D fill:#fff9c4
    style E fill:#c8e6c9
```

### 2. Email MIME Structure

```mermaid
graph TD
    A["MIME Message"] --> B["Headers"]
    A --> C["Body"]
    A --> D["Attachments"]
    
    B --> B1["From, To, Subject"]
    B --> B2["Date, Message-ID"]
    B --> B3["Content-Type"]
    
    C --> C1["Plain text message"]
    C --> C2["HTML alternative"]
    
    D --> D1["Resume PDF<br/>(base64 encoded)"]
    D --> D2["Other documents<br/>(if needed)"]
    
    style A fill:#fff9c4
    style D1 fill:#c8e6c9
```

### 3. SMTP Authentication Flow

```mermaid
sequenceDiagram
    participant Client as Python Client
    participant Gmail as Gmail Server
    
    Client->>Gmail: SMTP_SSL(host, 465)
    Gmail->>Client: TLS Certificate
    Client->>Client: Verify certificate
    Client->>Gmail: LOGIN command
    Client->>Gmail: username: sender@gmail.com
    Client->>Gmail: password: [16-char app password]
    
    Gmail->>Gmail: Verify credentials<br/>in directory
    Gmail->>Client: +OK (authenticated)
    
    Client->>Gmail: SEND_MESSAGE
    Gmail->>Gmail: Queue in SMTP<br/>relay server
    Gmail->>Client: +OK (message queued)
    
    Client->>Gmail: QUIT
    Gmail->>Client: Bye
    Client->>Client: Connection closed
```

---

## SQLite Logging for Duplicate Prevention

```mermaid
graph TD
    A["Email sent successfully"] --> B["Log to SQLite"]
    B --> B1["CREATE TABLE IF NOT EXISTS<br/>sent_emails:<br/>- company_name<br/>- recruiter_email<br/>- timestamp"]
    
    B1 --> C["INSERT record"]
    C --> C1["INSERT INTO sent_emails<br/>VALUES (company, email, now)"]
    
    C1 --> D["Database persists<br/>between runs"]
    
    D --> E["Researcher checks<br/>before processing"]
    E --> E1["SELECT * FROM sent_emails<br/>WHERE company=?<br/>AND email=?"]
    E1 --> E2{Record<br/>exists?}
    
    E2 -->|Yes| F["⚠️ Skip company<br/>Already sent"]
    E2 -->|No| G["✅ Process company<br/>New target"]
    
    style B1 fill:#fff9c4
    style F fill:#ffccbc
    style G fill:#c8e6c9
```

---

## Error Handling & Fallbacks

```mermaid
graph TD
    A["Send Email"] --> B{Gmail auth<br/>password set?}
    
    B -->|No| C["❌ Missing credentials<br/>error: GMAIL_APP_PASSWORD not set"]
    B -->|Yes| D["Connect to SMTP"]
    
    D --> E{Connection<br/>successful?}
    E -->|Timeout| F["❌ Cannot reach Gmail<br/>Check internet"]
    E -->|SSL error| G["❌ Certificate error<br/>Check date/time"]
    E -->|Success| H["Authenticate"]
    
    H --> I{Login<br/>successful?}
    I -->|Wrong password| J["❌ Invalid credentials<br/>Generate new app password"]
    I -->|Success| K["Send message"]
    
    K --> L{Send<br/>successful?}
    L -->|Rate limited| M["❌ Sending too fast<br/>Add delay between sends"]
    L -->|Rejected as spam| N["❌ Email flagged<br/>Improve email quality"]
    L -->|Success| O["✅ Email sent<br/>Log to database"]
    
    C --> P["Return error state"]
    F --> P
    G --> P
    J --> P
    M --> P
    N --> P
    O --> Q["Return success state"]
    
    style O fill:#c8e6c9
    style P fill:#ffccbc
```

---

## Agent State Transformation

### Input State (from Personalizer)

```python
{
    "company_name": "Google",
    "recruiter_email": "careers@google.com",
    
    # From Personalizer:
    "email_draft": {
        "subject": "Generative AI Engineer - ID: GGL-2024-98765",
        "body": "Dear Hiring Team,\n\nI am writing..."
    },
    
    # Original input:
    "resume_path": "/path/to/resume.pdf",
    
    "status": "reviewing"  # Before human approval
}
```

### Output State (final)

```python
{
    # ... all previous fields preserved ...
    
    # Updated by Sender
    "status": "completed",  # or "failed_sending"
    "error": None  # or error message
    
    # Database side effects:
    # - SQLite log updated with sent email record
}
```

---

## Performance Metrics

| Metric | Value | Notes |
|--------|-------|-------|
| **SMTP connection** | 1-2 seconds | SSL handshake |
| **Authentication** | < 500ms | Credential verification |
| **Email encoding** | < 500ms | MIME formatting |
| **Email delivery** | 2-5 seconds | Queue to Gmail servers |
| **Database logging** | < 100ms | SQLite insert |
| **Total send time** | 3-8 seconds | End-to-end |

---

## Configuration & Customization

### Email Configuration

```python
# config/settings.py

SENDER_EMAIL = "your-email@gmail.com"
GMAIL_APP_PASSWORD = "xxxx xxxx xxxx xxxx"  # 16-char app password

# Optional: Add rate limiting
DELAY_BETWEEN_SENDS = 5  # seconds
```

### SMTP Settings

```python
# sender.py - Advanced configuration

# Increase timeout for slow networks
timeout = 10  # seconds

# Add retry logic
max_retries = 3
retry_delay = 5  # seconds

# Custom headers
msg['X-Priority'] = '3'  # Normal priority
msg['X-Mailer'] = 'AI Job Outreach Agent'
```

---

## Security Best Practices

```mermaid
graph TB
    subgraph Security["🔒 Security Measures"]
        A["Gmail App Password<br/>Generate from Google Account<br/>NOT main password"]
        B["SSL/TLS Encryption<br/>Port 465 SMTP_SSL<br/>All data encrypted"]
        C["No credentials in code<br/>Use environment variables<br/>or config files (gitignored)"]
        D["Resume in memory<br/>Not persisted to disk<br/>Deleted after send"]
    end
    
    subgraph Practices["✅ Best Practices"]
        E["Rotate app password<br/>Every 90 days"]
        F["Enable login alerts<br/>From Google Account"]
        G["Monitor sent emails<br/>Check SQLite logs"]
        H["Rate limiting<br/>Avoid Gmail rate limits"]
    end
    
    Security --> Implementation
    Practices --> Implementation
    Implementation["Applied in<br/>Sender Agent"]
    
    style A fill:#bbdefb
    style B fill:#bbdefb
    style C fill:#bbdefb
    style D fill:#bbdefb
```

---

## Troubleshooting

### Gmail Authentication Failed

**Problem**: 
```
Error: (535, b'5.7.8 Username and password not accepted...')
```

**Solutions**:
1. Enable 2-Factor Authentication on Gmail
2. Generate new App Password: https://myaccount.google.com/apppasswords
3. Use 16-character password without spaces
4. Update `config/settings.py`

### Connection Timeout

**Problem**:
```
Error: timeout: timed out
```

**Solutions**:
1. Check internet connection
2. Verify Gmail SMTP is accessible: `telnet smtp.gmail.com 465`
3. Increase timeout value in code
4. Check for firewall blocking port 465

### Email Marked as Spam

**Problem**: Emails land in spam folder

**Solutions**:
1. Improve email quality (remove generic phrases)
2. Add Resume mention explicitly
3. Use professional subject line
4. Add sender domain verification (SPF/DKIM)

### Rate Limit Error

**Problem**:
```
Error: 429 Too Many Requests
```

**Solutions**:
1. Add delay between sends: `time.sleep(5)`
2. Limit to 100-200 emails per day
3. Spread sends across multiple days
4. Contact Gmail support if legitimate use

---

## Integration with Workflow

```mermaid
graph LR
    A["Personalizer<br/>completes"] -->|state.email_draft| B["Supervisor<br/>receives"]
    B -->|pause| C["⏸️ INTERRUPT<br/>Human Review"]
    C -->|user approves| D["Resume workflow<br/>at Sender"]
    D -->|execute| E["Sender Agent<br/>delivers email"]
    E -->|success| F["Log to SQLite<br/>Move to next"]
    
    style C fill:#ffd54f
    style E fill:#f3e5f5
    style F fill:#c8e6c9
```

---

## Next Steps

After successfully sending an email, the Supervisor continues with the next company from the CSV. The SQLite log prevents duplicate applications to the same company.

For the complete workflow overview, see [Architecture Documentation](architecture.md).

