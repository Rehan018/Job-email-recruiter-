# System Architecture & Features 🧠

This document details the internal working of the AI Job Outreach Agent, illustrating how each feature uses specific technologies to achieve autonomous operation.

---

## 1. High-Level Architecture (Supervisor)

The system follows a **Hierarchical Control Flow** managed by `src/supervisor.py` using **LangGraph**. It iterates through a list of targets, ensuring state persistence and duplicate prevention.

### Workflow Diagram

```mermaid
graph TD
    Start([Start Supervisor]) --> LoadConfig[Load Settings & Resume]
    LoadConfig --> ReadCSV[Read data/targets.csv]
    ReadCSV --> LoopStart{For Each Target}
    
    LoopStart -->|Next Company| CheckDB{Check SQLite DB}
    CheckDB -->|Already Sent?| Skip[Log Warning & Skip]
    Skip --> LoopStart
    
    CheckDB -->|New Target| InitState[Initialize AgentState]
    InitState --> Node1[Researcher Agent]
    
    Node1 --> Node2[Personalizer Agent]
    Node2 --> Node3[Human Review]
    
    Node3 -->|Approved| Node4[Sender Agent]
    Node3 -->|Skipped| LoopStart
    
    Node4 --> UpdateDB[Log Success in DB]
    UpdateDB --> LoopStart
    
    LoopStart -->|End of List| Finish([Finish])
```

---

## 2. Researcher Agent (`src/agents/researcher.py`)

**Goal:** Find specific job openings, Job IDs, and Apply URLs.

**Technology:** `duckduckgo-search` (snippets), `Playwright` (Deep Scraping), `Ollama` (Analysis).

### How it works

1. **Initial Search:** perform a query like *"{Company} careers Generative AI Engineer India job description"*.
2. **Snippet Analysis:** LLM checks top search results.
3. **Deep Research (New):** If a valid URL is found, **Playwright** launches a headless browser to visit the page and extract the full body text (handling JavaScript-heavy career sites).
4. **Extraction:** LLM extracts **Job ID**, **Apply URL**, and key skills.

```mermaid
sequenceDiagram
    participant Supervisor
    participant Researcher
    participant DuckDuckGo
    participant Playwright
    participant LLM

    Supervisor->>Researcher: Input: Company Name
    Researcher->>DuckDuckGo: Search Query
    DuckDuckGo-->>Researcher: Return URL Snippets
    
    Researcher->>Playwright: Visit Top Career URL
    Playwright-->>Researcher: Return Full Page Text
    
    Researcher->>LLM: Analyze Text for Job ID & Skills
    LLM-->>Researcher: Return Draft JSON {job_id, url, skills}
    Researcher->>Supervisor: Update State
```

---

## 3. Personalizer Agent (`src/agents/personalizer.py`)

**Goal:** Draft a hyper-personalized email comparing the user's resume to the found job description.

**Technology:** `Ollama` (Llama 3.1), Python String Formatting.

### How it works

1. **Context Loading:** Loads `AgentState` (Resume, Research findings, Job ID/URL).
2. **Template Injection:** Reads `config/email_template.txt`.
3. **Prompt Engineering:** Instructs the LLM to:
    * Synthesize resume achievements matching the job.
    * **Enforce** inclusion of Job ID in the subject/body.
    * Write in first-person ("I have experience...").
4. **Validation:** Python script checks for placeholders (e.g., "[Your Name]") and JSON validity.

```mermaid
flowchart LR
    State["Agent Data"] -->|Resume + Research| Prompt
    Template["Base Template"] --> Prompt
    
    Prompt --> LLM["Ollama<br/>Llama 3.1"]
    LLM --> JSON["Generated Draft"]
    
    JSON --> Validate{"Validator Check"}
    Validate -->|Pass| Output["Draft Ready"]
    Validate -->|Fail| Output2["Draft + Warnings"]
```

---

## 4. Sender Agent (`src/agents/sender.py`)

**Goal:** Reliably deliver the email with attachments.

**Technology:** `smtplib` (Gmail SMTP), `MIME` (Multipart emails).

### How it works

1. **Config Check:** Verifies `GMAIL_APP_PASSWORD` is present.
2. **Composition:**
    * Creates a `MIMEMultipart` object.
    * Attaches the PDF Resume (`Rehan_AI_Resume.pdf`).
    * Injects the Personalized Body and Subject.
3. **Transmission:** Connects to `smtp.gmail.com` (SSL port 465) and sends the email.

*(Note: Previously used Playwright for browser automation, but switched to SMTP for higher reliability and speed.)*

```mermaid
sequenceDiagram
    participant State
    participant Sender
    participant Filesystem
    participant GmailSMTP

    State->>Sender: Draft Data + Recipient
    Sender->>Filesystem: Read Resume PDF
    Filesystem-->>Sender: File Bytes
    
    Sender->>GmailSMTP: Authenticate (App Password)
    Sender->>GmailSMTP: Send MIME Message
    GmailSMTP-->>Sender: 200 OK
    Sender->>State: Mark Status "Completed"
```

---

## 5. Persistence & Logging (`src/logger.py`)

**Goal:** Ensure no email is sent twice and maintain an audit trail.

**Technology:** `SQLite3`.

* **Database:** Stores `company`, `email`, `subject`, `status`, `timestamp`.
* **Check:** Before processing any company, `supervisor.py` asks `was_email_sent()`. If true, the entire flow is skipped for that target.
