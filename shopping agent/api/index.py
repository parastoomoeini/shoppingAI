import json
import uuid
from shopping_agent import run_shopping_agent

# Store sessions (in production, use Redis or database)
app_sessions = {}


def handler(request):
    """Vercel Serverless Function handler"""
    
    # Get request method and path
    method = request.method
    path = request.path
    
    # Handle CORS
    headers = {
        'Access-Control-Allow-Origin': '*',
        'Access-Control-Allow-Methods': 'GET, POST, OPTIONS',
        'Access-Control-Allow-Headers': 'Content-Type',
        'Content-Type': 'application/json'
    }
    
    # Handle preflight OPTIONS request
    if method == 'OPTIONS':
        return {
            'statusCode': 200,
            'headers': headers,
            'body': ''
        }
    
    # Handle root path
    if path == '/' or path == '':
        return {
            'statusCode': 200,
            'headers': headers,
            'body': json.dumps({
                'message': 'AI Shopping Assistant API',
                'version': '1.0.0',
                'endpoints': {
                    '/api/chat': 'POST - Chat with the shopping assistant',
                    '/api/clear-session': 'POST - Clear conversation history'
                }
            })
        }
    
    # Handle /api/chat endpoint
    if path == '/api/chat' and method == 'POST':
        try:
            body = request.get_json()
            message = body.get('message', '')
            session_id = body.get('session_id')
            
            if not message:
                return {
                    'statusCode': 400,
                    'headers': headers,
                    'body': json.dumps({'error': 'No message provided'})
                }
            
            # Create new session if needed
            if not session_id:
                session_id = str(uuid.uuid4())
                app_sessions[session_id] = {'created_at': None}
            
            # Run shopping agent
            result = run_shopping_agent(message, use_tools=True, session_id=session_id)
            
            # Handle both string and dict return types
            if isinstance(result, str):
                answer = result
                tools = []
            else:
                answer = result.get('answer', '')
                tools = result.get('tools', [])
            
            return {
                'statusCode': 200,
                'headers': headers,
                'body': json.dumps({
                    'answer': answer,
                    'tools': tools,
                    'session_id': session_id
                })
            }
        except Exception as e:
            return {
                'statusCode': 500,
                'headers': headers,
                'body': json.dumps({'error': str(e)})
            }
    
    # Handle /api/clear-session endpoint
    if path == '/api/clear-session' and method == 'POST':
        try:
            body = request.get_json()
            session_id = body.get('session_id')
            
            if session_id and session_id in app_sessions:
                # Clear session in shopping_agent
                from shopping_agent import sessions
                if session_id in sessions:
                    sessions[session_id] = []
                
                return {
                    'statusCode': 200,
                    'headers': headers,
                    'body': json.dumps({'success': True})
                }
            
            return {
                'statusCode': 404,
                'headers': headers,
                'body': json.dumps({'success': False, 'error': 'Session not found'})
            }
        except Exception as e:
            return {
                'statusCode': 500,
                'headers': headers,
                'body': json.dumps({'error': str(e)})
            }
    
    # 404 for unknown paths
    return {
        'statusCode': 404,
        'headers': headers,
        'body': json.dumps({'error': 'Not found'})
    }
