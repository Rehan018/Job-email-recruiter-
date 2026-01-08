from langchain_ollama import ChatOllama
from src.state import AgentState
from src.tools.search import search_company_careers, search_recruiter_email
from config.settings import RESEARCH_MODEL, OLLAMA_BASE_URL, PLAYWRIGHT_TIMEOUT
import json
import re

llm = ChatOllama(model=RESEARCH_MODEL, base_url=OLLAMA_BASE_URL)

def researcher_node(state: AgentState) -> AgentState:
    print(f"--- RESEARCHING: {state['company_name']} ---")
    
    company = state['company_name']
    role = state['job_role_query']
    
    # 1. Search for Job (Get snippets + URLs)
    search_results_json = search_company_careers(company, role)
    
    # 2. Deep Research: Visit the top URL to get Job ID
    # Use playwright to visit headers-heavy sites (like Career pages)
    full_page_content = ""
    target_url = "N/A"
    
    try:
        import json
        results = json.loads(search_results_json)
        if results and isinstance(results, list) and len(results) > 0:
            top_result = results[0]
            target_url = top_result.get('href', 'N/A')
            
            if target_url != "N/A":
                print(f"   -> Visiting: {target_url}...")
                from playwright.sync_api import sync_playwright
                with sync_playwright() as p:
                    browser = p.chromium.launch(headless=True)
                    page = browser.new_page()
                    try:
                        page.goto(target_url, timeout=PLAYWRIGHT_TIMEOUT, wait_until="domcontentloaded")
                        full_page_content = page.inner_text("body")[:4000] # Cap at 4k chars to fit context
                    except Exception as e:
                        print(f"   -> Scraping failed: {e}")
                        full_page_content = "" # Fallback to snippets
                    browser.close()
    except Exception as e:
        print(f"   -> Parsing search results failed: {e}")
    
    combined_content = f"Search Snippets:\n{search_results_json}\n\nTop Page Content ({target_url}):\n{full_page_content}"

    # 3. Extract Logic
    prompt = f"""
    You are a refined job researcher.
    Your goal is to find a specific open role for a "{role}" (or similar) at "{company}".
    
    Here is the available information (Snippets + Top Career Page text):
    {combined_content}
    
    INSTRUCTIONS:
    1. Analyze the context.
    2. Does this look like a legitimate job opening?
    3. Determine the Specific Job ID (look for "Req ID", "Job ID", "Reference Code").
    4. Determine the specific Apply URL (use the visited URL if valid).
    
    Return valid JSON:
    {{
        "job_summary": "...",
        "job_id": "...",  # e.g. "12345" or "N/A"
        "job_url": "...",  # e.g. https://...
        "job_title": "..."
    }}
    """
    
    try:
        response = llm.invoke(prompt)
        content = response.content
        
        # Parse JSON from LLM
        json_match = re.search(r'\{.*\}', content, re.DOTALL)
        if json_match:
            try:
                data = json.loads(json_match.group(0))
            except:
                data = {"job_summary": content, "job_id": "N/A", "job_url": "N/A"}
        else:
            data = {"job_summary": content, "job_id": "N/A", "job_url": "N/A"}
            
        research_summary = data.get('job_summary', content)
        job_id = data.get('job_id', 'N/A')
        job_url = data.get('job_url', 'N/A')
        
    except Exception as e:
        print(f"Research Error: {e}")
        return {**state, "error": str(e), "status": "failed_research"}

    return {
        **state,
        "job_description": research_summary,
        "job_id": job_id,
        "job_url": job_url,
        "research_data": {"search_raw": search_results_json},
        "status": "drafting"
    }
