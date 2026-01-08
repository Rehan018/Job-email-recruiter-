# Personalizer Agent ✍️

## Overview

The Personalizer Agent transforms job research data into a hyper-personalized email by analyzing the candidate's resume against the job description. It uses **Llama 3.1** via Ollama to draft compelling, value-driven emails that highlight relevant achievements and skills.

**Tech Stack**: Ollama (Llama 3.1), Pydantic, Python

---

## Workflow Diagram

```mermaid
graph TD
    A["Start<br/>Receive state from Researcher"] --> B["Load Resume"]
    
    B --> B1["Extract resume_text<br/>from state"]
    B1 --> B2["Parse for candidate<br/>name & key skills"]
    
    A --> C["Load Email Template"]
    C --> C1["Read email_template.txt<br/>from config/"]
    C1 --> C2["Use as guide<br/>for LLM tone/structure"]
    
    A --> D["Prepare LLM Context"]
    D --> D1["Combine:<br/>1. Job description<br/>2. Job ID & URL<br/>3. Research findings<br/>4. Resume text<br/>5. Email template"]
    D1 --> D2["Create detailed prompt<br/>for LLM"]
    
    D2 --> E["LLM Generation Phase"]
    E --> E1["Send to Llama 3.1<br/>via Ollama"]
    E1 --> E2["LLM analyzes:<br/>- Resume achievements<br/>- Job requirements<br/>- Skill alignment"]
    E2 --> E3["Generate tailored email:<br/>- Subject line<br/>- Professional body<br/>- Resume mention<br/>- Job ID/URL reference"]
    
    E3 --> F["Parse LLM Response"]
    F --> F1["Extract JSON:<br/>{<br/>  subject: str,<br/>  body: str<br/>}"]
    F1 --> F2{Valid JSON<br/>parsed?}
    
    F2 -->|Yes| G["Validation Phase"]
    F2 -->|No| H["Fallback: Extract<br/>subject/body from text"]
    
    G --> G1["Run validation checks:<br/>1. No placeholders<br/>2. Subject length<br/>3. Resume mention"]
    G1 --> G2["Check for issues"]
    G2 --> G3{Validation<br/>passed?}
    
    G3 -->|Issues found| G4["Log warnings<br/>Continue anyway"]
    G3 -->|Clean| G5["✅ Email ready"]
    
    H --> I["Update AgentState"]
    G4 --> I
    G5 --> I
    
    I --> J["Return to Supervisor<br/>status: reviewing<br/>email_draft: {subject, body}"]
    
    style A fill:#e3f2fd
    style E fill:#fff9c4
    style G fill:#fff9c4
    style J fill:#c8e6c9
```

---

## Detailed Process Flow

### Phase 1: Context Preparation

```mermaid
graph TB
    subgraph Inputs["📥 Input Data"]
        A1["Resume Text<br/>(from PDF extraction)"]
        A2["Job Description<br/>(from Researcher)"]
        A3["Job ID & URL<br/>(from Researcher)"]
        A4["Research Findings<br/>(Search snippets)"]
    end
    
    subgraph Processing["⚙️ Processing"]
        B1["Load Template<br/>config/email_template.txt"]
        B2["Extract candidate name<br/>from resume"]
        B3["Identify key skills<br/>from resume"]
        B4["Highlight matching<br/>achievements"]
    end
    
    subgraph Assembly["🔧 Assembly"]
        C1["Combine all context<br/>into prompt"]
        C2["Add LLM instructions<br/>for generation"]
        C3["Finalize prompt<br/>ready for LLM"]
    end
    
    Inputs --> Processing
    Processing --> Assembly
    Assembly --> D["Pass to Llama 3.1"]
    
    style A1 fill:#bbdefb
    style A2 fill:#bbdefb
    style B1 fill:#fff9c4
    style C1 fill:#c8e6c9
```

### Phase 2: LLM Email Generation

```mermaid
sequenceDiagram
    participant Agent as Personalizer<br/>Agent
    participant LLM as Llama 3.1<br/>Ollama
    participant Response as LLM<br/>Response
    
    Agent->>LLM: invoke(detailed_prompt)
    Note over Agent: Prompt contains:<br/>Resume, Job Desc,<br/>Template, Instructions
    
    LLM->>LLM: Analyze resume vs job
    LLM->>LLM: Identify alignment
    LLM->>LLM: Draft email subject<br/>(< 60 chars)
    LLM->>LLM: Draft email body<br/>~150 words
    
    LLM->>Response: Return JSON
    Response->>Agent: {<br/>  "subject": "...",<br/>  "body": "...",<br/>  "reasoning": "..." (optional)<br/>}
    
    Agent->>Agent: Validate JSON format
    Agent->>Agent: Extract fields
```

### Phase 3: Validation Pipeline

```mermaid
graph TD
    A["Email Draft<br/>{subject, body}"] --> B["Validation Checks"]
    
    B --> B1["Placeholder Check<br/>Look for [...] patterns"]
    B1 --> B1a{Placeholders<br/>found?}
    B1a -->|Yes| B1b["⚠️ Issue: Generic<br/>placeholders"]
    B1a -->|No| B2
    
    B --> B2["Subject Length Check<br/>Ideal: < 60 chars"]
    B2 --> B2a{Subject<br/>> 60 chars?}
    B2a -->|Yes| B2b["⚠️ Issue: Subject<br/>too long"]
    B2a -->|No| B3
    
    B --> B3["Resume Mention Check<br/>Look for 'resume'/'attached'"]
    B3 --> B3a{Resume<br/>mentioned?}
    B3a -->|No| B3b["⚠️ Issue: No resume<br/>mention"]
    B3a -->|Yes| B4
    
    B --> B4["Quality Assessment"]
    B4 --> B4a["Count total issues"]
    B4a --> B4b{Any<br/>issues?}
    
    B4b -->|No| C["✅ PASS<br/>Email is polished"]
    B4b -->|Yes| D["⚠️ WARN<br/>Issues logged<br/>Email still valid"]
    
    C --> E["Log validation result"]
    D --> E
    E --> F["Return to Agent<br/>with validation_issues"]
    
    style C fill:#c8e6c9
    style D fill:#fff9c4
    style F fill:#bbdefb
```

---

## Implementation Details

### Email Generation Prompt

The Personalizer uses this comprehensive prompt to generate tailored emails:

```
You are an expert career agent writing a cold email for a job application.

JOB CONTEXT:
{job_description}
Job ID: {job_id}
Job URL: {job_url}

RESEARCH FINDINGS:
{research}

CANDIDATE RESUME:
{resume}

BASE TEMPLATE (GUIDE ONLY):
{template}

INSTRUCTIONS:
1. Analyze the Resume to find the candidate's ACTUAL NAME.
2. Identify 2-3 specific achievements or projects from the 
   resume that match the Job Description.
3. Generate a subject line under 60 characters.
4. Write a professional, concise body (approx 150 words). 
   Value-driven.
5. Mention that the resume is attached.
6. IF a Job ID is found (not N/A), YOU MUST include it 
   in the email subject or first sentence.
7. IF a Job URL is found (not N/A), YOU MUST include it 
   in the body for reference.
8. DO NOT use placeholders like [Your Name] or [Hiring Manager].
9. Use the Candidate's actual name in the signature.

Return valid JSON:
{
    "subject": "...",
    "body": "...",
    "reasoning": "..." (optional - why this matches the role)
}
```

### Code Structure

```python
def personalizer_node(state: AgentState) -> AgentState:
    """
    Email personalization agent.
    
    Inputs (from AgentState):
    - resume_text: str
    - job_description: str
    - job_id: str
    - job_url: str
    - research_data: Dict
    - email_template.txt from config
    
    Outputs (updated AgentState):
    - email_draft: Dict[subject, body]
    - validation_issues: List[str]
    - status: str ("reviewing")
    """
    
    # Step 1: Load template
    template = load_email_template()
    
    # Step 2: Prepare LLM context
    prompt = build_generation_prompt(
        resume=state['resume_text'],
        job_info=state['job_description'],
        job_id=state['job_id'],
        job_url=state['job_url'],
        research=state['research_data'],
        template=template
    )
    
    # Step 3: Generate email with LLM
    response = llm.invoke(prompt)
    
    # Step 4: Parse JSON
    email_data = parse_json_response(response)
    
    # Step 5: Validate email quality
    validation_issues = validate_email(email_data)
    
    # Step 6: Update and return state
    return updated_state
```

---

## Key Features

### 1. Resume Extraction & Analysis

```mermaid
graph TB
    A["PDF Resume Path"] --> B["PyPDF extraction<br/>to text"]
    B --> C["Resume text<br/>in state"]
    
    C --> D["LLM Analysis"]
    D --> D1["Extract: Name"]
    D --> D2["Extract: Skills"]
    D --> D3["Extract: Experience"]
    D --> D4["Extract: Projects"]
    
    D1 --> E["Use in email<br/>signature"]
    D2 --> F["Match with<br/>job requirements"]
    D3 --> F
    D4 --> F
    F --> G["Highlight 2-3<br/>relevant achievements"]
    
    style B fill:#fff9c4
    style G fill:#c8e6c9
```

### 2. Job ID & URL Integration

The Personalizer ensures Job ID and URL are properly incorporated:

```python
# If Job ID found
if job_id != "N/A":
    email_subject = f"Application for {role} - ID: {job_id}"

# If Job URL found
email_body = f"""
...
For reference, here is the job posting: {job_url}
...
"""
```

### 3. Email Template Guidance

```mermaid
graph TD
    A["Email Template<br/>config/email_template.txt"] --> B["Example structure:<br/>- Opening hook<br/>- Why interested<br/>- Relevant skills<br/>- Call to action<br/>- Signature"]
    
    B --> C["LLM uses template<br/>as structural guide<br/>NOT rigid template"]
    
    C --> D["Generates unique<br/>personalized email<br/>for each opportunity"]
    
    style A fill:#fff9c4
    style D fill:#c8e6c9
```

### 4. Validation Engine

```mermaid
graph TB
    subgraph Checks["Validation Checks"]
        A1["Placeholder detection<br/>regex: \\[.*\\]"]
        A2["Subject length<br/>< 60 chars"]
        A3["Resume mention<br/>body contains<br/'resume'|'attached'"]
    end
    
    subgraph Results["Results"]
        B1["Clean ✅<br/>No issues"]
        B2["Warnings ⚠️<br/>Minor issues<br/>Continue anyway"]
        B3["Failed ❌<br/>Reject email"]
    end
    
    Checks --> Results
    
    style B1 fill:#c8e6c9
    style B2 fill:#fff9c4
    style B3 fill:#ffccbc
```

---

## Agent State Transformation

### Input State (from Researcher)

```python
{
    "company_name": "Google",
    "job_role_query": "Generative AI Engineer India",
    "recruiter_email": "careers@google.com",
    
    # From Researcher:
    "job_description": "Senior Generative AI Engineer...",
    "job_id": "GGL-2024-98765",
    "job_url": "https://careers.google.com/jobs/apply/...",
    "research_data": {...},
    
    # Original input:
    "resume_text": "...",
    "resume_path": "/path/to/resume.pdf",
    
    "status": "drafting"
}
```

### Output State (to Sender)

```python
{
    # ... all previous fields preserved ...
    
    # NEW FIELDS ADDED BY PERSONALIZER
    "email_draft": {
        "subject": "Generative AI Engineer Application - ID: GGL-2024-98765",
        "body": """Dear Hiring Team,

I am writing to express my strong interest in the Generative AI 
Engineer position at Google (ID: GGL-2024-98765).

With my background in large language models and prompt engineering 
from my work at [Company], I am confident I can contribute 
meaningfully to your team. My experience fine-tuning models and 
implementing RAG systems directly aligns with the role requirements 
you've outlined.

Please find my resume attached for your review. I would welcome 
the opportunity to discuss how my expertise can support Google's 
AI initiatives.

Best regards,
[Candidate Name]
"""
    },
    
    "validation_issues": [
        "Subject line is 72 characters (> 60 recommended)"
    ],
    
    "status": "reviewing"  # Updated status
}
```

---

## Performance Metrics

| Metric | Value | Notes |
|--------|-------|-------|
| **Prompt size** | 1,500-3,000 tokens | Includes context + instructions |
| **LLM generation time** | 5-15 seconds | Ollama inference (CPU) |
| **Validation time** | < 100ms | Quick regex/text checks |
| **Total per email** | 6-16 seconds | Sequential processing |

---

## Customization & Tuning

### Email Template Guide

Edit `config/email_template.txt`:

```
Dear [Hiring Manager],

I am writing to express my interest in the [Role] position at [Company].

[Key achievement that matches job description]
[Another relevant skill/project]
[Why you're excited about the company/role]

I would appreciate the opportunity to discuss how my background 
aligns with your needs. Please find my resume attached.

Best regards,
[Your Name]
```

### LLM Model Variation

```python
# config/settings.py
WRITER_MODEL = "llama3.1:latest"
# Alternatives:
# - "mistral:latest" (faster, less verbose)
# - "neural-chat:latest" (friendly tone)
# - "dolphin-mixtral:latest" (more creative)
```

### Validation Customization

```python
# personalizer.py - adjust validation rules
def validate_email(email_data):
    issues = []
    
    # Make subject check optional
    # if len(subject) > 60:
    #     issues.append("Subject line too long")
    
    # Require Job ID mention
    if "[Job ID]" not in body and "ID:" not in body:
        issues.append("Job ID not mentioned in email")
    
    return issues
```

---

## Error Handling

```mermaid
graph TD
    A["Generate Email"] --> B{LLM Response<br/>valid?}
    B -->|Connection error| C["❌ Ollama not running"]
    B -->|Timeout| D["❌ LLM too slow"]
    B -->|Invalid response| E["Fallback: Parse text"]
    B -->|Success| F["Parse JSON"]
    
    C --> G["Return error<br/>status: failed_personalization"]
    D --> G
    
    E --> H["Extract subject & body<br/>from raw text"]
    H --> I["⚠️ Lower confidence"]
    I --> J["Update state anyway"]
    
    F --> K["Validate extracted data"]
    K --> J
    
    J --> L["Return to Supervisor"]
    G --> L
    
    style C fill:#ffccbc
    style F fill:#c8e6c9
```

---

## Integration with Workflow

```mermaid
graph LR
    A["Research Agent<br/>completes"] -->|state.job_description| B["Personalizer<br/>Agent starts"]
    B -->|processes| C["Llama 3.1<br/>generates email"]
    C -->|state.email_draft| D["Supervisor<br/>receives"]
    D -->|human review| E["⏸️ Interrupt<br/>before Sender"]
    E -->|approved| F["Sender Agent<br/>continues"]
    
    style A fill:#f3e5f5
    style B fill:#f3e5f5
    style E fill:#ffd54f
    style F fill:#f3e5f5
```

---

## Next Steps

After personalization and human approval, the state (including `email_draft` with subject and body) is passed to the **[Sender Agent](sender-agent.md)** which handles delivery via Gmail SMTP.

