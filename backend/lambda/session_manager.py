"""
Session Manager
Handles DynamoDB operations for storing and retrieving user sessions
"""

import json
import boto3
from datetime import datetime, timedelta
from typing import Dict, List, Optional
from config.settings import config

# Initialize DynamoDB resource
dynamodb = boto3.resource('dynamodb', region_name=config.AWS_REGION)
table = dynamodb.Table(config.DYNAMODB_TABLE_NAME)


class SessionManager:
    """Manages user sessions in DynamoDB"""
    
    @staticmethod
    def create_session(user_id: str, conversation: List[Dict], summary: str, learned_preferences: Dict):
        """
        Create a new session in DynamoDB
        
        Args:
            user_id: Unique user identifier
            conversation: List of conversation turns [{role, content}, ...]
            summary: Auto-generated summary of the conversation
            learned_preferences: Extracted user preferences
        
        Returns:
            bool: True if successful, False otherwise
        """
        try:
            session_timestamp = datetime.utcnow().isoformat()
            ttl = int((datetime.utcnow() + timedelta(days=90)).timestamp())
            
            item = {
                'user_id': user_id,
                'session_timestamp': session_timestamp,
                'conversation_history': json.dumps(conversation),
                'session_summary': summary,
                'learned_preferences': json.dumps(learned_preferences),
                'ttl': ttl,
                'created_at': datetime.utcnow().isoformat()
            }
            
            table.put_item(Item=item)
            print(f"✅ Session created for user {user_id}")
            return True
            
        except Exception as e:
            print(f"❌ Error creating session: {str(e)}")
            return False
    
    @staticmethod
    def get_last_n_sessions(user_id: str, n: int = 3) -> List[Dict]:
        """
        Retrieve last N sessions for a user
        
        Args:
            user_id: Unique user identifier
            n: Number of sessions to retrieve (default 3)
        
        Returns:
            List of session dictionaries, newest first
        """
        try:
            response = table.query(
                KeyConditionExpression='user_id = :user_id',
                ExpressionAttributeValues={
                    ':user_id': user_id
                },
                ScanIndexForward=False,  # Newest first
                Limit=n
            )
            
            sessions = []
            for item in response.get('Items', []):
                session = {
                    'user_id': item.get('user_id'),
                    'session_timestamp': item.get('session_timestamp'),
                    'conversation_history': json.loads(item.get('conversation_history', '[]')),
                    'session_summary': item.get('session_summary'),
                    'learned_preferences': json.loads(item.get('learned_preferences', '{}'))
                }
                sessions.append(session)
            
            print(f"✅ Retrieved {len(sessions)} sessions for user {user_id}")
            return sessions
            
        except Exception as e:
            print(f"❌ Error retrieving sessions: {str(e)}")
            return []
    
    @staticmethod
    def get_session_context(user_id: str) -> Dict:
        """
        Build context from last 3 sessions for prompt injection
        
        Args:
            user_id: Unique user identifier
        
        Returns:
            Dictionary with session summaries and preferences
        """
        sessions = SessionManager.get_last_n_sessions(user_id, 3)
        
        if not sessions:
            return {
                'has_history': False,
                'session_summaries': [],
                'learned_preferences': {}
            }
        
        context = {
            'has_history': True,
            'session_count': len(sessions),
            'session_summaries': [s['session_summary'] for s in sessions],
            'learned_preferences': sessions[0]['learned_preferences']  # Most recent
        }
        
        return context
    
    @staticmethod
    def update_session(user_id: str, session_timestamp: str, updates: Dict) -> bool:
        """
        Update an existing session
        
        Args:
            user_id: Unique user identifier
            session_timestamp: Timestamp of session to update
            updates: Dictionary of fields to update
        
        Returns:
            bool: True if successful
        """
        try:
            update_expression = "SET "
            expression_values = {}
            
            for key, value in updates.items():
                if isinstance(value, (dict, list)):
                    value = json.dumps(value)
                update_expression += f"{key} = :{key}, "
                expression_values[f":{key}"] = value
            
            # Remove trailing comma and space
            update_expression = update_expression.rstrip(", ")
            
            table.update_item(
                Key={
                    'user_id': user_id,
                    'session_timestamp': session_timestamp
                },
                UpdateExpression=update_expression,
                ExpressionAttributeValues=expression_values
            )
            
            print(f"✅ Session updated for user {user_id}")
            return True
            
        except Exception as e:
            print(f"❌ Error updating session: {str(e)}")
            return False
    
    @staticmethod
    def delete_session(user_id: str, session_timestamp: str) -> bool:
        """
        Delete a specific session
        
        Args:
            user_id: Unique user identifier
            session_timestamp: Timestamp of session to delete
        
        Returns:
            bool: True if successful
        """
        try:
            table.delete_item(
                Key={
                    'user_id': user_id,
                    'session_timestamp': session_timestamp
                }
            )
            
            print(f"✅ Session deleted for user {user_id}")
            return True
            
        except Exception as e:
            print(f"❌ Error deleting session: {str(e)}")
            return False


# Test function
if __name__ == '__main__':
    print("Testing Session Manager...")
    print("=" * 60)
    
    # Create a test session
    test_user_id = 'test-user-123'
    test_conversation = [
        {'role': 'user', 'content': 'I want to visit Hawaii for 5 days'},
        {'role': 'assistant', 'content': 'Great! Hawaii is amazing. Let me create an itinerary...'}
    ]
    test_summary = 'User interested in 5-day Hawaii trip, beach activities'
    test_preferences = {
        'trip_duration': '5 days',
        'budget': 2000,
        'interests': ['beaches', 'culture', 'food'],
        'travel_style': 'relaxed'
    }
    
    print("\n1. Creating test session...")
    SessionManager.create_session(test_user_id, test_conversation, test_summary, test_preferences)
    
    print("\n2. Retrieving sessions...")
    sessions = SessionManager.get_last_n_sessions(test_user_id, 3)
    print(f"Found {len(sessions)} sessions")
    
    print("\n3. Getting session context...")
    context = SessionManager.get_session_context(test_user_id)
    print(f"Context: {json.dumps(context, indent=2)}")
    
    print("\n" + "=" * 60)
    print("Session Manager test complete!")