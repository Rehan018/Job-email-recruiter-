# Documentation Index 📚

Complete documentation for the AI Job Outreach Agent project. Start here to understand the system.

---

## 📖 Documentation Structure

```mermaid
graph TD
    A["Start Here<br/>README.md"] --> B["🏗️ Architecture"]
    A --> C["🤖 Agents"]
    A --> D["🛠️ Tech Stack"]
    
    B --> B1["System Architecture<br/>architecture.md<br/>Complete system design"]
    
    C --> C1["Research Agent<br/>research-agent.md<br/>Job discovery workflow"]
    C --> C2["Personalizer Agent<br/>personalizer-agent.md<br/>Email generation workflow"]
    C --> C3["Sender Agent<br/>sender-agent.md<br/>Email delivery workflow"]
    
    D --> D1["Tech Stack Summary<br/>tech-stack.md<br/>Technologies & alternatives"]
    
    style A fill:#e3f2fd
    style B fill:#f3e5f5
    style C fill:#f3e5f5
    style D fill:#f3e5f5
```

---

## 📄 Document Guide

### 1. **README.md** - Start Here ⭐
**For**: First-time users, quick reference, getting started
- Project overview & key features
- Quick start guide
- Installation & configuration
- Troubleshooting common issues
- Project structure

[→ Read README.md](../README.md)

---

### 2. **architecture.md** - System Design 🏗️
**For**: Understanding the overall system, developers, architects
- System architecture diagram
- Data flow between agents
- Agent state model (Pydantic)
- Technology stack map
- Execution flow & control
- Error handling strategy
- Deployment considerations

[→ Read architecture.md](architecture.md)

---

### 3. **research-agent.md** - Job Discovery 🔍
**For**: Understanding how jobs are found and researched
- Research agent workflow
- DuckDuckGo search phase
- Playwright browser automation
- LLM extraction with Llama 3.1
- State input/output
- Error handling & fallbacks
- Performance metrics
- Customization options

[→ Read research-agent.md](research-agent.md)

---

### 4. **personalizer-agent.md** - Email Generation ✍️
**For**: Understanding email drafting and personalization
- Personalizer agent workflow
- Context preparation
- LLM email generation with Llama 3.1
- Email validation pipeline
- Resume analysis & matching
- Job ID/URL integration
- Email template guidance
- State transformation
- Validation engine

[→ Read personalizer-agent.md](personalizer-agent.md)

---

### 5. **sender-agent.md** - Email Delivery 📧
**For**: Understanding email sending and persistence
- Sender agent workflow
- MIME message formatting
- Resume attachment handling
- Gmail SMTP authentication
- Email delivery process
- SQLite logging & duplicate prevention
- Error handling
- Security best practices
- Troubleshooting SMTP issues

[→ Read sender-agent.md](sender-agent.md)

---

### 6. **tech-stack.md** - Technologies 🛠️
**For**: Understanding technology choices, alternatives, compatibility
- Complete technology matrix
- Component breakdown
- Why each technology was chosen
- Integration patterns
- Performance requirements
- Installation guide
- Alternative options comparison
- Future upgrade paths

[→ Read tech-stack.md](tech-stack.md)

---

## 🎯 Quick Navigation by Use Case

### "I want to understand the entire system"
1. Read: [README.md](../README.md) (overview)
2. Read: [architecture.md](architecture.md) (system design)
3. Skim: Individual agent docs for details

### "I want to customize the research phase"
1. Read: [research-agent.md](research-agent.md)
2. Reference: [tech-stack.md](tech-stack.md#3-web--automation) for DuckDuckGo/Playwright
3. See: Customization section in research-agent.md

### "I want to improve email quality"
1. Read: [personalizer-agent.md](personalizer-agent.md)
2. Review: Validation engine & LLM prompt
3. Customize: Email template & LLM model selection

### "I'm getting email sending errors"
1. Read: [sender-agent.md](sender-agent.md#troubleshooting)
2. Check: Gmail credentials in config/settings.py
3. Verify: 2FA and App Password setup

### "I want to understand the tech stack"
1. Read: [tech-stack.md](tech-stack.md)
2. See: Comparison tables for alternatives
3. Review: Installation & requirements

### "I want to deploy this to production"
1. Read: [architecture.md](architecture.md#deployment-considerations)
2. Review: [tech-stack.md](tech-stack.md#performance--resource-requirements)
3. Check: Security best practices in [sender-agent.md](sender-agent.md#security-best-practices)

---

## 📊 Documentation Relationships

```mermaid
graph LR
    A["README.md<br/>Overview & Setup"] --> B["architecture.md<br/>System Design"]
    B --> C["research-agent.md<br/>Discovery"]
    C --> D["personalizer-agent.md<br/>Generation"]
    D --> E["sender-agent.md<br/>Delivery"]
    
    F["tech-stack.md<br/>Technologies"] --> B
    F --> C
    F --> D
    F --> E
    
    style A fill:#e3f2fd
    style B fill:#c5e1a5
    style C fill:#ffccbc
    style D fill:#ffe0b2
    style E fill:#fce4ec
    style F fill:#b3e5fc
```

---

## 🔍 Feature Documentation Map

| Feature | Main Doc | Secondary Docs | Tech Stack Reference |
|---------|----------|-----------------|-------------------|
| **Job Research** | [research-agent.md](research-agent.md) | [architecture.md](architecture.md) | [tech-stack.md#3-web--automation) |
| **Email Drafting** | [personalizer-agent.md](personalizer-agent.md) | [architecture.md](architecture.md) | [tech-stack.md#2-large-language-models) |
| **Resume Parsing** | [personalizer-agent.md](personalizer-agent.md) | [tech-stack.md](tech-stack.md) | PyPDF |
| **Email Sending** | [sender-agent.md](sender-agent.md) | [architecture.md](architecture.md) | [tech-stack.md#4-email--communication) |
| **Duplicate Prevention** | [sender-agent.md](sender-agent.md) | [architecture.md](architecture.md) | SQLite |
| **State Management** | [architecture.md](architecture.md) | All agent docs | [tech-stack.md#5-data--persistence) |
| **Human-in-Loop** | [architecture.md](architecture.md) | [sender-agent.md](sender-agent.md) | [tech-stack.md#1-core-framework) |
| **Batch Processing** | [README.md](../README.md) | [architecture.md](architecture.md) | CSV |

---

## 🎓 Learning Path

### Beginner (Just getting started)
1. Read: README.md (5-10 min)
2. Install & run: Follow quick start (15-20 min)
3. Review: architecture.md overview section (10 min)

**Total time**: ~30 min

### Intermediate (Want to understand workflow)
1. Read: README.md completely (10 min)
2. Study: architecture.md with diagrams (20 min)
3. Skim: All three agent docs (20 min)
4. Reference: tech-stack.md for technologies (10 min)

**Total time**: ~60 min

### Advanced (Want to modify/extend)
1. Deep dive: architecture.md (30 min)
2. Study: Each agent doc in detail (45 min)
3. Review: Implementation code alongside docs (30 min)
4. Reference: tech-stack.md for alternatives (20 min)

**Total time**: ~2 hours

---

## 🔗 External Resources

### Framework & Orchestration
- [LangGraph Documentation](https://langchain-ai.github.io/langgraph/)
- [LangChain Documentation](https://python.langchain.com/)
- [Pydantic Documentation](https://docs.pydantic.dev/)

### LLM & AI
- [Ollama Website](https://ollama.com/)
- [Llama 3.1 Model Card](https://huggingface.co/meta-llama/Llama-2-7b)

### Web Automation
- [Playwright Documentation](https://playwright.dev/python/)
- [DuckDuckGo Search API](https://github.com/deedy5/duckduckgo_search)
- [BeautifulSoup Documentation](https://www.crummy.com/software/BeautifulSoup/)

### Email & Communication
- [Python smtplib Documentation](https://docs.python.org/3/library/smtplib.html)
- [Gmail App Passwords Setup](https://support.google.com/accounts/answer/185833)
- [MIME Protocol (RFC 2045)](https://datatracker.ietf.org/doc/html/rfc2045)

### Data & Databases
- [SQLite Documentation](https://www.sqlite.org/docs.html)
- [PyPDF Documentation](https://docs.pypi.org/project/pypdf/)

---

## 📝 Documentation Format

All documentation uses:
- **Markdown** for text content
- **Mermaid diagrams** for visual explanations
- **Code blocks** for implementation examples
- **Tables** for comparisons & reference data
- **Callout sections** for tips & warnings

### Diagram Types Used

- **Flowcharts** (graph TD): Process flows & workflows
- **Sequence Diagrams**: Agent interactions & message passing
- **Class Diagrams**: Data structures & state definitions
- **Graph Diagrams**: Architecture & relationships

---

## ❓ FAQ - "Which document should I read?"

**Q: "I don't know where to start"**
A: Begin with [README.md](../README.md)

**Q: "How does the whole system work?"**
A: Read [architecture.md](architecture.md)

**Q: "How do I customize job searching?"**
A: Read [research-agent.md](research-agent.md)

**Q: "Why do my emails sound generic?"**
A: Read [personalizer-agent.md](personalizer-agent.md)

**Q: "Why aren't emails being sent?"**
A: Read [sender-agent.md](sender-agent.md#troubleshooting)

**Q: "Can I use different LLMs?"**
A: See [tech-stack.md](tech-stack.md#llm-model-comparison)

**Q: "What are the hardware requirements?"**
A: See [tech-stack.md](tech-stack.md#performance--resource-requirements)

**Q: "How do I deploy this?"**
A: See [architecture.md](architecture.md#deployment-considerations)

---

## 📞 Document Maintenance

- **Last Updated**: January 2026
- **Maintained By**: AI Job Outreach Agent Team
- **Version**: 2.0 (Complete documentation)

### Reporting Issues
If documentation is unclear or outdated:
1. Check if the issue still exists in code
2. Verify with the relevant source code
3. Open an issue with specific document reference
4. Provide context about what was confusing

---

## 🎯 Key Takeaways

| Aspect | Document | Key Learning |
|--------|----------|--------------|
| **System Design** | [architecture.md](architecture.md) | LangGraph orchestration with human-in-loop |
| **Job Discovery** | [research-agent.md](research-agent.md) | Web search + browser automation + LLM extraction |
| **Email Quality** | [personalizer-agent.md](personalizer-agent.md) | Resume analysis + LLM generation + validation |
| **Reliability** | [sender-agent.md](sender-agent.md) | SMTP delivery + SQLite logging + error handling |
| **Technologies** | [tech-stack.md](tech-stack.md) | Local LLM, privacy-first, cost-effective |

---

## 🚀 Next Steps

1. **Understand** → Read [architecture.md](architecture.md)
2. **Setup** → Follow [README.md](../README.md) quick start
3. **Customize** → Edit specific agents with their docs
4. **Deploy** → Follow deployment guide in [architecture.md](architecture.md)
5. **Extend** → Use tech stack docs for adding features

---

**Happy Learning! 🚀**

For detailed information about any aspect, refer to the specific documentation linked above.

