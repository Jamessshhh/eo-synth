import requests
from langchain_core.tools import tool

@tool
def search_literature(query: str, limit: int = 4) -> str:
    """
    Searches OpenAlex for academic papers.
    Returns rich metadata including title, authors, year, journal/venue, 
    DOI, Open Access status, citations, and reconstructed abstracts.
    """
    url = "https://api.openalex.org/works"
    params = {
        "search": query,
        "per_page": limit,
        "mailto": "geoai-researcher@example.com"
    }
    
    try:
        response = requests.get(url, params=params)
        response.raise_for_status()
        data = response.json()
        
        if "results" not in data or not data["results"]:
            return "No academic papers found for the query."
            
        results = []
        for paper in data["results"]:
            title = paper.get("title", "No title")
            year = paper.get("publication_year", "Unknown")
            
            # Authors list
            authorships = paper.get("authorships", [])
            authors = [a.get("author", {}).get("display_name", "") for a in authorships if a.get("author")]
            author_str = ", ".join(authors) if authors else "Unknown Authors"
            first_author_last = authors[0].split()[-1] if authors else "Anon"
            
            # Venue / Journal
            host_venue = paper.get("primary_location", {}).get("source", {}) or {}
            venue_name = host_venue.get("display_name", "Academic Journal/Conference")
            
            # DOI & Open Access URL
            doi = paper.get("doi", "N/A")
            oa_url = paper.get("open_access", {}).get("oa_url", "N/A")
            citations = paper.get("cited_by_count", 0)
            
            # Reconstruct abstract from inverted index
            abstract_index = paper.get("abstract_inverted_index", {})
            abstract = "No abstract available."
            if abstract_index:
                max_idx = max([max(positions) for positions in abstract_index.values()])
                words = [""] * (max_idx + 1)
                for word, positions in abstract_index.items():
                    for pos in positions:
                        words[pos] = word
                abstract = " ".join(words)
            
            # Formatted entry for the LLM
            entry = (
                f"Paper ID: {first_author_last}{year}\n"
                f"Title: {title}\n"
                f"Authors: {author_str}\n"
                f"Year: {year}\n"
                f"Venue: {venue_name}\n"
                f"Citations: {citations}\n"
                f"DOI: {doi}\n"
                f"Open Access URL: {oa_url}\n"
                f"Abstract: {abstract[:750]}...\n"
            )
            results.append(entry)
            
        return "\n---\n".join(results)
        
    except requests.exceptions.RequestException as e:
        return f"Error connecting to OpenAlex API: {e}"