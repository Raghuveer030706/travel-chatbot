"""
Travel Chatbot Lambda Handler
Main entry point integrating all components
"""

import json
import os
from datetime import datetime
from typing import Dict, Any

# Import our modules
from config.settings import config
from session_manager import SessionManager
from bedrock_client import BedrockClient
from api_clients import APIClients
from guardrails import Guardrails


def authenticate_request(event: Dict) -> tuple:
    """Validate API key from request headers"""
    # DEVELOPMENT MODE: Authentication disabled
    # In production, implement proper API key validation
    return True, "Development mode - auth disabled"

def build_response(status_code: int, body: Dict) -> Dict:
    """Build API Gateway response with CORS headers"""
    return {
        'statusCode': status_code,
        'body': json.dumps(body),
        'headers': {
            'Content-Type': 'application/json',
            'Access-Control-Allow-Origin': '*',
            'Access-Control-Allow-Methods': 'GET, POST, PUT, DELETE, OPTIONS',
            'Access-Control-Allow-Headers': 'Content-Type, X-Amz-Date, Authorization, X-Api-Key'
        }
    }


def lambda_handler(event, context):
    """
    Main Lambda handler function
    
    Args:
        event: API Gateway proxy event
        context: Lambda context object
    
    Returns:
        API Gateway proxy response
    """
    
    # Handle preflight OPTIONS request for CORS
    if event.get('httpMethod') == 'OPTIONS':
        return {
            'statusCode': 200,
            'headers': {
                'Access-Control-Allow-Origin': '*',
                'Access-Control-Allow-Methods': 'GET, POST, PUT, DELETE, OPTIONS',
                'Access-Control-Allow-Headers': 'Content-Type,X-Amz-Date,Authorization,X-Api-Key,X-Amz-Security-Token'
            },
            'body': ''
        }

    try:
        print(f"📨 Incoming request: {json.dumps(event, indent=2)}")
        
        # ===== STEP 1: AUTHENTICATION =====
        is_valid, auth_message = authenticate_request(event)
        if not is_valid:
            return build_response(401, {'error': auth_message})
        
        # ===== STEP 2: PARSE REQUEST =====
        try:
            body_raw = event.get('body', '{}')
            # Handle both string and dict body
            if isinstance(body_raw, str):
                body = json.loads(body_raw)
            else:
                body = body_raw if isinstance(body_raw, dict) else {}
        except (json.JSONDecodeError, TypeError) as e:
            print(f"❌ Body parsing error: {str(e)}")
            return build_response(400, {'error': f'Invalid request body: {str(e)}'})
        
        user_query = body.get('query', '').strip()
        user_id = body.get('user_id', 'default-user')
        use_context = body.get('use_context', True)
        
        print(f"👤 User: {user_id}, Query: {user_query[:50]}...")
        
        if not user_query:
            return build_response(400, {'error': 'Missing "query" field'})
        
        # ===== STEP 3: GUARDRAILS VALIDATION =====
        print("🛡️  Running guardrails validation...")
        guardrails = Guardrails()
        is_safe, error_msg = guardrails.validate_input(user_query)
        
        if not is_safe:
            print(f"⚠️  Request blocked by guardrails: {error_msg}")
            return build_response(400, {
                'error': error_msg,
                'status': 'blocked_by_guardrails'
            })
        
        # Sanitize input
        user_query = guardrails.sanitize_input(user_query)
        print(f"✅ Input passed guardrails validation")
        
        # ===== STEP 4: LOAD SESSION CONTEXT =====
        print("📂 Loading previous sessions...")
        session_manager = SessionManager()
        session_context = {}
        conversation_history = []
        
        if use_context:
            session_context = session_manager.get_session_context(user_id)
            print(f"📊 Session context: {session_context.get('session_count', 0)} previous sessions found")
        
        # ===== STEP 5: FETCH REAL-TIME DATA (OPTIONAL) =====
        # This is optional - we could enrich context with real data
        # For now, we'll skip this in the handler to keep it simple
        # In production, you might call api_clients here
        
        # ===== STEP 6: GENERATE RESPONSE =====
        print("🤖 Generating response with Bedrock...")
        bedrock_client = BedrockClient()
        
        response = bedrock_client.generate_response(
            user_query=user_query,
            conversation_history=conversation_history,
            session_context=session_context if session_context.get('has_history') else None
        )
        
        if response['status'] != 'success':
            print(f"❌ Bedrock error: {response['error']}")
            return build_response(500, {
                'error': 'Failed to generate response',
                'details': response['error']
            })
        
        generated_response = response['response']
        tokens_used = response.get('usage', {})
        
        print(f"✅ Response generated - Tokens: {tokens_used}")
        
        # ===== STEP 7: VALIDATE RESPONSE =====
        print("✓ Validating response...")
        is_valid_response, validation_error = guardrails.validate_response(generated_response)
        if not is_valid_response:
            print(f"⚠️  Response validation warning: {validation_error}")
            # Log but don't fail - response might still be useful
        
        # ===== STEP 8: SAVE SESSION =====
        print("💾 Saving session to DynamoDB...")
        
        # Build conversation for storage
        new_conversation = conversation_history.copy()
        new_conversation.append({'role': 'user', 'content': user_query})
        new_conversation.append({'role': 'assistant', 'content': generated_response})
        
        # Generate summary
        session_summary = bedrock_client.generate_summary(new_conversation)
        if not session_summary:
            session_summary = f"User asked about {user_query[:50]}... and received travel advice."
        
        # Extract preferences
        learned_preferences = bedrock_client.extract_preferences(new_conversation)
        
        # Save session
        session_saved = session_manager.create_session(
            user_id=user_id,
            conversation=new_conversation,
            summary=session_summary,
            learned_preferences=learned_preferences
        )
        
        if session_saved:
            print("✅ Session saved to DynamoDB")
        else:
            print("⚠️  Failed to save session (continuing anyway)")
        
        # ===== STEP 9: BUILD RESPONSE =====
        print("📤 Building response...")
        
        final_response = {
            'status': 'success',
            'user_id': user_id,
            'user_query': user_query,
            'response': generated_response,
            'tokens_used': tokens_used,
            'session_saved': session_saved,
            'timestamp': datetime.utcnow().isoformat(),
            'metadata': {
                'session_context_available': session_context.get('has_history', False),
                'previous_sessions': session_context.get('session_count', 0),
                'learned_preferences': learned_preferences if learned_preferences else None
            }
        }
        
        return build_response(200, final_response)
    
    except Exception as e:
        print(f"❌ Unexpected error: {str(e)}")
        import traceback
        traceback.print_exc()
        
        return build_response(500, {
            'status': 'error',
            'error': f'Internal server error: {str(e)}'
        })


# For local testing
if __name__ == '__main__':
    test_event = {
        'body': json.dumps({
            'query': 'I want to visit New York for 5 days with a budget of $2000. I love museums and food.',
            'user_id': 'test-user-123',
            'use_context': True
        }),
        'headers': {
            'X-API-Key': 'test-key-123'
        }
    }
    
    test_context = type('Context', (), {
        'function_name': 'travel-chatbot-lambda',
        'memory_limit_in_mb': 256
    })()
    
    print("=" * 80)
    print("Testing Complete Lambda Handler")
    print("=" * 80)
    
    result = lambda_handler(test_event, test_context)
    
    print("\n" + "=" * 80)
    print("Response:")
    print("=" * 80)
    print(json.dumps(json.loads(result['body']), indent=2))