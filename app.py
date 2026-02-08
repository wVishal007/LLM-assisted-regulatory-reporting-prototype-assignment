from fastapi import FastAPI, HTTPException
from pydantic import BaseModel, ValidationError
from typing import Optional, List
import json
import re

from retriever import retrieve_rules
from llm import generate_corep
from validator import validate_output

app = FastAPI(title="COREP LLM Assistant")

class Scenario(BaseModel):
    template: str
    bank_name: Optional[str] = None
    description: Optional[str] = None

class CorepRequest(BaseModel):
    question: str
    scenario: Scenario

# ------------------ Utils ------------------

def safe_json_parse(text: str) -> dict:
    """Extract first valid JSON object from LLM output (handles fences/markdown)."""
    # Try direct parse first
    try:
        return json.loads(text)
    except json.JSONDecodeError:
        pass
    
    # Search for JSON object in text
    match = re.search(r"\{[\s\S]*\}", text)
    if not match:
        raise ValueError("No JSON object found in LLM response")
    
    try:
        return json.loads(match.group())
    except json.JSONDecodeError as e:
        raise ValueError(f"Invalid JSON in extracted content: {e}")

# ------------------ Routes ------------------

@app.get("/")
def home():
    return {"status": "COREP assistant running", "ready": True}

@app.post("/corep")
def corep_assistant(request: CorepRequest):
    # Validate template scope (prototype only supports C_01.00)
    if request.scenario.template != "C_01.00":
        raise HTTPException(
            status_code=400,
            detail=f"Prototype only supports template C_01.00 (received: {request.scenario.template})"
        )
    
    # Retrieve regulatory rules
    rules_text = retrieve_rules(request.scenario.template)
    if not rules_text.strip():
        raise HTTPException(
            status_code=500,
            detail="No regulatory rules available for template C_01.00"
        )
    
    # Generate COREP output via LLM
    try:
        llm_output = generate_corep(request.question, rules_text)
    except Exception as e:
        raise HTTPException(
            status_code=502,
            detail=f"LLM generation failed: {str(e)}"
        )
    
    # Parse LLM output
    try:
        corep_data = safe_json_parse(llm_output)
    except (json.JSONDecodeError, ValueError) as e:
        return {
            "error": f"Invalid LLM output: {str(e)}",
            "raw_output": llm_output[:500] + "..." if len(llm_output) > 500 else llm_output
        }
    
    # Validate structure
    warnings = validate_output(corep_data)
    
    # Extract unique rule references for audit log
    rules_used = []
    if "fields" in corep_data and isinstance(corep_data["fields"], list):
        rules_used = list({
            f.get("rule_reference", "N/A") 
            for f in corep_data["fields"] 
            if isinstance(f, dict) and f.get("rule_reference")
        })
    
    return {
        "corep_output": corep_data,
        "rules_used": rules_used if rules_used else ["No rule references extracted"],
        "warnings": warnings
    }