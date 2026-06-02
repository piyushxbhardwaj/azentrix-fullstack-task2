import json
import logging
from typing import List, Dict, Any
from pydantic import BaseModel, Field
import google.generativeai as genai
from utils.gemini_client import get_gemini_model

logger = logging.getLogger(__name__)

class SummarizerOutput(BaseModel):
    summary: str = Field(description="A clean, concise, non-repetitive summary aggregating all research findings.")

def run_summarizer(search_results: List[Dict[str, str]], api_key: str = None) -> Dict[str, str]:
    """
    Takes findings from all sections, removes duplication, and creates a consolidated summary.
    """
    logger.info("Running Summarizer Agent on search findings")
    
    # Format the findings for the model
    formatted_findings = []
    for i, res in enumerate(search_results, 1):
        formatted_findings.append(
            f"Section [{i}]: {res.get('section')}\n"
            f"Findings:\n{res.get('findings')}\n"
            f"{'='*50}"
        )
    findings_block = "\n".join(formatted_findings)
    
    prompt = f"""
    You are an expert Summarizer Agent.
    Your role is to clean up, consolidate, and summarize the research findings from multiple sections.
    
    Here are the raw section findings:
    {findings_block}
    
    Instructions:
    - Remove duplicate facts and repetitive statements.
    - Resolve any conflicting information.
    - Create a structured, cohesive summary that provides an overview of the key insights.
    - Keep it concise but detailed enough to retain key metrics, names, and sources.
    
    Provide the output strictly conforming to the requested JSON schema.
    """
    
    try:
        model = get_gemini_model("gemini-2.0-flash", api_key)
        response = model.generate_content(
            prompt,
            generation_config=genai.GenerationConfig(
                response_mime_type="application/json",
                response_schema=SummarizerOutput,
                temperature=0.3
            )
        )
        
        result_json = json.loads(response.text)
        logger.info("Successfully summarized findings.")
        return result_json
        
    except Exception as e:
        logger.error(f"Error in Summarizer Agent: {e}")
        # Fallback summary generation
        logger.info("Using fallback summarizer output...")
        
        fallback_summary = "### Research Summary\n\n"
        for res in search_results:
            fallback_summary += f"#### {res.get('section')}\n{res.get('findings')}\n\n"
            
        return {"summary": fallback_summary}
