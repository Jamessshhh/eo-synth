import requests
from typing import List, Dict, Any

def search_literature(query: str, start_year: int) -> List[Dict[str, Any]]:
    """
    Queries OpenAlex API for academic papers.
    Returns strictly verified metadata.
    """
    url = f"https://api.openalex.org/works?search={query}&filter=from_publication_date:{start_year}-01-01&per-page=5"
    
    try:
        response = requests.get(url, timeout=10)
        response.raise_for_status()
        data = response.json()
        
        results = []
        for work in data.get("results", []):
            results.append({
                "title": work.get("title", "Unknown Title"),
                "authors": [auth["author"]["display_name"] for auth in work.get("authorships", [])][:3],
                "year": work.get("publication_year", "Unknown"),
                "doi": work.get("doi", "Not available in retrieved metadata"),
                "relevance": "PENDING_CLASSIFICATION" # To be classified by LLM
            })
            
        return results if results else [{"status": "UNAVAILABLE", "message": "No relevant literature found."}]
        
    except Exception as e:
        return [{"status": "ERROR", "message": f"Literature API failed: {str(e)}"}]