# Tech Stack Summary 🛠️

Complete technology overview for the AI Job Outreach Agent system.

---

## Technology Matrix by Component

```mermaid
graph TB
    subgraph Core["🎯 CORE FRAMEWORK"]
        Python["Python 3.10+"]
        LangGraph["LangGraph<br/>Agent Orchestration"]
        LangChain["LangChain<br/>LLM Integration"]
    end
    
    subgraph LLM["🤖 LARGE LANGUAGE MODELS"]
        Ollama["Ollama<br/>Local LLM Runtime"]
        Llama["Llama 3.1<br/>7B-405B Parameters"]
    end
    
    subgraph Web["🌐 WEB & AUTOMATION"]
        DuckDuckGo["DuckDuckGo Search<br/>Web Discovery API"]
        Playwright["Playwright<br/>Browser Automation"]
        BeautifulSoup["BeautifulSoup4<br/>HTML Parsing"]
    end
    
    subgraph Email["📧 EMAIL & COMMUNICATION"]
        SMTP["smtplib<br/>Gmail SMTP Protocol"]
        MIME["email.mime<br/>Message Formatting"]
        Gmail["Gmail<br/>Email Service"]
    end
    
    subgraph Data["💾 DATA & PERSISTENCE"]
        Pydantic["Pydantic<br/>State Validation"]
        SQLite["SQLite<br/>Database"]
        PyPDF["PyPDF<br/>PDF Extraction"]
        CSV["CSV<br/>Batch Processing"]
    end
    
    subgraph Utils["⚙️ UTILITIES"]
        Rich["Rich<br/>Terminal UI"]
        DotEnv["python-dotenv<br/>Environment Variables"]
    end
    
    Core --> LLM
    LLM --> Web
    Web --> Email
    Email --> Data
    Data --> Utils
    
    style Core fill:#e3f2fd
    style LLM fill:#f3e5f5
    style Web fill:#fff3e0
    style Email fill:#fce4ec
    style Data fill:#e8f5e9
    style Utils fill:#f1f8e9
```

---

## Detailed Component Breakdown

### 1. Core Framework

| Technology | Purpose | Version | License |
|-----------|---------|---------|---------|
| **Python** | Application runtime | 3.10+ | PSF (Free) |
| **LangGraph** | Multi-agent orchestration & state management | Latest | MIT |
| **LangChain** | LLM abstraction layer & chaining | Latest | MIT |
| **Pydantic** | Type-safe state validation | V1/V2 | MIT |

**Why these choices?**
- Python: Widely supported, large ML/AI ecosystem
- LangGraph: Type-safe DAG workflows, human-in-loop support
- LangChain: Unified API for multiple LLM providers
- Pydantic: Runtime validation prevents state corruption

---

### 2. Large Language Models

```mermaid
graph TB
    A["Ollama<br/>Local LLM Runtime"] --> B["Features"]
    
    B --> B1["✅ Runs models locally<br/>CPU/GPU optimized"]
    B --> B2["✅ No internet required<br/>Privacy-first"]
    B --> B3["✅ No API keys needed<br/>Free & open-source"]
    B --> B4["✅ Multiple model support<br/>Llama, Mistral, etc."]
    
    C["Llama 3.1<br/>Base LLM Model"] --> D["Capabilities"]
    
    D --> D1["📚 Knowledge cutoff:<br/>April 2024"]
    D --> D2["🎯 Instruction following:<br/>High quality"]
    D --> D3["⚡ Inference speed:<br/>Fast on CPU"]
    D --> D4["💾 Model size:<br/>7B-405B variants"]
    
    style A fill:#c5cae9
    style C fill:#c5cae9
    style B1 fill:#bbdefb
    style C1 fill:#bbdefb
```

**Model Variants:**
- **7B**: Fast, lightweight (laptop-friendly)
- **13B**: Balance of speed and quality
- **70B**: Superior reasoning (requires more GPU)
- **405B**: State-of-the-art (server-grade hardware)

**Integration:**
```python
from langchain_ollama import ChatOllama

llm = ChatOllama(model="llama3.1:latest")
response = llm.invoke(prompt)
```

---

### 3. Web & Automation

#### DuckDuckGo Search

```mermaid
graph TD
    A["ddgs Python library"] --> B["DuckDuckGo API<br/>No authentication"]
    B --> C["Advantages"]
    
    C --> C1["🔍 Comprehensive results<br/>Multiple sources"]
    C --> C2["⚡ Fast searches<br/>< 1 second"]
    C --> C3["🛡️ Privacy<br/>No IP logging"]
    C --> C4["📊 JSON format<br/>Easy parsing"]
    
    D["Alternative tools"] --> D1["Google Search API<br/>Paid, requires API key"]
    D --> D2["Bing Search API<br/>Paid, Microsoft"]
    D --> D3["Serper API<br/>Freemium, third-party"]
    
    style B fill:#f57f17
    style C1 fill:#fff9c4
```

**Usage Example:**
```python
from ddgs import DDGS

ddgs = DDGS()
results = ddgs.text(f"{company} {role_query}", max_results=3)
# Returns: [{"title": "...", "href": "...", "body": "..."}]
```

#### Playwright Browser Automation

```mermaid
graph TB
    A["Playwright<br/>Modern Browser Automation"] --> B["Supports"]
    
    B --> B1["Chrome/Chromium"]
    B --> B2["Firefox"]
    B --> B3["WebKit/Safari"]
    
    C["Key features for scraping"] --> C1["✅ JavaScript execution<br/>Dynamic content"]
    C --> C2["✅ DOM manipulation<br/>page.inner_text()"]
    C --> C3["✅ Network control<br/>Request interception"]
    C --> C4["✅ Error handling<br/>Timeouts & retries"]
    C --> C5["✅ Headless mode<br/>No browser UI"]
    
    style A fill:#ffe0b2
    style C1 fill:#fff9c4
```

**Usage Example:**
```python
from playwright.sync_api import sync_playwright

with sync_playwright() as p:
    browser = p.chromium.launch(headless=True)
    page = browser.new_page()
    page.goto(url, timeout=30000, wait_until="domcontentloaded")
    content = page.inner_text("body")
    browser.close()
```

**Comparison with Alternatives:**

| Tool | Selenium | Playwright | Puppeteer |
|------|----------|-----------|-----------|
| **Speed** | Slow | Fast | Very Fast |
| **Setup** | Complex | Simple | Simple |
| **API** | Verbose | Modern | JavaScript |
| **Support** | Legacy | Active | Active |
| **Language** | Python/Java/etc | Python/JS/etc | JavaScript only |

---

### 4. Email & Communication

#### Gmail SMTP

```mermaid
graph TB
    A["Gmail SMTP Server<br/>smtp.gmail.com:465"] --> B["Authentication"]
    B --> B1["Requires:<br/>- Gmail account<br/>- 2FA enabled<br/>- App Password"]
    
    C["Connection Security"] --> C1["SSL/TLS encryption<br/>Port 465"]
    C1 --> C2["All data encrypted<br/>during transmission"]
    
    D["MIME Protocol"] --> D1["email.mime.multipart"]
    D1 --> D2["Supports:<br/>- Plain text & HTML<br/>- Attachments<br/>- Multiple recipients"]
    
    style A fill:#e57373
    style B1 fill:#ffccbc
    style C1 fill:#fff9c4
```

**Email Flow:**
```
smtplib.SMTP_SSL() 
  → server.login() 
  → server.send_message() 
  → Gmail queue 
  → Delivered to recipient
```

#### MIME Message Structure

```python
from email.mime.multipart import MIMEMultipart
from email.mime.text import MIMEText
from email.mime.base import MIMEBase

msg = MIMEMultipart()
msg['From'] = sender
msg['To'] = recipient
msg['Subject'] = subject

# Add body
msg.attach(MIMEText(body, 'plain'))

# Add attachment
part = MIMEBase('application', 'octet-stream')
part.set_payload(file_bytes)
msg.attach(part)
```

---

### 5. Data & Persistence

#### Pydantic State Management

```mermaid
graph TD
    A["Pydantic TypedDict"] --> B["AgentState"]
    B --> C["Type Safety"]
    
    C --> C1["✅ Static type hints<br/>IDE autocompletion"]
    C --> C2["✅ Runtime validation<br/>Catch errors early"]
    C --> C3["✅ Self-documenting<br/>Clear contracts"]
    
    D["Benefits"] --> D1["Prevents state<br/>corruption"]
    D --> D2["Ensures data<br/>integrity"]
    D --> D3["Speeds debugging<br/>Type errors caught"]
    
    style A fill:#ba68c8
    style C1 fill:#e1bee7
```

**State Definition:**
```python
from typing import TypedDict, Optional, Dict, Any

class AgentState(TypedDict):
    company_name: str
    job_description: Optional[str]
    job_id: Optional[str]
    resume_text: str
    email_draft: Optional[Dict[str, str]]
    status: str
    error: Optional[str]
```

#### SQLite Database

```mermaid
graph TB
    A["SQLite<br/>Embedded Database"] --> B["Advantages for this project"]
    
    B --> B1["📁 Single file database<br/>No server needed"]
    B --> B2["⚡ Fast local queries<br/>No network latency"]
    B --> B3["💾 Persistent storage<br/>Survives restarts"]
    B --> B4["🔒 ACID compliance<br/>Data integrity"]
    B --> B5["🆓 Zero config<br/>Auto-create tables"]
    
    C["Logging schema"] --> C1["sent_emails table:<br/>- company_name<br/>- recruiter_email<br/>- timestamp"]
    
    style A fill:#81c784
    style B1 fill:#c8e6c9
```

**Schema & Queries:**
```python
# Create table
CREATE TABLE sent_emails (
    id INTEGER PRIMARY KEY,
    company_name TEXT NOT NULL,
    recruiter_email TEXT NOT NULL,
    timestamp DATETIME DEFAULT CURRENT_TIMESTAMP,
    UNIQUE(company_name, recruiter_email)
);

# Check if already sent
SELECT * FROM sent_emails 
WHERE company_name = ? AND recruiter_email = ?;

# Log sent email
INSERT INTO sent_emails (company_name, recruiter_email) 
VALUES (?, ?);
```

#### PyPDF for Resume Extraction

```mermaid
graph TB
    A["Resume PDF"] --> B["PyPDF.PdfReader()"]
    B --> C["Extract text from pages"]
    C --> D["Raw resume text<br/>in state"]
    
    E["Features"] --> E1["✅ Page-by-page<br/>extraction"]
    E --> E2["✅ Preserve formatting<br/>structure"]
    E --> E3["✅ Handle various<br/>PDF versions"]
    
    style B fill:#fff9c4
    style D fill:#c8e6c9
```

**Usage:**
```python
from pypdf import PdfReader

pdf_reader = PdfReader(resume_path)
resume_text = "".join(
    page.extract_text() 
    for page in pdf_reader.pages
)
```

---

### 6. Utilities

#### Rich Terminal UI

```
┌─────────────────────────────────────────┐
│ PROCESSING: Google (careers@google.com) │
├─────────────────────────────────────────┤
│ --- RESEARCHING: Google ---             │
│ ✅ Found job posting                    │
│ ✅ Extracted Job ID: GGL-2024-98765     │
│ ✅ Generated email draft                │
│ ⏸️  WAITING FOR HUMAN APPROVAL          │
│ ✅ Email SENT to careers@google.com     │
└─────────────────────────────────────────┘
```

**Usage:**
```python
from rich.console import Console

console = Console()
console.print("[green]✅ Email sent![/green]")
console.log("Processing completed")
```

#### python-dotenv Environment Variables

```python
# .env file
SENDER_EMAIL=my-email@gmail.com
GMAIL_APP_PASSWORD=xxxx xxxx xxxx xxxx

# Load in code
from dotenv import load_dotenv
import os

load_dotenv()
sender_email = os.getenv('SENDER_EMAIL')
```

---

## Technology Stack Summary Table

```mermaid
graph TB
    subgraph Infrastructure["🏗️ Infrastructure"]
        A1["Python 3.10+ Runtime"]
        A2["pip Package Manager"]
        A3["Virtual Environment"]
    end
    
    subgraph Framework["🎯 Framework & Orchestration"]
        B1["LangGraph"]
        B2["LangChain"]
        B3["Pydantic"]
    end
    
    subgraph AI["🤖 AI & ML"]
        C1["Ollama (Local Runtime)"]
        C2["Llama 3.1 (Model)"]
    end
    
    subgraph Web["🌐 Web"]
        D1["DuckDuckGo Search"]
        D2["Playwright"]
        D3["BeautifulSoup4"]
    end
    
    subgraph Email["📧 Email"]
        E1["smtplib (Python stdlib)"]
        E2["email.mime (Python stdlib)"]
        E3["Gmail SMTP Service"]
    end
    
    subgraph Database["💾 Data"]
        F1["SQLite"]
        F2["Pydantic TypedDict"]
        F3["PyPDF"]
        F4["CSV"]
    end
    
    subgraph DevTools["⚙️ Dev Tools"]
        G1["Rich"]
        G2["python-dotenv"]
        G3["pytest (optional)"]
    end
    
    Infrastructure --> Framework
    Framework --> AI
    AI --> Web
    Web --> Email
    Email --> Database
    Database --> DevTools
```

---

## Installation & Requirements

### Complete requirements.txt

```
# Core Framework
langchain==0.1.x
langchain-ollama==0.1.x
langgraph==0.0.x
pydantic==2.x

# Web Automation
playwright==1.40.x
beautifulsoup4==4.12.x

# Search
ddgs==3.9.x

# Data Processing
pypdf==4.x
python-dotenv==1.0.x

# UI & Logging
rich==13.x

# Optional: Testing
pytest==7.x
pytest-asyncio==0.21.x
```

### Installation

```bash
# Create virtual environment
python3 -m venv venv
source venv/bin/activate  # On Windows: venv\Scripts\activate

# Install dependencies
pip install -r requirements.txt

# Install Playwright browsers
playwright install chromium

# Start Ollama (in separate terminal)
ollama serve
```

---

## Performance & Resource Requirements

```mermaid
graph TB
    subgraph CPU["🖥️ CPU Requirements"]
        A1["Llama 3.1 (7B): 4 cores recommended<br/>Llama 3.1 (13B): 8 cores recommended<br/>Llama 3.1 (70B): 16+ cores"]
    end
    
    subgraph Memory["💾 RAM Requirements"]
        B1["Llama 3.1 (7B): 8 GB RAM<br/>Llama 3.1 (13B): 16 GB RAM<br/>Llama 3.1 (70B): 48 GB RAM"]
    end
    
    subgraph Storage["📦 Storage"]
        C1["Ollama models: 4-40 GB<br/>Virtual environment: 1-2 GB<br/>Data & logs: < 1 GB"]
    end
    
    subgraph Network["🌐 Network"]
        D1["Initial model download: Requires internet<br/>Email sending: Internet required<br/>Web search: Internet required"]
    end
    
    style A1 fill:#ffccbc
    style B1 fill:#ffccbc
    style C1 fill:#fff9c4
    style D1 fill:#fff9c4
```

---

## Comparison with Alternatives

### LLM Framework Comparison

| Framework | LangGraph | LlamaIndex | CrewAI | AutoGen |
|-----------|-----------|-----------|--------|---------|
| **Graph support** | ✅ Native DAG | ❌ Limited | ✅ Teams | ✅ Agent loop |
| **Human-in-loop** | ✅ Built-in | ❌ No | ✅ Custom | ✅ Custom |
| **Type safety** | ✅ Full | ⚠️ Partial | ❌ Minimal | ❌ Minimal |
| **Learning curve** | ⭐⭐⭐ Medium | ⭐⭐ Easy | ⭐⭐⭐⭐ Hard | ⭐⭐⭐⭐ Hard |
| **Production ready** | ✅ Yes | ✅ Yes | ⚠️ Beta | ⚠️ Beta |

**Winner for this project**: LangGraph (best for orchestration + human approval)

### LLM Model Comparison

| Model | Speed | Quality | Privacy | Cost |
|-------|-------|---------|---------|------|
| **Llama 3.1** | ⭐⭐⭐ Fast | ⭐⭐⭐⭐ Good | ✅ Local | ✅ Free |
| **Mistral** | ⭐⭐⭐⭐ Very Fast | ⭐⭐⭐ Good | ✅ Local | ✅ Free |
| **GPT-4** | ⭐⭐ Slow | ⭐⭐⭐⭐⭐ Excellent | ❌ Cloud | 💰 Paid |
| **Claude 3** | ⭐⭐ Slow | ⭐⭐⭐⭐⭐ Excellent | ❌ Cloud | 💰 Paid |

**Winner for this project**: Llama 3.1 (best balance + privacy)

---

## Future Tech Stack Upgrades

```mermaid
graph TD
    A["Current Tech Stack<br/>Production"] --> B["Potential Upgrades"]
    
    B --> B1["Multi-LLM Support<br/>Add support for GPT-4,<br/>Claude 3 via LangChain"]
    B --> B2["Vector DB<br/>Pinecone/Milvus for<br/>resume/job matching"]
    B --> B3["Web Async<br/>httpx/aiohttp for<br/>parallel searches"]
    B --> B4["Database Upgrade<br/>PostgreSQL for<br/>production scale"]
    B --> B5["Monitoring<br/>Prometheus/Grafana for<br/>system metrics"]
    
    style A fill:#c8e6c9
    style B1 fill:#fff9c4
    style B4 fill:#fff9c4
```

---

## Tech Stack Documentation Links

- **LangGraph**: https://langchain-ai.github.io/langgraph/
- **LangChain**: https://python.langchain.com/
- **Playwright**: https://playwright.dev/python/
- **Ollama**: https://ollama.com/
- **Pydantic**: https://docs.pydantic.dev/
- **SQLite**: https://www.sqlite.org/
- **DuckDuckGo Search**: https://github.com/deedy5/duckduckgo_search
- **Rich**: https://rich.readthedocs.io/

---

This tech stack provides a **scalable, privacy-first, cost-effective solution** for automated job outreach with modern AI capabilities.

