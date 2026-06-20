import os
import sys
import json
from flask import Flask, request, jsonify, send_from_directory

# Add current folder to path to resolve local imports
sys.path.append(os.path.dirname(os.path.abspath(__file__)))

from agents import OrchestratorAgent
from security import encrypt_data, decrypt_data

app = Flask(__name__)

FRONTEND_DIR = os.path.abspath(os.path.join(os.path.dirname(__file__), "..", "frontend"))
DATA_DIR = os.path.abspath(os.path.join(os.path.dirname(__file__), "..", "..", "data"))
os.makedirs(DATA_DIR, exist_ok=True)

orchestrator = OrchestratorAgent()

@app.route('/')
def index():
    return send_from_directory(FRONTEND_DIR, 'index.html')

@app.route('/<path:path>')
def static_files(path):
    return send_from_directory(FRONTEND_DIR, path)

@app.route('/api/process', methods=['POST'])
def process():
    data = request.get_json() or {}
    query = data.get('query', '')
    if not query:
        return jsonify({"status": "error", "message": "Query is required"}), 400
    try:
        result = orchestrator.process_query(query)
        return jsonify({"status": "success", "data": result})
    except Exception as e:
        return jsonify({"status": "error", "message": str(e)}), 500

@app.route('/api/save_profile', methods=['POST'])
def save_profile():
    data = request.get_json() or {}
    profile_data = data.get('profile', {})
    passphrase = data.get('passphrase', '')
    
    if not passphrase:
        return jsonify({"status": "error", "message": "Passphrase is required to encrypt profile"}), 400
        
    try:
        serialized = json.dumps(profile_data)
        encrypted = encrypt_data(serialized, passphrase)
        
        profile_path = os.path.join(DATA_DIR, "profile.enc")
        with open(profile_path, "w", encoding="utf-8") as f:
            f.write(encrypted)
            
        return jsonify({"status": "success", "message": "Profile encrypted and saved successfully"})
    except Exception as e:
        return jsonify({"status": "error", "message": str(e)}), 500

@app.route('/api/load_profile', methods=['POST'])
def load_profile():
    data = request.get_json() or {}
    passphrase = data.get('passphrase', '')
    
    if not passphrase:
        return jsonify({"status": "error", "message": "Passphrase is required to decrypt profile"}), 400
        
    profile_path = os.path.join(DATA_DIR, "profile.enc")
    if not os.path.exists(profile_path):
        return jsonify({"status": "not_found", "message": "No profile file exists"}), 404
        
    try:
        with open(profile_path, "r", encoding="utf-8") as f:
            encrypted = f.read().strip()
            
        decrypted = decrypt_data(encrypted, passphrase)
        profile_data = json.loads(decrypted)
        return jsonify({"status": "success", "profile": profile_data})
    except Exception as e:
        return jsonify({"status": "error", "message": "Decryption failed. Please check your passphrase."}), 400

if __name__ == '__main__':
    # Start web server
    app.run(host='127.0.0.1', port=5000, debug=True)
