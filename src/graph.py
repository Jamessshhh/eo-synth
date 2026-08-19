import json
from datetime import datetime
from pydantic import BaseModel, Field
from langchain_core.messages import SystemMessage, HumanMessage
from langchain_groq import ChatGroq
from langgraph.graph import StateGraph, START, END
from geopy.geocoders import Nominatim

from src.state import ResearchState
from src.tools.stac_search import check_satellite_data
from src.tools.openalex import search_literature

# Initialize LLM
llm = ChatGroq(temperature=0, model_name="openai/gpt-oss-120b")

# --- HELPER FUNCTIONS ---
def get_bounding_box(location_name: str) -> list[float]:
    """Geocodes a location name into a STAC-compatible bounding box [min_lon, min_lat, max_lon, max_lat]."""
    try:
        geolocator = Nominatim(user_agent="geoai_research_agent")
        location = geolocator.geocode(location_name)
        if location and location.raw.get('boundingbox'):
            bbox = location.raw['boundingbox']
            # Nominatim format: ['lat_min', 'lat_max', 'lon_min', 'lon_max']
            # STAC format: [min_lon, min_lat, max_lon, max_lat]
            return [float(bbox[2]), float(bbox[0]), float(bbox[3]), float(bbox[1])]
    except Exception as e:
        print(f"Geocoding failed for {location_name}: {e}")
    # Fallback bounding box (Kathmandu Valley)
    return [85.28, 27.65, 85.38, 27.75]

# --- PYDANTIC SCHEMAS ---
class ResearchPlan(BaseModel):
    research_topic: str = Field(description="The core scientific topic (e.g., Urban Heat Island, Vegetation Dynamics)")
    research_type: str = Field(description="Historical, Current YTD, or Forecast")
    target_location: str = Field(description="City or region name")
    start_date: str = Field(description="YYYY-MM-DD")
    end_date: str = Field(description="YYYY-MM-DD. Capped at current date for observational records.")
    date_interpretation: str = Field(description="Explanation of date handling (e.g., 'Full calendar year', 'Year-to-date')")
    target_variables: list[str] = Field(description="Target physical variables (e.g., LST, NDVI, NDBI)")
    required_observables: list[str] = Field(description="Observable domains (e.g., Thermal Infrared, Optical Surface Reflectance)")
    optical_required: bool = Field(description="True if optical data (Sentinel-2 / Landsat OLI) is required")
    thermal_required: bool = Field(description="True if thermal data (Landsat TIRS / MODIS) is required")

# --- GRAPH NODES ---
def planner_node(state: ResearchState) -> ResearchState:
    current_date = datetime.now().strftime("%Y-%m-%d")
    current_year = datetime.now().year
    
    prompt = f"""
    You are a Senior GeoAI Research Planner. Analyze the user request and generate research parameters.
    Current System Date: {current_date}
    
    SCIENTIFIC SCOPING RULES:
    1. If the requested year is > {current_year}, classify research_type as 'Forecast' and cap observational STAC queries.
    2. If the requested year is == {current_year}, classify research_type as 'Current YTD' and cap end_date at {current_date}.
    3. If the query targets UHI or LST, thermal_required MUST be TRUE. Optical data can be complementary.
    4. Optical indices (NDVI, NDBI, NDWI) require optical_required to be TRUE.
    
    User Query: {state['user_query']}
    """
    structured_llm = llm.with_structured_output(ResearchPlan)
    plan = structured_llm.invoke([HumanMessage(content=prompt)])
    
    plan_dict = plan if isinstance(plan, dict) else plan.model_dump()
    target_loc = plan_dict.get("target_location", state.get("user_query", ""))
    calculated_bbox = get_bounding_box(target_loc)
    
    return {
        "research_topic": plan_dict.get("research_topic", "GeoAI Scoping"),
        "research_type": plan_dict.get("research_type", "Historical"),
        "target_location": target_loc,
        "bbox": calculated_bbox,
        "start_date": plan_dict.get("start_date", f"{current_year}-01-01"),
        "end_date": plan_dict.get("end_date", current_date),
        "date_interpretation": plan_dict.get("date_interpretation", "Observational scope"),
        "target_variables": plan_dict.get("target_variables", []),
        "required_observables": plan_dict.get("required_observables", []),
        "optical_required": plan_dict.get("optical_required", True),
        "thermal_required": plan_dict.get("thermal_required", False)
    }

def literature_node(state: ResearchState) -> ResearchState:
    try:
        start_year = int(state["start_date"][:4]) - 5 
    except (ValueError, TypeError, KeyError):
        start_year = 2019
        
    query_text = f"{state.get('research_topic', '')} {state.get('target_location', '')}"
    results = search_literature(query_text, start_year)
    return {"literature_results": results}

def optical_eo_node(state: ResearchState) -> ResearchState:
    if not state.get("optical_required"):
        return {"optical_data": {"status": "NOT_REQUESTED"}}
    result = check_satellite_data(state["bbox"], state["start_date"], state["end_date"], "COPERNICUS/S2_SR_HARMONIZED")
    return {"optical_data": result}

def thermal_eo_node(state: ResearchState) -> ResearchState:
    if not state.get("thermal_required"):
        return {"thermal_data": {"status": "NOT_REQUESTED"}}
    result = check_satellite_data(state["bbox"], state["start_date"], state["end_date"], "landsat-c2l2-st")
    return {"thermal_data": result}

def evidence_validator_node(state: ResearchState) -> ResearchState:
    prompt = f"""
    You are an Evidence Validator for remote sensing research protocols.
    
    Topic: {state.get('research_topic')}
    Optical Verification: {json.dumps(state.get('optical_data', {}))}
    Thermal Verification: {json.dumps(state.get('thermal_data', {}))}
    
    SCIENTIFIC VALIDATION RULES:
    1. If thermal data is unavailable/error, direct LST or SUHI temperature quantification is INVALID.
    2. Optical surface reflectance and spectral indices (NDVI, NDBI, NDWI) are contextual proxies, NOT kinetic temperatures.
    3. FORBIDDEN: Generating synthetic temperature regression equations or fabricating regression beta weights.
    4. If thermal data is missing, the study MUST be framed strictly as biophysical/land-cover characterization.
    
    Output a JSON object: {{"is_lst_valid": bool, "limitations": ["..."]}}
    """
    response = llm.invoke([SystemMessage(content=prompt)])
    try:
        validation = json.loads(response.content)
    except Exception:
        validation = {"is_lst_valid": False, "limitations": ["Evidence validation parsing failed; falling back to conservative mode."]}
        
    return {"evidence_validation": validation}

def synthesizer_node(state: ResearchState) -> ResearchState:
    prompt = f"""
    You are the Principal GeoAI Research Scientist. Synthesize a comprehensive, scientifically rigorous GeoAI Research Scoping Dossier.
    
    Target Study: {state.get('research_topic')} in {state.get('target_location')} ({state.get('date_interpretation')})
    Optical Evidence: {json.dumps(state.get('optical_data', {}))}
    Thermal Evidence: {json.dumps(state.get('thermal_data', {}))}
    Evidence Limitations: {json.dumps(state.get('evidence_validation', {}).get('limitations', []))}
    Verified Literature: {json.dumps(state.get('literature_results', []))}
    
    MANDATORY SCIENTIFIC GUARDRAILS:
    1. ZERO HALLUCINATIONS: Do not fabricate temperature numbers, SUHI magnitudes, scene counts, or paper DOIs.
    2. PROXY PROHIBITION: NEVER construct synthetic temperature equations from optical indices (e.g., do not write SUHI = beta1*NDBI - beta2*NDVI). Treat optical indices solely as biophysical land-cover variables.
    3. SUHI FORMULATION: Define Surface Urban Heat Island strictly through Land Surface Temperature (LST) differentials:
       SUHI Intensity = Mean Urban LST - Mean Reference (Rural) LST.
    4. MASKING METHODOLOGY: Document the urban/rural delineation strategy using an authoritative land-cover dataset (e.g., ESA WorldCover class 50 or Dynamic World built-up class).
    5. GEE CODE SPECIFICATIONS: Provide executable, clean Google Earth Engine JavaScript:
       - S2: `COPERNICUS/S2_SR_HARMONIZED` with cloud probability filtering (`COPERNICUS/S2_CLOUD_PROBABILITY`).
       - Landsat LST: `LANDSAT/LC08/C02/T1_L2` (or LC09) with Band 10 surface temperature scaling: `(ST_B10 * 0.00341802) + 149.0 - 273.15` for Celsius.
    
    Structure the final report in Markdown with the following exact headings:
    # GeoAI Research Scoping Dossier
    ## 1. Research Question & Intent
    ## 2. Temporal Scope
    ## 3. Required Earth Observation Variables
    ## 4. EO Data Availability
    ## 5. Methodology (Including urban/rural masking strategy)
    ## 6. Literature Review (Only verified citations)
    ## 7. Google Earth Engine Workflow (Executable JS)
    ## 8. Evidence & Scientific Limitations
    """
    response = llm.invoke([HumanMessage(content=prompt)])
    return {"final_report": response.content}

# --- COMPILE GRAPH ---
def create_multi_agent_graph():
    builder = StateGraph(ResearchState)
    
    builder.add_node("planner", planner_node)
    builder.add_node("literature_agent", literature_node)
    builder.add_node("optical_agent", optical_eo_node)
    builder.add_node("thermal_agent", thermal_eo_node)
    builder.add_node("evidence_validator", evidence_validator_node)
    builder.add_node("synthesizer", synthesizer_node)
    
    builder.add_edge(START, "planner")
    builder.add_edge("planner", "literature_agent")
    builder.add_edge("literature_agent", "optical_agent")
    builder.add_edge("optical_agent", "thermal_agent")
    builder.add_edge("thermal_agent", "evidence_validator")
    builder.add_edge("evidence_validator", "synthesizer")
    builder.add_edge("synthesizer", END)
    
    return builder.compile()