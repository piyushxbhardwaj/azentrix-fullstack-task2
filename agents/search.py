import json
import logging
from typing import Dict, Any, List
from pydantic import BaseModel, Field
import google.generativeai as genai
from utils.gemini_client import get_gemini_model
from utils.search_tool import search_web, format_search_results

logger = logging.getLogger(__name__)

class SearchOutput(BaseModel):
    section: str = Field(description="The research section being investigated.")
    findings: str = Field(description="Synthesized facts, statistics, and information gathered for this section.")

def research_section(section: str, api_key: str = None) -> Dict[str, str]:
    """
    Search the web for a specific section and use Gemini to synthesize the findings.
    """
    logger.info(f"Researching section: '{section}'")
    
    # 1. Execute search query (using the section title directly as query works well, 
    # but we can also clean it if needed)
    search_query = section
    raw_results = search_web(search_query, max_results=5)
    formatted_results = format_search_results(raw_results)
    
    # 2. Use Gemini to extract and synthesize findings from search results
    prompt = f"""
    You are an expert Search and Intelligence Agent.
    Your task is to analyze raw search results and extract detailed, high-quality, supporting facts for the research section: "{section}"
    
    Here are the raw search results:
    {formatted_results}
    
    Instructions:
    - Extract only factual, relevant information pertaining to "{section}".
    - Include statistics, dates, names, or key technical terms when available.
    - Reference sources where applicable (e.g., "[Title](URL)").
    - If no relevant details are in the search results, synthesize using your internal knowledge, but indicate it.
    
    Provide the output strictly conforming to the requested JSON schema.
    """
    
    try:
        model = get_gemini_model("gemini-2.0-flash", api_key)
        response = model.generate_content(
            prompt,
            generation_config=genai.GenerationConfig(
                response_mime_type="application/json",
                response_schema=SearchOutput,
                temperature=0.3
            )
        )
        
        result_json = json.loads(response.text)
        logger.info(f"Successfully synthesized findings for section: '{section}'")
        return result_json
        
    except Exception as e:
        logger.error(f"Error in Search Agent for section '{section}': {e}")
        # Robust fallback using internal knowledge
        logger.info(f"Using fallback knowledge for section '{section}'")
        
        fallback_prompt = f"""
        You are an expert Research Assistant. 
        We were unable to retrieve web search results for the section: "{section}".
        Please generate a detailed, factual set of findings for this section based on your internal knowledge.
        
        Provide the output strictly conforming to the requested JSON schema.
        """
        try:
            model = get_gemini_model("gemini-2.0-flash", api_key)
            response = model.generate_content(
                fallback_prompt,
                generation_config=genai.GenerationConfig(
                    response_mime_type="application/json",
                    response_schema=SearchOutput,
                    temperature=0.4
                )
            )
            return json.loads(response.text)
        except Exception as ex:
            logger.error(f"Ultimate fallback triggered for Search Agent: {ex}")
            return {
                "section": section,
                "findings": f"Could not retrieve search data. Base research topic subtask is: {section}."
            }
