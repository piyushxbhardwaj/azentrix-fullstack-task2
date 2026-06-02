import os
import argparse
import logging
from datetime import datetime
from dotenv import load_dotenv
from graph.workflow import create_workflow_graph

# Setup logging
logging.basicConfig(level=logging.INFO, format="%(asctime)s - %(name)s - %(levelname)s - %(message)s")
logger = logging.getLogger(__name__)

# Load environment variables
load_dotenv()

def run_workflow(topic: str, api_key: str = None) -> str:
    """
    Runs the multi-agent research assistant workflow for a given topic.
    Prints live status progress to the console.
    """
    # 1. Initialize the compiled graph
    graph = create_workflow_graph()
    
    # 2. Get API key from env if not provided
    key = api_key or os.environ.get("GEMINI_API_KEY") or os.environ.get("GOOGLE_API_KEY")
    if not key:
        print("\n❌ Error: Gemini API key is missing.")
        print("Please set GEMINI_API_KEY in your .env file or run with --api-key <key>\n")
        return ""
    
    # Initialize state
    initial_state = {
        "topic": topic,
        "api_key": key,
        "sections": [],
        "search_results": [],
        "summary": "",
        "final_report": ""
    }
    
    print("\n[Start] Starting ResearchFlow AI Multi-Agent Workflow...")
    print(f"Topic: '{topic}'\n")
    
    final_state = None
    
    # Stream the graph execution to show live progress
    for event in graph.stream(initial_state):
        for node_name, state_update in event.items():
            if node_name == "planner":
                print("[Planner] Completed! Subtasks identified:")
                for i, sec in enumerate(state_update.get("sections", []), 1):
                    print(f"   {i}. {sec}")
                print("\n[Search] Running...")
            elif node_name == "search":
                print("[Search] Completed! Supporting findings retrieved.")
                print("\n[Summarizer] Running...")
            elif node_name == "summarizer":
                print("[Summarizer] Completed! Synthesized key information.")
                print("\n[Report Writer] Running...")
            elif node_name == "report_writer":
                print("[Report Writer] Completed! Final report compiled.")
                final_state = state_update
    
    print("\n[Complete] Workflow Complete!")
    
    # If final_state is not populated (e.g. streaming finished but state is aggregated)
    # let's just invoke the graph to get the final state or pull from the last event
    # Actually, graph.stream yields updates. To get the final compiled state cleanly, 
    # we can run graph.invoke or collect updates. In LangGraph, graph.invoke is easiest:
    if not final_state or not final_state.get("final_report"):
        print("Finalizing report details...")
        final_state = graph.invoke(initial_state)
        
    return final_state.get("final_report", "")

def save_report(topic: str, content: str, filename: str = None) -> str:
    """
    Saves the generated report to the examples directory.
    """
    if not content:
        return ""
    
    # Ensure examples directory exists
    os.makedirs("examples", exist_ok=True)
    
    if not filename:
        # Create safe filename from timestamp and topic
        timestamp = datetime.now().strftime("%Y-%m-%d_%H%M%S")
        safe_topic = "".join([c if c.isalnum() else "_" for c in topic.lower()])[:30]
        filename = f"generated_report_{safe_topic}_{timestamp}.md"
        
    filepath = os.path.join("examples", filename)
    
    with open(filepath, "w", encoding="utf-8") as f:
        f.write(content)
        
    print(f"[Saved] Report saved successfully to: {filepath}")
    return filepath

def main():
    parser = argparse.ArgumentParser(description="ResearchFlow AI - Multi-Agent Research Assistant")
    parser.add_argument("topic", type=str, nargs="?", help="The topic you want to research.")
    parser.add_argument("--api-key", type=str, help="Gemini API Key.")
    parser.add_argument("--out", type=str, help="Custom filename to save the report.")
    
    args = parser.parse_args()
    
    topic = args.topic
    if not topic:
        topic = input("Enter research topic: ").strip()
        if not topic:
            print("Topic cannot be empty.")
            return
            
    api_key = args.api_key
    
    try:
        report_content = run_workflow(topic, api_key)
        if report_content:
            save_report(topic, report_content, args.out)
    except Exception as e:
        print(f"\n[Error] Execution failed: {e}")

if __name__ == "__main__":
    main()
