import json
import logging
from typing import List, Dict, Any
from pydantic import BaseModel, Field
import google.generativeai as genai
from utils.gemini_client import get_gemini_model

logger = logging.getLogger(__name__)

class PlannerOutput(BaseModel):
    topic: str = Field(description="The primary topic of research.")
    research_sections: List[str] = Field(description="A list of 3 to 5 distinct subtopics or sections to research.")

def run_planner(topic: str, api_key: str = None) -> Dict[str, Any]:
    """
    Analyzes the topic and breaks it down into research sections.
    """
    logger.info(f"Running Planner Agent for topic: {topic}")
    
    prompt = f"""
    You are an expert Research Planner. 
    Your role is to understand the research topic: "{topic}" 
    and break it down into 3 to 5 logical research sections/subtasks. 
    Each section should cover a different angle of the topic (e.g., introduction/overview, technology/mechanism, key applications, challenges, future outlook).
    
    Provide the output strictly conforming to the requested JSON schema.
    """
    
    try:
        model = get_gemini_model("gemini-2.0-flash", api_key)
        response = model.generate_content(
            prompt,
            generation_config=genai.GenerationConfig(
                response_mime_type="application/json",
                response_schema=PlannerOutput,
                temperature=0.2
            )
        )
        
        result_json = json.loads(response.text)
        logger.info(f"Planner successfully broke down topic into sections: {result_json.get('research_sections')}")
        return result_json
        
    except Exception as e:
        logger.error(f"Error in Planner Agent: {e}")
        # Robust fallback: build a basic plan based on standard templates
        logger.info("Using fallback planner output...")
        return {
            "topic": topic,
            "research_sections": [
                f"Introduction and current landscape of {topic}",
                f"Key technologies and developments in {topic}",
                f"Major applications and case studies of {topic}",
                f"Challenges, limitations, and ethical concerns of {topic}",
                f"Future outlook and emerging trends for {topic}"
            ]
        }
