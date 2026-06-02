import logging
from typing import List, Dict, Any, TypedDict
from langgraph.graph import StateGraph, START, END

from agents.planner import run_planner
from agents.search import research_section
from agents.summarizer import run_summarizer
from agents.report_writer import run_report_writer

logger = logging.getLogger(__name__)

class AgentState(TypedDict):
    topic: str
    api_key: str
    sections: List[str]
    search_results: List[Dict[str, str]]
    summary: str
    final_report: str

def planner_node(state: AgentState) -> Dict[str, Any]:
    """
    Executes the Planner Agent to break down the topic.
    """
    logger.info("Executing Planner Node")
    topic = state.get("topic")
    api_key = state.get("api_key")
    
    plan = run_planner(topic, api_key=api_key)
    
    return {
        "sections": plan.get("research_sections", [])
    }

def search_node(state: AgentState) -> Dict[str, Any]:
    """
    Executes the Search Agent to research each section.
    """
    logger.info("Executing Search Node")
    sections = state.get("sections", [])
    api_key = state.get("api_key")
    
    results = []
    for section in sections:
        res = research_section(section, api_key=api_key)
        results.append(res)
        
    return {
        "search_results": results
    }

def summarizer_node(state: AgentState) -> Dict[str, Any]:
    """
    Executes the Summarizer Agent to aggregate search findings.
    """
    logger.info("Executing Summarizer Node")
    search_results = state.get("search_results", [])
    api_key = state.get("api_key")
    
    summary_data = run_summarizer(search_results, api_key=api_key)
    
    return {
        "summary": summary_data.get("summary", "")
    }

def report_writer_node(state: AgentState) -> Dict[str, Any]:
    """
    Executes the Report Writer Agent to produce the final document.
    """
    logger.info("Executing Report Writer Node")
    topic = state.get("topic")
    summary = state.get("summary", "")
    search_results = state.get("search_results", [])
    api_key = state.get("api_key")
    
    report_data = run_report_writer(topic, summary, search_results, api_key=api_key)
    
    return {
        "final_report": report_data.get("final_report", "")
    }

def create_workflow_graph():
    """
    Creates and compiles the LangGraph StateGraph workflow.
    """
    # Initialize the graph
    workflow = StateGraph(AgentState)
    
    # Add nodes
    workflow.add_node("planner", planner_node)
    workflow.add_node("search", search_node)
    workflow.add_node("summarizer", summarizer_node)
    workflow.add_node("report_writer", report_writer_node)
    
    # Define execution edges
    workflow.add_edge(START, "planner")
    workflow.add_edge("planner", "search")
    workflow.add_edge("search", "summarizer")
    workflow.add_edge("summarizer", "report_writer")
    workflow.add_edge("report_writer", END)
    
    # Compile the graph
    compiled_graph = workflow.compile()
    logger.info("Successfully compiled LangGraph workflow graph.")
    return compiled_graph
