# AI Job Outreach Agent 🚀

An autonomous AI agent system that automates job hunting by orchestrating specialized AI agents to research companies, identify job openings, draft hyper-personalized emails, and send them with your resume. Built with **LangGraph** for multi-agent orchestration and **Ollama** for local LLM inference.

![Status](https://img.shields.io/badge/Status-Active-success)
![Python](https://img.shields.io/badge/Python-3.10%2B-blue)
![AI](https://img.shields.io/badge/AI-Ollama%20%7C%20LangGraph-orange)

---

## 🎯 Overview

The AI Job Outreach Agent is a **multi-agent system** that automates the entire job application workflow:

1. **🔍 Research Agent** - Searches for job openings and extracts job details from career pages
2. **✍️ Personalizer Agent** - Analyzes resume vs job description and drafts tailored emails
3. **📧 Sender Agent** - Validates and sends emails via Gmail SMTP with resume attached
4. **👨‍💼 Supervisor** - Orchestrates the workflow and manages state between agents

Each agent is powered by **Llama 3.1** running locally via **Ollama**, ensuring privacy and cost-efficiency.

---

## 🌟 Key Features

| Feature | Description | Tech Stack |
|---------|-----------|-----------|
| **Multi-Agent Orchestration** | Supervisor manages researcher, personalizer, and sender agents with state persistence | LangGraph + Pydantic |
| **Deep Job Research** | Searches for "Generative AI" roles and visits career pages to extract Job IDs and Apply URLs | DuckDuckGo + Playwright |
| **Resume-Aware Personalization** | LLM analyzes candidate resume against job description to draft tailored, value-driven emails | Ollama + Llama 3.1 |
| **SMTP Email Delivery** | Sends emails with resume attachments via Gmail SMTP with human-in-the-loop approval | smtplib |
| **Duplicate Prevention** | SQLite database tracks sent emails to prevent duplicate applications | SQLite |
| **Batch Processing** | Process multiple companies from CSV file in a single run | CSV + Python |
| **Human-in-Loop Validation** | Interrupts workflow before sending for human approval of draft emails | LangGraph interrupt_before |

---

## 🛠️ Tech Stack by Component

### **Core Framework**

| Technology | Version | Purpose |
|-----------|---------|---------|
| **Python** | 3.10+ | Application runtime |
| **LangGraph** | Latest | Agent orchestration and workflow DAG |
| **Pydantic** | V1/V2 | State management and validation |

### **AI & LLM**

| Technology | Version | Purpose |
|-----------|---------|---------|
| **Ollama** | Latest | Local LLM runtime (privacy-first) |
| **Llama 3.1** | Latest | Base LLM model for all agents |
| **LangChain-Ollama** | Latest | Integration layer for LLM calls |

### **Web & Automation**

| Technology | Version | Purpose |
|-----------|---------|---------|
| **Playwright** | Latest | Browser automation for dynamic content scraping |
| **DuckDuckGo Search** | Latest | Web search API for job discovery |
| **BeautifulSoup4** | 4.x | HTML parsing (optional, fallback) |

### **Communication**

| Technology | Version | Purpose |
|-----------|---------|---------|
| **smtplib** | Built-in | Gmail SMTP for email sending |
| **email.mime** | Built-in | Email message formatting |

### **Data & Persistence**

| Technology | Version | Purpose |
|-----------|---------|---------|
| **SQLite** | Built-in | Logging sent emails and preventing duplicates |
| **CSV** | Built-in | Batch target company processing |

### **Utilities**

| Technology | Version | Purpose |
|-----------|---------|---------|
| **PyPDF** | Latest | Resume PDF extraction |
| **python-dotenv** | Latest | Environment variable management |
| **Rich** | Latest | Terminal UI and logging |

---

## 📊 Architecture Diagram

See [Architecture Overview](docs/architecture.md) for detailed system design.

---

## 🚀 Quick Start

### 1. Prerequisites

- **Python** 3.10 or higher
- **Ollama** installed and running locally

  ```bash
  # Install Ollama from https://ollama.com/
  # Then start the service
  ollama run llama3.1
  ```

- **Gmail App Password** for email sending ([Generate here](https://myaccount.google.com/apppasswords))
- **Browser** (Playwright will auto-install Chromium)

### 2. Installation

```bash
# Clone the repository
git clone https://github.com/Rehan018/Job-email-recruiter-.git
cd email-agent

# Create virtual environment
python3 -m venv venv
source venv/bin/activate  # On Windows: venv\Scripts\activate

# Install dependencies
pip install -r requirements.txt

# Install browser drivers for Playwright
playwright install chromium
```

### 3. Configuration

Create or update `config/settings.py`:

```python
SENDER_EMAIL = "your-email@gmail.com"
GMAIL_APP_PASSWORD = "your-app-password"  # Generate from Google Account
RESEARCH_MODEL = "llama3.1:latest"
WRITER_MODEL = "llama3.1:latest"
```

### 4. Prepare Data

Create `data/targets.csv` with target companies:

```csv
company_name,recruiter_email
Google,careers@google.com
Microsoft,jobs@microsoft.com
```

Add your resume to `data/resume.pdf`.

### 5. Run the Agent

```bash
 PYTHONPATH=. ./venv/bin/python src/supervisor.py
```

The supervisor will:

1. ✅ Research each company for "Generative AI" roles
2. ✅ Draft personalized emails based on your resume
3. ⏸️ **Wait for your approval** before sending
4. ✅ Send emails with your resume attached
5. ✅ Log all sent emails to prevent duplicates

---

## 📁 Project Structure

```
email-agent/
├── README.md                           # This file
├── requirements.txt                    # Python dependencies
├── config/
│   ├── settings.py                    # Configuration (API keys, models)
│   └── email_template.txt             # Email template guide
├── data/
│   ├── targets.csv                    # Target companies for outreach
│   ├── resume.pdf                     # Your resume (required)
│   └── job_outreach.db                # SQLite log (auto-created)
├── docs/
│   ├── architecture.md                # System architecture
│   ├── research-agent.md              # Research Agent workflow
│   ├── personalizer-agent.md          # Personalizer Agent workflow
│   └── sender-agent.md                # Sender Agent workflow
└── src/
    ├── main.py                        # Entry point
    ├── supervisor.py                  # LangGraph workflow orchestrator
    ├── state.py                       # AgentState TypedDict definition
    ├── logger.py                      # SQLite logging utilities
    ├── utils.py                       # Helper functions (PDF reading, etc.)
    ├── agents/
    │   ├── researcher.py              # Research Agent implementation
    │   ├── personalizer.py            # Personalizer Agent implementation
    │   └── sender.py                  # Sender Agent implementation
    └── tools/
        └── search.py                  # DuckDuckGo search utilities
```

---

## 🔄 Workflow

### Agent Pipeline

```
┌─────────────────────────────────────────────────────────┐
│  1. RESEARCHER AGENT                                    │
│  - Search company career pages                          │
│  - Extract Job IDs & Apply URLs using Playwright       │
│  - Output: job_description, job_id, job_url            │
└──────────────────┬──────────────────────────────────────┘
                   │
                   ▼
┌─────────────────────────────────────────────────────────┐
│  2. PERSONALIZER AGENT                                  │
│  - Analyze resume vs job description                   │
│  - Draft tailored, value-driven email                  │
│  - Validate for quality & placeholders                 │
│  - Output: email_draft (subject + body)                │
└──────────────────┬──────────────────────────────────────┘
                   │
                   ▼
         ⏸️ HUMAN REVIEW & APPROVAL
                   │
                   ▼
┌─────────────────────────────────────────────────────────┐
│  3. SENDER AGENT                                        │
│  - Send email via Gmail SMTP                           │
│  - Attach resume (PDF)                                 │
│  - Log sent email to SQLite                            │
│  - Output: status (completed / failed)                 │
└─────────────────────────────────────────────────────────┘
```

---

## 📚 Detailed Feature Documentation

Each feature has detailed documentation with Mermaid diagrams:

- **[Research Agent](docs/research-agent.md)** - Job discovery and scraping workflow
- **[Personalizer Agent](docs/personalizer-agent.md)** - Email personalization pipeline
- **[Sender Agent](docs/sender-agent.md)** - Email delivery system

---

## 🔐 Safety & Privacy

- **Local LLM Processing**: All prompts and resumes processed locally via Ollama
- **Duplicate Prevention**: SQLite database prevents sending duplicate emails
- **Human-in-Loop**: Workflow pauses before sending for your approval
- **No Cloud Upload**: No data sent to third-party AI services
- **Resume PDF**: Securely extracted and passed between agents in memory

---

## 🐛 Troubleshooting

### Ollama Connection Error

```
Error: Failed to connect to Ollama at http://localhost:11434
```

**Solution:** Ensure Ollama is running:

```bash
ollama serve
```

### Gmail Authentication Failed

```
Error: GMAIL_APP_PASSWORD not set
```

**Solution:** [Generate App Password](https://myaccount.google.com/apppasswords) and update `config/settings.py`.

### Playwright Timeout

```
Error: page.goto timeout (30000ms exceeded)
```

**Solution:** Increase timeout or check internet connection in `researcher.py`.

---

## 🚀 Future Enhancements

- [ ] LinkedIn job scraping integration
- [ ] Multi-LLM support (GPT-4, Claude)
- [ ] Email response classification
- [ ] Application tracking dashboard
- [ ] Interview preparation agent
- [ ] Salary negotiation guide

---

## 📝 License

MIT License - Feel free to use and modify.

---

## 🤝 Contributing

Contributions welcome! Please:

1. Fork the repository
2. Create a feature branch
3. Submit a pull request

---

## 📞 Support

For issues or questions:

- Check [troubleshooting](README.md#-troubleshooting) section
- Review feature documentation in `docs/`
- Open an issue on GitHub

---

**Built with ❤️ using LangGraph & Ollama**

### 3. Configuration

Edit `config/settings.py`:

```python
# config/settings.py
SENDER_EMAIL = "your-email@gmail.com"
GMAIL_APP_PASSWORD = "your-app-password"
```

Add your resume as `Rehan_AI_Resume.pdf` in the root directory.

### 4. Usage

Add target companies to `data/targets.csv`:

```csv
Company,Email
Google,tech-hiring@google.com
Meta,recruiting@fb.com
```

Run the agent:

```bash
PYTHONPATH=. ./venv/bin/python src/supervisor.py
```

## 📚 Documentation

Detailed feature breakdowns and architecture diagrams can be found in the [docs](./docs) folder:

- [**Feature Deep Dive & Architecture**](./docs/features.md): Explains how Researcher, Personalizer, and Sender work with visual diagrams.

## 📂 Project Structure

```
├── config/             # Settings and templates
├── data/               # Logs, DB, and target CSVs
├── src/
│   ├── agents/         # Researcher, Personalizer, Sender nodes
│   ├── tools/          # Search and Scraping tools
│   ├── logger.py       # SQLite logging logic
│   ├── state.py        # LangGraph state definition
│   └── supervisor.py   # Main entry point & orchestration
└── docs/               # Documentation
```
