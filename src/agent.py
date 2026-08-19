from langchain_groq import ChatGroq
from langgraph.prebuilt import create_react_agent
from src.tools.lit_search import search_literature
from src.tools.stac_search import check_satellite_data

def create_research_agent():
    # 1. Initialize the Groq model
    llm = ChatGroq(
        model="llama-3.3-70b-versatile",
        temperature=0
    )
    
    # 2. Both tools MUST be in this list
    tools = [search_literature, check_satellite_data]
    
    # 3. Create the LangGraph ReAct agent
    agent = create_react_agent(llm, tools)
    
    return agent