# Research Agent 🔍

## Overview

The Research Agent is responsible for discovering job openings at target companies, extracting critical information (Job ID, Apply URL), and gathering job details. It uses **DuckDuckGo** for web search and **Playwright** for dynamic content scraping, powered by **Llama 3.1** via Ollama.

**Tech Stack**: DuckDuckGo, Playwright, Ollama (Llama 3.1), Python

---

## Workflow Diagram

```mermaid
graph TD
    A["Start<br/>company_name = Google<br/>job_role_query = 'Generative AI Engineer'"] --> B["Search Phase"]
    
    B --> B1["DuckDuckGo Search<br/>query: 'Google Generative AI Engineer careers'"]
    B1 --> B2["Receive search results<br/>List of URLs + snippets"]
    B2 --> B3["Parse top result URL<br/>Usually career page"]
    
    B3 --> C["Scraping Phase"]
    C --> C1["Launch Playwright<br/>Chromium browser"]
    C1 --> C2["Navigate to URL<br/>wait_until: domcontentloaded"]
    C2 --> C3{Page loaded<br/>successfully?}
    
    C3 -->|Yes| C4["Extract body text<br/>page.inner_text"]
    C4 --> C5["Cap at 4000 chars<br/>fit LLM context"]
    C3 -->|No| C6["Fallback to search<br/>snippets only"]
    
    C5 --> D["LLM Analysis Phase"]
    C6 --> D
    
    D --> D1["Combine search snippets<br/>+ page content"]
    D1 --> D2["Send to Llama 3.1<br/>Extraction prompt"]
    D2 --> D3["LLM parses response"]
    D3 --> D4["Extract JSON:<br/>job_summary, job_id,<br/>job_url, job_title"]
    
    D4 --> E{Valid JSON<br/>parsed?}
    E -->|Yes| F["Update AgentState<br/>with extracted data"]
    E -->|No| G["Fallback: Return<br/>raw LLM response"]
    
    F --> H["Return to Supervisor<br/>status: drafting"]
    G --> H
    
    style A fill:#e3f2fd
    style B fill:#fff9c4
    style C fill:#fff9c4
    style D fill:#fff9c4
    style H fill:#c8e6c9
```

---

## Detailed Process Flow

### Phase 1: Search & Discovery

```mermaid
sequenceDiagram
    participant Agent as Research Agent
    participant Search as DuckDuckGo API
    participant Results as Search Results
    
    Agent->>Search: search_company_careers(company,<br/>role_query)
    Search->>Search: Query: "Google<br/>Generative AI Engineer careers"
    Search->>Results: Fetch from index
    Results->>Search: Return top N results
    Search->>Agent: Return JSON list<br/>[{href, title, body}]
    
    Agent->>Agent: Parse JSON results
    Agent->>Agent: Extract top URL<br/>Usually: careers.google.com/*
    Note over Agent: First URL typically<br/>the career page
```

### Phase 2: Browser Automation & Scraping

```mermaid
graph TD
    A["Playwright<br/>Context Created"] --> B["Launch Chromium<br/>headless=True"]
    B --> C["Open new page"]
    C --> D["Navigate to URL<br/>timeout: 30s"]
    
    D --> E{Navigation<br/>successful?}
    E -->|Timeout| F["Catch exception<br/>Use fallback"]
    E -->|JavaScript error| F
    E -->|Success| G["Wait for<br/>domcontentloaded"]
    
    G --> H["Extract full HTML<br/>page.inner_text"]
    H --> I["Parse body content<br/>Remove scripts/styles"]
    I --> J["Truncate to 4000 chars<br/>LLM context limit"]
    J --> K["Store in<br/>full_page_content"]
    
    F --> L["Use search snippets<br/>fallback"]
    K --> M["Close browser<br/>cleanup"]
    L --> M
    M --> N["Return content<br/>to Agent"]
    
    style D fill:#ffe0b2
    style G fill:#ffe0b2
    style H fill:#ffe0b2
    style F fill:#ffccbc
    style L fill:#ffccbc
```

### Phase 3: LLM Extraction

```mermaid
graph TB
    A["Prepare LLM Prompt"] --> B["Combine:<br/>1. Search snippets JSON<br/>2. Full page text (4k chars)<br/>3. Extraction instructions"]
    
    B --> C["Llama 3.1 via Ollama<br/>llm.invoke prompt"]
    
    C --> D["LLM Response<br/>JSON format:<br/>{<br/>  job_summary: str,<br/>  job_id: str,<br/>  job_url: str,<br/>  job_title: str<br/>}"]
    
    D --> E["Parse JSON<br/>regex search"]
    
    E --> F{Valid JSON<br/>extracted?}
    F -->|Yes| G["Deserialize to dict"]
    F -->|No| H["Fallback: Use raw<br/>LLM response as summary"]
    F -->|Parse error| I["Return error<br/>status: failed_research"]
    
    G --> J["Extract fields:<br/>- job_summary<br/>- job_id<br/>- job_url"]
    H --> J
    
    J --> K["Return AgentState update"]
    I --> K
    
    style C fill:#c5cae9
    style D fill:#bbdefb
    style K fill:#c8e6c9
```

---

## Implementation Details

### Code Structure

```python
def researcher_node(state: AgentState) -> AgentState:
    """
    Main research agent function.
    
    Inputs (from AgentState):
    - company_name: str
    - job_role_query: str
    
    Outputs (updated AgentState):
    - job_description: str (summary from LLM)
    - job_id: str (extracted from page)
    - job_url: str (apply URL)
    - research_data: Dict (raw search results)
    - status: str ("drafting" or "failed_research")
    - error: Optional[str] (if exception)
    """
    
    # Step 1: Search
    search_results_json = search_company_careers(company, role)
    
    # Step 2: Scrape with Playwright
    full_page_content = scrape_with_playwright(search_results)
    
    # Step 3: Prepare LLM prompt
    combined_content = prepare_llm_context(search_results, page_content)
    
    # Step 4: LLM extraction
    llm_response = llm.invoke(extraction_prompt)
    
    # Step 5: Parse and return
    return updated_state
```

---

## Key Technologies

### 1. DuckDuckGo Search

```mermaid
graph LR
    A["Query String<br/>company + role"] --> B["DuckDuckGo API"]
    B --> C["Web Index"]
    C --> D["Return Results:<br/>URL + Title + Snippet"]
    D --> E["Agent parses JSON"]
    
    style B fill:#f57f17
    style D fill:#fff59d
```

| Feature | Benefit |
|---------|---------|
| **Free API** | No authentication required |
| **Privacy** | No tracking, no IP logging |
| **Diverse Results** | Multiple sources aggregated |
| **JSON Format** | Easy parsing in Python |

### 2. Playwright Browser Automation

```mermaid
graph TB
    A["Playwright<br/>sync_playwright()"] --> B["Chromium<br/>headless=True"]
    B --> C["Features"]
    
    C --> C1["✅ JavaScript execution"]
    C --> C2["✅ DOM content rendering"]
    C --> C3["✅ Dynamic content loading"]
    C --> C4["✅ Timeout handling"]
    C --> C5["✅ Network interception"]
    
    style B fill:#ffe0b2
    style C1 fill:#c8e6c9
    style C2 fill:#c8e6c9
    style C3 fill:#c8e6c9
    style C4 fill:#c8e6c9
    style C5 fill:#c8e6c9
```

**Why Playwright over other tools?**
- Modern, async-native API
- Handles dynamic content loading
- Automatic browser download
- Better error handling
- Cross-browser support

### 3. Ollama + Llama 3.1 LLM

```mermaid
graph TD
    A["Llama 3.1<br/>7B-405B parameters"] --> B["Local execution<br/>on CPU/GPU"]
    B --> C["Advantages"]
    
    C --> C1["🔒 Privacy - no cloud"]
    C --> C2["⚡ Speed - local"]
    C --> C3["💰 Cost - free"]
    C --> C4["📚 Knowledge cutoff<br/>April 2024"]
    
    style A fill:#a1887f
    style C1 fill:#bbdefb
    style C2 fill:#bbdefb
    style C3 fill:#bbdefb
    style C4 fill:#bbdefb
```

---

## Agent State Management

### Input State

```python
{
    "company_name": "Google",
    "job_role_query": "Generative AI Engineer India",
    "recruiter_email": "careers@google.com",
    "resume_text": "...",
    "resume_path": "/path/to/resume.pdf",
    "status": "start"
}
```

### Output State

```python
{
    # ... all input fields preserved ...
    
    # NEW FIELDS ADDED BY RESEARCHER
    "job_description": "Senior Generative AI Engineer position...",
    "job_id": "GGL-2024-98765",
    "job_url": "https://careers.google.com/jobs/apply/...",
    
    "research_data": {
        "search_raw": "[{href: ..., title: ..., body: ...}]"
    },
    
    "status": "drafting"  # Updated status
}
```

---

## Extraction Prompt Template

The LLM uses this prompt to extract structured data:

```
You are a refined job researcher.
Your goal is to find a specific open role for a "{role}" 
(or similar) at "{company}".

Here is the available information (Snippets + Top Career Page text):
{search_snippets}

{full_page_text}

INSTRUCTIONS:
1. Analyze the context.
2. Does this look like a legitimate job opening?
3. Determine the Specific Job ID (look for "Req ID", "Job ID", "Reference Code").
4. Determine the specific Apply URL (use the visited URL if valid).

Return valid JSON:
{
    "job_summary": "...",
    "job_id": "...",
    "job_url": "...",
    "job_title": "..."
}
```

---

## Error Handling & Fallbacks

```mermaid
graph TD
    A["Search Request"] --> B{DuckDuckGo<br/>responds?}
    B -->|No| C["❌ No results<br/>Error state"]
    B -->|Yes| D["Parse results"]
    
    D --> E{URL<br/>valid?}
    E -->|No| F["Use search snippet<br/>as fallback"]
    E -->|Yes| G["Attempt Playwright"]
    
    G --> H{Page<br/>loads?}
    H -->|Timeout| I["Use search snippet<br/>as fallback"]
    H -->|Error| I
    H -->|Success| J["Extract page content"]
    
    F --> K["LLM analyze snippet"]
    I --> K
    J --> K
    
    K --> L{LLM<br/>returns JSON?}
    L -->|No| M["Fallback: Return<br/>raw LLM text"]
    L -->|Yes| N["✅ Parse JSON"]
    
    M --> O["Updated state<br/>with raw content"]
    N --> O
    
    C --> P["Return error<br/>status: failed_research"]
    O --> Q["Return updated state"]
    P --> R["Supervisor handles error"]
    Q --> R
    
    style C fill:#ffccbc
    style F fill:#fff9c4
    style I fill:#fff9c4
    style M fill:#fff9c4
    style Q fill:#c8e6c9
```

---

## Performance Characteristics

| Metric | Value | Notes |
|--------|-------|-------|
| **Search time** | 1-3 seconds | DuckDuckGo API call |
| **Scraping time** | 5-15 seconds | Depends on page size & network |
| **LLM inference** | 3-8 seconds | Local Ollama (CPU-based) |
| **Total per company** | 10-30 seconds | Sequential execution |
| **Tokens used per company** | ~500-1000 | Llama 3.1 context window: 8k |

---

## Customization Options

### Search Results Count

```python
# In tools/search.py
MAX_SEARCH_RESULTS = 3  # Increase for more thorough search
```

### Scraping Content Limit

```python
# In researcher.py
full_page_content = page.inner_text("body")[:4000]  # Adjust char limit
```

### Playwright Timeout

```python
# In researcher.py
page.goto(url, timeout=30000, wait_until="domcontentloaded")
# Increase timeout for slow websites
```

### LLM Model Selection

```python
# In config/settings.py
RESEARCH_MODEL = "llama3.1:latest"
# Alternative: "mistral:latest", "neural-chat:latest"
```

---

## Debugging & Troubleshooting

### No Search Results
**Problem**: "Search results empty"
**Solution**: 
- Check internet connection
- Verify company name spelling
- Try different role query keywords

### Playwright Timeout
**Problem**: "page.goto timeout (30000ms exceeded)"
**Solution**:
- Increase timeout value
- Check network stability
- Some websites may block Playwright (add delays)

### Invalid JSON from LLM
**Problem**: "JSON parse error in LLM response"
**Solution**:
- Agent falls back to raw text
- Inspect LLM prompt for clarity
- May need longer page content

### Job ID Not Found
**Problem**: "job_id: N/A"
**Solution**:
- Career page may not display Job ID publicly
- Check for alternative identifiers (Reference Code, Req ID)
- Use job_url as reference instead

---

## Integration Points

The Research Agent receives state from the **Supervisor** and passes state to the **Personalizer Agent**:

```mermaid
graph LR
    A["Supervisor<br/>StateGraph"] -->|Initialize| B["Researcher<br/>Node"]
    B -->|Process| C["Research<br/>Logic"]
    C -->|Update State| D["Add research fields"]
    D -->|Return| E["Supervisor"]
    E -->|Next node| F["Personalizer<br/>Agent"]
    
    style B fill:#f3e5f5
    style F fill:#f3e5f5
```

---

## Next Steps

Once research is complete, the state (including `job_description`, `job_id`, `job_url`) is passed to the **[Personalizer Agent](personalizer-agent.md)** which drafts the tailored email.

