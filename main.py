import os
import re
from dotenv import load_dotenv
from src.graph import create_multi_agent_graph

def extract_and_save_bibtex(text: str, output_path: str = "data/outputs/references.bib"):
    """Extracts BibTeX code blocks and saves them directly to references.bib."""
    bibtex_matches = re.findall(r"```bibtex(.*?)```", text, re.DOTALL)
    if bibtex_matches:
        combined_bib = "\n\n".join([match.strip() for match in bibtex_matches])
        with open(output_path, "w", encoding="utf-8") as f:
            f.write(combined_bib)
        print(f"✓ BibTeX references extracted and saved to: {output_path}")
    else:
        print("Note: No BibTeX blocks detected to extract.")

def main():
    load_dotenv()
    if not os.getenv("GROQ_API_KEY"):
        print("Error: Please add your GROQ_API_KEY to the .env file.")
        return

    print("=" * 60)
    print("🚀 Multi-Agent GeoAI Research System (LangGraph)")
    print("=" * 60)
    
    # Prompt the user for input in the terminal
    user_query = input("\nEnter your research query:\n> ")
    if not user_query.strip():
        user_query = (
            "Investigate Urban Heat Island (UHI) trends in Kathmandu Valley from 2015 to 2025. "
            "Evaluate Sentinel-2 data availability between 2015-01-01 and 2025-12-31."
        )

    print("\nExecuting Multi-Agent DAG Workflow...\n")
    graph = create_multi_agent_graph()
    
    result_state = graph.invoke({"user_query": user_query})
    
    output_path = "data/outputs/research_scoping_dossier.md"
    with open(output_path, "w", encoding="utf-8") as f:
        f.write(result_state["final_report"])
        
    print(f"\n✓ Research Dossier generated at: {output_path}")
    extract_and_save_bibtex(result_state["final_report"])

if __name__ == "__main__":
    main()