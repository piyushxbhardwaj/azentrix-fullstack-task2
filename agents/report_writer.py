import json
import logging
from typing import Dict, Any, List
from pydantic import BaseModel, Field
import google.generativeai as genai
from utils.gemini_client import get_gemini_model

logger = logging.getLogger(__name__)

class ReportWriterOutput(BaseModel):
    final_report: str = Field(description="The finalized professional research report in Markdown format.")

def run_report_writer(topic: str, summary: str, search_results: List[Dict[str, str]], api_key: str = None) -> Dict[str, str]:
    """
    Takes the topic, summary, and original search findings, and writes a professional markdown report.
    """
    logger.info(f"Running Report Writer Agent for topic: {topic}")
    
    # Format the detailed section findings to help the report writer add concrete details
    detailed_findings = []
    for res in search_results:
        detailed_findings.append(f"Section: {res.get('section')}\nFindings:\n{res.get('findings')}\n")
    details_block = "\n".join(detailed_findings)
    
    prompt = f"""
    You are an expert Report Writer. Your task is to produce a comprehensive, professional, and beautifully structured research report.
    
    Research Topic: "{topic}"
    
    Summary Overview:
    {summary}
    
    Detailed Section Findings:
    {details_block}
    
    Instructions for Writing the Report:
    1. Structure the report professionally with:
       - A compelling main title (#)
       - An Executive Summary section
       - Detailed sections for each sub-topic/sub-task researched
       - A Conclusion / Future Outlook section
       - A References/Sources section (listing URLs and titles found in the findings)
    2. Format using Markdown (with headings, bold text, bullet points, and tables where appropriate).
    3. Ensure the tone is objective, professional, and academic/analytical.
    4. Integrate specific details, facts, figures, and sources from the inputs. Do not make up facts.
    
    Provide the output strictly conforming to the requested JSON schema.
    """
    
    try:
        model = get_gemini_model("gemini-2.0-flash", api_key)
        response = model.generate_content(
            prompt,
            generation_config=genai.GenerationConfig(
                response_mime_type="application/json",
                response_schema=ReportWriterOutput,
                temperature=0.3
            )
        )
        
        result_json = json.loads(response.text)
        logger.info("Successfully generated final report.")
        return result_json
        
    except Exception as e:
        logger.error(f"Error in Report Writer Agent: {e}")
        # Robust fallback
        logger.info("Using fallback report writer output...")
        
        fallback_report = f"""# Research Report: {topic}

## Executive Summary
This report summarizes research on the topic of {topic}.

## Detailed Findings
"""
        for res in search_results:
            fallback_report += f"### {res.get('section')}\n{res.get('findings')}\n\n"
            
        fallback_report += f"""## Conclusion
Research findings suggest significant developments and future challenges in relation to {topic}.

## Summary of Reference Findings
{summary}
"""
        return {"final_report": fallback_report}
