import sys
import os
import json

# Add current directory to path to resolve local imports
sys.path.append(os.path.dirname(os.path.abspath(__file__)))

from fastmcp import FastMCP
from agents import OrchestratorAgent, ClinicalTrialsAgent, OpenFDAAgent
from security import scrub_pii

mcp = FastMCP("Panacea Secure Health Concierge")
orchestrator = OrchestratorAgent()
ct_agent = ClinicalTrialsAgent()
fda_agent = OpenFDAAgent()

@mcp.tool()
def scrub_input(text: str) -> str:
    """Scrubs PII (names, emails, phone numbers, SSNs) from any text string."""
    return scrub_pii(text)

@mcp.tool()
def search_clinical_trials(condition: str, age_group: str = None, limit: int = 5) -> str:
    """Search for recruiting clinical trials for a specific condition.
    
    Args:
        condition: The disease/condition name.
        age_group: Optional age filter (CHILD, ADULT, OLDER_ADULT).
        limit: Number of trials to return.
    """
    res = ct_agent.search_trials(condition, age_group, limit)
    return json.dumps(res, indent=2)

@mcp.tool()
def search_drug_side_effects(drug_name: str, limit: int = 10) -> str:
    """Retrieve the most common adverse events/side effects for a drug.
    
    Args:
        drug_name: Standard generic or brand name of the drug.
        limit: Number of top side effects to return.
    """
    res = fda_agent.count_side_effects(drug_name, limit)
    return json.dumps(res, indent=2)

@mcp.tool()
def orchestrate_patient_query(query: str) -> str:
    """Processes a patient health query: sanitizes PII, triages conditions/drugs,
    matches active clinical trials, and gathers drug safety profiles.
    """
    res = orchestrator.process_query(query)
    return json.dumps(res, indent=2)

if __name__ == "__main__":
    mcp.run(transport="stdio")
