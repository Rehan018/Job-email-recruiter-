# System Architecture 🏗️

## Overview

The AI Job Outreach Agent is a **multi-agent system** built on LangGraph, where three specialized agents (Researcher, Personalizer, Sender) coordinate through a central Supervisor to automate job applications.

---

## System Architecture Diagram

```mermaid
graph TB
    subgraph Supervisor["🎯 SUPERVISOR (LangGraph)"]
        State["AgentState<br/>TypedDict"]
        Workflow["StateGraph<br/>DAG"]
    end
    
    subgraph Agents["🤖 AGENT LAYER"]
        ResearchAgent["🔍 Researcher Agent<br/>LLM: Llama 3.1"]
        PersonalizerAgent["✍️ Personalizer Agent<br/>LLM: Llama 3.1"]
        SenderAgent["📧 Sender Agent<br/>No LLM"]
    end
    
    subgraph Tools["🛠️ TOOLS & SERVICES"]
        Search["Search Tool<br/>DuckDuckGo API"]
        Browser["Browser Automation<br/>Playwright"]
        EmailService["Email Service<br/>Gmail SMTP"]
        LLMEngine["LLM Engine<br/>Ollama Local"]
    end
    
    subgraph Data["💾 DATA & STATE"]
        StateManagement["State Persistence<br/>Pydantic TypedDict"]
        Database["Logging DB<br/>SQLite"]
        Resume["Resume<br/>PDF"]
        Targets["Target Companies<br/>CSV"]
    end
    
    subgraph Config["⚙️ CONFIGURATION"]
        Settings["settings.py<br/>API Keys & Models"]
        Template["Email Template<br/>Base Format"]
    end
    
    Supervisor --> Agents
    Agents --> Tools
    Tools --> LLMEngine
    Agents --> Data
    Config --> Agents
    Config --> Tools
    
    style Supervisor fill:#e1f5ff
    style Agents fill:#f3e5f5
    style Tools fill:#fff3e0
    style Data fill:#e8f5e9
    style Config fill:#fce4ec
```

---

## Data Flow Architecture

```mermaid
sequenceDiagram
    participant CSV as CSV<br/>targets.csv
    participant Supervisor as Supervisor<br/>LangGraph
    participant Researcher as Researcher<br/>Agent
    participant Personalizer as Personalizer<br/>Agent
    participant Sender as Sender<br/>Agent
    participant DB as SQLite<br/>Log
    
    CSV->>Supervisor: Load company & email
    Supervisor->>Researcher: Initialize state<br/>with company_name
    
    Researcher->>Researcher: Search job postings<br/>DuckDuckGo + Playwright
    Researcher->>Researcher: Extract Job ID<br/>& URL via LLM
    Researcher->>Supervisor: Return job_description,<br/>job_id, job_url
    
    Supervisor->>Personalizer: Pass research<br/>+ resume + job_info
    Personalizer->>Personalizer: LLM analyzes resume<br/>vs job description
    Personalizer->>Personalizer: Draft tailored<br/>email + subject
    Personalizer->>Supervisor: Return email_draft
    
    Supervisor->>Supervisor: ⏸️ INTERRUPT<br/>Human Review
    Supervisor->>Sender: User approves<br/>& resumes workflow
    
    Sender->>Sender: Format MIME message<br/>Attach resume PDF
    Sender->>Sender: Send via Gmail SMTP<br/>to recruiter_email
    Sender->>DB: Log sent email<br/>prevent duplicates
    Sender->>Supervisor: Return status<br/>completed
```

---

## Agent State Model

```mermaid
classDiagram
    class AgentState {
        +str company_name
        +str job_role_query
        +Optional~Dict~ research_data
        +Optional~str~ job_description
        +Optional~str~ job_id
        +Optional~str~ job_url
        +Optional~str~ recruiter_email
        +str resume_text
        +Optional~str~ resume_path
        +Optional~Dict~ email_draft
        +Optional~str~ error
        +str status
    }
    
    class ResearcherOutput {
        job_description: str
        job_id: str
        job_url: str
        research_data: Dict
        status: "drafting"
    }
    
    class PersonalizerOutput {
        email_draft: Dict[subject, body]
        validation_issues: List~str~
        status: "reviewing"
    }
    
    class SenderOutput {
        status: "completed|failed_sending"
        error: Optional~str~
    }
    
    AgentState --> ResearcherOutput
    ResearcherOutput --> PersonalizerOutput
    PersonalizerOutput --> SenderOutput
```

---

## Technology Stack Map

```mermaid
graph LR
    subgraph "Backend Framework"
        A1["Python 3.10+"]
        A2["LangGraph"]
        A3["LangChain"]
    end
    
    subgraph "LLM & AI"
        B1["Ollama<br/>Local Runtime"]
        B2["Llama 3.1<br/>Base Model"]
    end
    
    subgraph "Web Automation"
        C1["Playwright<br/>Browser Control"]
        C2["DuckDuckGo Search<br/>Web Search API"]
        C3["BeautifulSoup4<br/>HTML Parsing"]
    end
    
    subgraph "Communication"
        D1["smtplib<br/>Gmail SMTP"]
        D2["email.mime<br/>Message Formatting"]
    end
    
    subgraph "Data Handling"
        E1["Pydantic<br/>State Validation"]
        E2["SQLite<br/>Logging"]
        E3["PyPDF<br/>Resume Extraction"]
        E4["CSV<br/>Batch Processing"]
    end
    
    subgraph "Utilities"
        F1["Rich<br/>Terminal UI"]
        F2["python-dotenv<br/>Env Management"]
    end
    
    A1 --> A2
    A2 --> A3
    A3 --> B1
    B1 --> B2
    A2 --> C1
    A2 --> C2
    A2 --> D1
    A2 --> E1
    E1 --> E2
    A3 --> E3
    
    style A1 fill:#64b5f6
    style B1 fill:#81c784
    style C1 fill:#ffb74d
    style D1 fill:#e57373
    style E1 fill:#ba68c8
```

---

## Execution Flow

```mermaid
graph TD
    A["Start<br/>Load targets.csv"] --> B["For each company"]
    B --> C["Check duplicate<br/>in SQLite"]
    C -->|Already sent| D["⚠️ Skip company"]
    C -->|New target| E["Initialize AgentState"]
    
    E --> F["Execute: Researcher"]
    F --> F1["DuckDuckGo search"]
    F1 --> F2["Playwright visit career page"]
    F2 --> F3["LLM extract Job ID & URL"]
    F3 --> G["State: research complete"]
    
    G --> H["Execute: Personalizer"]
    H --> H1["Load email template"]
    H1 --> H2["LLM analyze resume vs JD"]
    H2 --> H3["Draft tailored email"]
    H3 --> H4["Validate email quality"]
    H4 --> I["State: email_draft ready"]
    
    I --> J["⏸️ INTERRUPT<br/>Human Review"]
    J -->|User approves| K["Resume workflow"]
    J -->|User rejects| L["Skip sending"]
    
    K --> M["Execute: Sender"]
    M --> M1["Format MIME message"]
    M1 --> M2["Attach resume PDF"]
    M2 --> M3["Send via Gmail SMTP"]
    M3 --> M4["Log to SQLite"]
    M4 --> N["✅ Complete"]
    
    L --> O["Move to next company"]
    N --> O
    D --> O
    O --> P{More companies?}
    P -->|Yes| B
    P -->|No| Q["End<br/>All companies processed"]
    
    style A fill:#90caf9
    style J fill:#ffd54f
    style N fill:#81c784
    style Q fill:#90caf9
```

---

## Key Design Decisions

| Decision | Rationale |
|----------|-----------|
| **Local LLM (Ollama)** | Privacy-first, no cloud uploads, cost-effective |
| **LangGraph StateGraph** | Type-safe state management, clear DAG workflow |
| **Playwright over Selenium** | Modern API, better async support, dynamic content handling |
| **Human-in-Loop Interrupts** | Safety mechanism, user approves before email sent |
| **SQLite for Logging** | Lightweight, no external DB needed, prevents duplicates |
| **Batch Processing from CSV** | Scalable, easy to manage target lists |
| **Gmail SMTP** | Reliable, widely available, App Password support |
| **Pydantic TypedDict** | Type hints, runtime validation, clear contracts |

---

## Error Handling Strategy

```mermaid
graph TB
    A["Agent Execution"] --> B{Error Occurs?}
    B -->|No| C["Continue to next agent"]
    B -->|Yes| D["Catch exception"]
    D --> E["Log error to state"]
    E --> F["Update status<br/>failed_*"]
    F --> G["Return state<br/>with error field"]
    G --> H["Supervisor checks status"]
    H --> I{Fatal error?}
    I -->|Yes| J["⏸️ Interrupt workflow<br/>Skip email send"]
    I -->|No| K["Log & continue<br/>next company"]
    
    style A fill:#e3f2fd
    style B fill:#fff9c4
    style J fill:#ffcdd2
    style K fill:#c8e6c9
```

---

## Deployment Considerations

| Component | Deployment Note |
|-----------|-----------------|
| **Ollama** | Must run locally or on accessible network. Model download required (~4GB for llama3.1). |
| **Playwright** | Requires `playwright install chromium` before first use. |
| **Resume PDF** | Must be accessible at configured path. Extracted on every run. |
| **Gmail Credentials** | App Password required (2FA must be enabled). Not stored in code, use environment variables. |
| **Database** | SQLite auto-created in `data/` on first run. No server needed. |
| **CSV Targets** | Can be updated without restarting. Supervisor processes each run. |

---

## Security Architecture

```mermaid
graph TB
    subgraph "Data Security"
        A["Local LLM Processing<br/>No cloud upload"]
        B["Resume in memory<br/>Not persisted"]
        C["Gmail App Password<br/>From env, not in code"]
    end
    
    subgraph "Application Security"
        D["SQLite encryption<br/>Optional"]
        E["PDF extraction<br/>In memory only"]
        F["No API keys in code<br/>config/settings.py managed"]
    end
    
    subgraph "Workflow Security"
        G["Human-in-loop<br/>Approval required"]
        H["Duplicate prevention<br/>SQLite checks"]
        I["Error logging<br/>For audit trail"]
    end
    
    A --> X["No data leaves<br/>your machine"]
    B --> X
    C --> X
    D --> Y["Audit trail<br/>for compliance"]
    E --> Y
    F --> Y
    G --> Z["User control<br/>before send"]
    H --> Z
    I --> Z
```

---

This architecture ensures **scalability, safety, privacy, and maintainability** while keeping the system simple and understandable.
