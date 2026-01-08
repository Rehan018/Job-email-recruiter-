from ddgs import DDGS
import json

def search_company_careers(company: str, role: str) -> str:
    """Searches for company career page and specific role."""
    query = f"{company} careers {role} job description"
    print(f"Searching for: {query}")
    
    results = []
    try:
        ddgs = DDGS()
        # text() returns list of dicts {title, href, body}
        ddgs_gen = ddgs.text(query, max_results=3)
        for r in ddgs_gen:
            results.append(r)
    except Exception as e:
        print(f"Search error: {e}")
        return json.dumps([])
        
    return json.dumps(results, indent=2)

def search_recruiter_email(company: str) -> str:
    """Searches for potential public recruiter emails."""
    query = f"{company} talent acquisition recruiter email"
    print(f"Searching for: {query}")
    
    results = []
    try:
        ddgs = DDGS()
        ddgs_gen = ddgs.text(query, max_results=2)
        for r in ddgs_gen:
            results.append(r)
    except Exception as e:
        print(f"Search error: {e}")
        return json.dumps([])

    return json.dumps(results, indent=2)
