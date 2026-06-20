# Panacea Concierge

Panacea Concierge is a secure, personal health clinical trial matching and drug safety AI assistant built for the **AI Agents: Intensive Vibe Coding Capstone Project**.

It fits within the **Concierge Agents** track, providing safe, useful personal assistants for health challenges while ensuring patient data privacy.

---

## Applied Key Concepts

1. **Multi-Agent System (ADK Pattern)**: Orchestrated via four specialized agents:
   - `TriageAgent`: Analyzes patient queries to identify condition and target drug terms (using Gemini Flash).
   - `ClinicalTrialsAgent`: Queries ClinicalTrials.gov API to search for matching active trials.
   - `OpenFDAAgent`: Queries openFDA database to count side effects and compile drug safety profiles.
   - `OrchestratorAgent`: Manages query routing, ensuring privacy guards are run at the query boundaries.
2. **Model Context Protocol (MCP) Server**: A custom MCP server written using `fastmcp` (`mcp_server.py`) that registers the agent tools for any MCP-compliant LLM client.
3. **Security Features**:
   - **Local Encrypted Vault**: Patient profile files on disk are fully encrypted using AES-GCM 256-bit encryption based on a user-provided passphrase.
   - **PII Scrubbing**: All outgoing text sent to external APIs is processed through a strict PII Filter that redacts names, emails, phone numbers, and SSNs.

---

## Folder Structure

```text
panacea-concierge/
│
├── requirements.txt            # Python dependencies (Flask, Cryptography, FastMCP, GenAI)
├── run.bat                     # Single-click launcher
├── README.md                   # Project documentation
│
├── app/
│   ├── backend/
│   │   ├── security.py         # AES-GCM encryption & PII scrubber
│   │   ├── agents.py           # Multi-agent system logic
│   │   ├── mcp_server.py       # Custom FastMCP server
│   │   └── server.py           # Web API & static file Flask server
│   │
│   └── frontend/
│       ├── index.html          # Glassmorphic user dashboard
│       ├── styles.css          # Premium neon/blur stylesheet
│       └── app.js              # Vault state & Orchestrator client logic
│
└── tests/
    ├── test_security.py        # Pytest for encryption/scrubbing
    └── test_agents.py          # Pytest for agent orchestration
```

---

## Setup & Running Instructions

### 1. Prerequisites
Ensure you have `uv` installed and on your PATH.

### 2. Configure Environment (Optional)
Create a `.env` file in the project directory if you want to use the Gemini LLM for triage (if absent, the agent falls back to a rule-based triage heuristic):
```env
GEMINI_API_KEY=your-api-key-here
```

### 3. Install Dependencies & Launch
Run the `run.bat` file. This script will install all required libraries and start the Flask web server:
```bash
run.bat
```
After launching, navigate to `http://127.0.0.1:5000` in your web browser.

---

## Verification & Testing

To run the automated test suite, execute:
```bash
pytest
```
This runs the unit tests verifying PII scrubbing, AES-GCM encryption, and mock-based multi-agent orchestration.
"# panacea-concierge" 
