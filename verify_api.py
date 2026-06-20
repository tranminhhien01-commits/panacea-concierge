import requests
import json

BASE_URL = "http://127.0.0.1:5000"

def test_api():
    print("1. Testing Save Profile API (Encryption)...")
    profile = {
        "name": "Alice Smith",
        "age": "35",
        "gender": "FEMALE",
        "conditions": "pancreatic cancer",
        "drugs": "aspirin"
    }
    res = requests.post(
        f"{BASE_URL}/api/save_profile",
        json={"profile": profile, "passphrase": "testpass123"}
    )
    print("Status Code:", res.status_code)
    print("Response:", res.json())
    print("-" * 50)

    print("2. Testing Load Profile API (Decryption)...")
    res = requests.post(
        f"{BASE_URL}/api/load_profile",
        json={"passphrase": "testpass123"}
    )
    print("Status Code:", res.status_code)
    print("Response:", res.json())
    print("-" * 50)

    print("3. Testing Process Query API (PII scrubbing, multi-agent matching)...")
    res = requests.post(
        f"{BASE_URL}/api/process",
        json={"query": "Alice Smith, email alice@smith.com, diagnosed with pancreatic cancer and takes aspirin"}
    )
    print("Status Code:", res.status_code)
    data = res.json()
    print("Patient Summary (scrubbed):", data.get("data", {}).get("patient_summary"))
    print("Extracted Conditions:", data.get("data", {}).get("extracted_conditions"))
    print("Extracted Drugs:", data.get("data", {}).get("extracted_drugs"))
    print("Matched Trials Count:", len(data.get("data", {}).get("matched_trials", [])))
    print("Drug Safety reactions count:", len(data.get("data", {}).get("drug_safety", {}).get("aspirin", [])))
    print("-" * 50)

if __name__ == "__main__":
    test_api()
