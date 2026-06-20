import sys
import os
import pytest
from unittest.mock import patch

# Add backend to path
sys.path.append(os.path.abspath(os.path.join(os.path.dirname(__file__), "..", "app", "backend")))

from agents import TriageAgent, OrchestratorAgent

def test_triage_agent_fallback():
    agent = TriageAgent()
    res = agent.triage_patient_query("I have pancreatic cancer and take aspirin")
    assert "pancreatic cancer" in res["conditions"]
    assert "aspirin" in res["interventions"]

@patch('agents.run_cli_script')
def test_orchestrator_agent(mock_run_cli):
    # Mock database CLI execution to run unit test isolated from subprocesses
    def mock_runner(script_dir, name, args):
        if "clinical_trials_api" in name:
            return {"studies": [{"protocolSection": {"identificationModule": {"nctId": "NCT12345"}}}]}
        else:
            return {"results": [{"term": "headache", "count": 10}]}
            
    mock_run_cli.side_effect = mock_runner
    
    orchestrator = OrchestratorAgent()
    res = orchestrator.process_query("Query about cancer and aspirin")
    
    assert res["pii_applied"] is True
    assert len(res["matched_trials"]) > 0
    assert "aspirin" in res["drug_safety"]
    assert res["drug_safety"]["aspirin"][0]["term"] == "headache"
