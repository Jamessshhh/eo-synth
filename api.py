from dotenv import load_dotenv
load_dotenv() # Load environment variables (like GROQ_API_KEY) before anything else

import traceback # Imported to reveal hidden errors in the terminal
from fastapi import FastAPI, HTTPException
from fastapi.middleware.cors import CORSMiddleware
from pydantic import BaseModel
from src.graph import create_multi_agent_graph

app = FastAPI(title="GeoAI Agent API")

# Configure CORS to safely handle all local and Docker origins
app.add_middleware(
    CORSMiddleware,
    allow_origins=["*"], 
    allow_credentials=True,
    allow_methods=["*"], 
    allow_headers=["*"],
)

# Initialize the LangGraph multi-agent pipeline
graph = create_multi_agent_graph()

class ResearchRequest(BaseModel):
    query: str

class ResearchResponse(BaseModel):
    report: str
    bbox: list[float]

@app.post("/api/research", response_model=ResearchResponse)
async def run_research(request: ResearchRequest):
    try:
        # Execute the LangGraph pipeline
        result_state = graph.invoke({"user_query": request.query})
        
        # Return the report and bounding box to the Next.js frontend
        return ResearchResponse(
            report=result_state["final_report"],
            bbox=result_state.get("bbox", [])
        )
    except Exception as e:
        # Print the exact Python traceback to the terminal for debugging
        traceback.print_exc()  
        raise HTTPException(status_code=500, detail=str(e))