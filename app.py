from flask import Flask, request, jsonify, send_from_directory
from flask_cors import CORS
import requests
import os

app = Flask(__name__, static_folder='static')
CORS(app)

ANTHROPIC_API_KEY = os.environ.get('ANTHROPIC_API_KEY', '')

@app.route('/')
def index():
    return send_from_directory('static', 'index.html')

@app.route('/api/chat', methods=['POST'])
def chat():
    if not ANTHROPIC_API_KEY:
        return jsonify({'error': 'API key not configured'}), 500

    data = request.get_json()
    system = data.get('system', '')
    messages = data.get('messages', [])

    response = requests.post(
        'https://api.anthropic.com/v1/messages',
        headers={
            'x-api-key': ANTHROPIC_API_KEY,
            'anthropic-version': '2023-06-01',
            'content-type': 'application/json'
        },
        json={
            'model': 'claude-sonnet-4-6',
            'max_tokens': 1000,
            'system': system,
            'messages': messages
        },
        timeout=30
    )

    if not response.ok:
        return jsonify({'error': f'Anthropic error {response.status_code}'}), 502

    result = response.json()
    text = ''.join(b['text'] for b in result.get('content', []) if b.get('type') == 'text')
    return jsonify({'text': text})

if __name__ == '__main__':
    port = int(os.environ.get('PORT', 5000))
    app.run(host='0.0.0.0', port=port)
