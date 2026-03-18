from flask import Flask, render_template, request, jsonify
from shopping_agent import run_shopping_agent
import uuid

app = Flask(__name__)

# Store sessions (in production, use Redis or database)
app_sessions = {}


@app.route('/')
def home():
    response = render_template('index.html')
    return response, 200, {
        'Cache-Control': 'no-cache, no-store, must-revalidate',
        'Pragma': 'no-cache',
        'Expires': '0'
    }


@app.route('/api/chat', methods=['POST'])
def chat():
    data = request.json
    message = data.get('message', '')
    session_id = data.get('session_id')

    if not message:
        return jsonify({'error': 'No message provided'}), 400

    # Create new session if needed
    if not session_id:
        session_id = str(uuid.uuid4())
        app_sessions[session_id] = {'created_at': None}  # Placeholder

    try:
        result = run_shopping_agent(message, use_tools=True, session_id=session_id)
        tools = result.get('tools', []) if isinstance(result, dict) else []

        # Handle both string and dict return types
        if isinstance(result, str):
            answer = result
            tools = []
        else:
            answer = result['answer']
            tools = result['tools']

        return jsonify({
            'answer': answer,
            'tools': tools,
            'session_id': session_id
        })
    except Exception as e:
        return jsonify({'error': str(e)}), 500


@app.route('/api/clear-session', methods=['POST'])
def clear_session():
    """Clear conversation history for a session"""
    data = request.json
    session_id = data.get('session_id')

    if session_id and session_id in app_sessions:
        # Clear the session in shopping_agent
        from shopping_agent import sessions
        if session_id in sessions:
            sessions[session_id] = []
        return jsonify({'success': True})

    return jsonify({'success': False, 'error': 'Session not found'}), 404


if __name__ == '__main__':
    app.run(debug=True, host='127.0.0.1', port=5000)
