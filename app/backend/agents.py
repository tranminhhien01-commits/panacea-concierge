import os
import sys
import subprocess
import json
from google import genai
from google.genai import types
from security import scrub_pii

# Directory constants
CT_DIR = r"C:\Users\Hien\.gemini\config\plugins\science\skills\clinical_trials_database"
FDA_DIR = r"C:\Users\Hien\.gemini\config\plugins\science\skills\openfda_database"

def get_gemini_client():
    api_key = os.environ.get("GEMINI_API_KEY")
    if not api_key:
        return None
    try:
        return genai.Client(api_key=api_key)
    except Exception:
        return None

def run_cli_script(script_dir: str, script_name: str, args: list[str]) -> dict:
    """Executes a science skill CLI script via uv run and returns the parsed JSON output."""
    temp_dir = r"C:\Users\Hien\.gemini\antigravity-ide\scratch\panacea-concierge\temp"
    os.makedirs(temp_dir, exist_ok=True)
    out_file = os.path.join(temp_dir, f"{script_name}_out.json")
    
    # Ensure any output file parameters in incoming args are overridden or correctly mapped
    # The scripts need an absolute path to save, we append it.
    uv_path = r"C:\Users\Hien\.local\bin\uv.exe"
    if not os.path.exists(uv_path):
        uv_path = "uv"
    cmd = [uv_path, "run", f"scripts/{script_name}.py"] + args + ["--output", out_file]
    
    try:
        # Run the command with uv in the respective skill directory
        res = subprocess.run(cmd, cwd=script_dir, capture_output=True, text=True)
        if res.returncode != 0:
            return {"status": "error", "message": res.stderr}
            
        if os.path.exists(out_file):
            with open(out_file, 'r', encoding='utf-8') as f:
                return json.load(f)
            # Remove temp file
            os.remove(out_file)
        return {"status": "error", "message": "Output file not found."}
    except Exception as e:
        return {"status": "error", "message": str(e)}

class TriageAgent:
    def triage_patient_query(self, query: str) -> dict:
        """Parses patient queries (scrubbed) and extracts standardized search terms."""
        # Clean query first just in case
        scrubbed = scrub_pii(query)
        
        client = get_gemini_client()
        if client:
            try:
                prompt = f"""
                You are a medical triage assistant. Analyze the patient query and extract search parameters for ClinicalTrials.gov and openFDA.
                Patient query: "{scrubbed}"
                
                Respond ONLY with a JSON object in this format:
                {{
                    "conditions": ["list of condition/disease keywords"],
                    "interventions": ["list of treatment/drug keywords"],
                    "age_group": "CHILD" or "ADULT" or "OLDER_ADULT" or null,
                    "gender": "MALE" or "FEMALE" or "ALL" or null,
                    "summary": "a short medical summary of the patient case"
                }}
                """
                response = client.models.generate_content(
                    model='gemini-2.5-flash',
                    contents=prompt,
                    config=types.GenerateContentConfig(
                        response_mime_type="application/json"
                    )
                )
                return json.loads(response.text)
            except Exception as e:
                # Fallback to standard rule-based parsing below if Gemini fails
                pass
                
        # Simple heuristic fallback (rule-based matching)
        conditions = []
        interventions = []
        lower = scrubbed.lower()
        if "cancer" in lower:
            conditions.append("cancer")
        if "pancreatic" in lower:
            conditions.append("pancreatic cancer")
        if "diabetes" in lower:
            conditions.append("diabetes")
        if "aspirin" in lower:
            interventions.append("aspirin")
        if "metformin" in lower:
            interventions.append("metformin")
        
        return {
            "conditions": conditions if conditions else ["general health"],
            "interventions": interventions,
            "age_group": "ADULT",
            "gender": "ALL",
            "summary": scrubbed
        }

class ClinicalTrialsAgent:
    def search_trials(self, condition: str, age_group: str = None, limit: int = 5) -> dict:
        args = ["search", "--condition", condition, "--status", "RECRUITING", "--limit", str(limit), "--fields", "NCTId,BriefTitle,OverallStatus,Phase,BriefSummary,EligibilityCriteria"]
        if age_group:
            args += ["--age-group", age_group]
        return run_cli_script(CT_DIR, "clinical_trials_api", args)

    def get_eligibility(self, nct_id: str) -> dict:
        return run_cli_script(CT_DIR, "clinical_trials_api", ["get-eligibility", nct_id])

class OpenFDAAgent:
    def get_drug_events(self, drug_name: str, limit: int = 5) -> dict:
        search_q = f"patient.drug.medicinalproduct:{drug_name}"
        args = ["search", "--category", "drug", "--endpoint", "event", "--search", search_q, "--limit", str(limit)]
        return run_cli_script(FDA_DIR, "openfda_query", args)
        
    def count_side_effects(self, drug_name: str, limit: int = 10) -> dict:
        search_q = f"patient.drug.medicinalproduct:{drug_name}"
        args = ["count", "--category", "drug", "--endpoint", "event", "--search", search_q, "--count_field", "patient.reaction.reactionmeddrapt.exact", "--summary", str(limit)]
        return run_cli_script(FDA_DIR, "openfda_query", args)

class OrchestratorAgent:
    def __init__(self):
        self.triage = TriageAgent()
        self.ct = ClinicalTrialsAgent()
        self.fda = OpenFDAAgent()
        
    def process_query(self, user_query: str) -> dict:
        # 1. Scrub PII at boundary
        scrubbed = scrub_pii(user_query)
        
        # 2. Triage terms
        triage_res = self.triage.triage_patient_query(scrubbed)
        
        # 3. Match clinical trials
        trials_list = []
        for cond in triage_res.get("conditions", []):
            res = self.ct.search_trials(cond, triage_res.get("age_group"), limit=5)
            if "studies" in res:
                trials_list.extend(res["studies"])
                
        # 4. Search drug safety / side effects if drugs are listed
        safety_list = {}
        for drug in triage_res.get("interventions", []):
            res = self.fda.count_side_effects(drug, limit=10)
            if "results" in res:
                safety_list[drug] = res["results"]
                
        return {
            "patient_summary": triage_res.get("summary"),
            "extracted_conditions": triage_res.get("conditions"),
            "extracted_drugs": triage_res.get("interventions"),
            "matched_trials": trials_list,
            "drug_safety": safety_list,
            "pii_applied": True
        }
