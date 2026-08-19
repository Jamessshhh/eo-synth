from typing import TypedDict, List, Dict, Any, Optional

class ResearchState(TypedDict, total=False):
    # 1. User Input
    user_query: str
    
    # 2. Planner Outputs
    research_topic: str
    research_type: str
    target_location: str
    bbox: List[float]
    start_date: str
    end_date: str
    date_interpretation: str
    
    target_variables: List[str]
    required_observables: List[str]
    optical_required: bool
    thermal_required: bool
    
    # 3. Evidence Gathering
    optical_data: Dict[str, Any]
    thermal_data: Dict[str, Any]
    
    literature_search_terms: str
    literature_results: List[Dict[str, Any]]
    literature_analysis: str
    
    # 4. Validation & Synthesis
    evidence_validation: Dict[str, Any]
    final_report: str