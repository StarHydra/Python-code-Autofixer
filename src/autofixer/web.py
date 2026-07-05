import os
import sys
from flask import Flask, render_template, request, jsonify
from dotenv import load_dotenv
from autofixer.analyzer import analyze_and_fix_code

# Get absolute path to templates and static directories
base_dir = os.path.dirname(os.path.abspath(__file__))
template_dir = os.path.join(base_dir, 'templates')
static_dir = os.path.join(base_dir, 'static')

app = Flask(__name__, template_folder=template_dir, static_folder=static_dir)
app.config['MAX_CONTENT_LENGTH'] = 1 * 1024 * 1024  # 1 MB request size limit

# Load api key
load_dotenv()
api_key = os.getenv("GEMINI_API_KEY")
if not api_key:
    possible_dotenv_paths = [
        ".env",
        "../.env",
        "../../.env",
        os.path.expanduser("~/.gemini/antigravity/project_root/.env"),
    ]
    for path in possible_dotenv_paths:
        if os.path.exists(path):
            load_dotenv(path)
            api_key = os.getenv("GEMINI_API_KEY")
            if api_key:
                break

@app.route('/')
def index():
    return render_template('index.html')

@app.route('/api/analyze', methods=['POST'])
def analyze():
    if not api_key:
        return jsonify({"error": "GEMINI_API_KEY not found in environment or .env file"}), 500
        
    data = request.get_json(silent=True) or {}
    code = data.get('code', '')
    model = data.get('model', 'gemini-2.5-flash')
    
    if not code.strip():
        return jsonify({"error": "No code provided"}), 400
        
    try:
        result = analyze_and_fix_code(code, api_key, model)
        return jsonify(result)
    except Exception as e:
        return jsonify({"error": str(e)}), 500

def start_server(port=5000):
    debug_mode = os.getenv("FLASK_DEBUG", "false").lower() == "true"
    print(f"Starting server on http://localhost:{port}")
    app.run(host='127.0.0.1', port=port, debug=debug_mode)

if __name__ == '__main__':
    start_server()