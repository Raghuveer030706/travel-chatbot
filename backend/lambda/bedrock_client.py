"""
Bedrock Client
Handles calls to AWS Bedrock (Amazon Nova Pro) with context awareness
"""

import json
import boto3
import re
from typing import Dict, List, Optional
from config.settings import config

# Initialize Bedrock runtime
bedrock_client = boto3.client('bedrock-runtime', region_name=config.AWS_REGION)


class BedrockClient:
    """Handles AWS Bedrock API calls for Nova"""
    
    def __init__(self):
        self.model_id = config.BEDROCK_MODEL_ID
        self.temperature = config.BEDROCK_TEMPERATURE
        self.max_tokens = config.BEDROCK_MAX_TOKENS
    
    def _build_user_message(self, system_prompt: str, user_query: str) -> str:
        """
        Build user message by prepending system prompt
        (Nova doesn't support system parameter like Claude)
        
        Args:
            system_prompt: System instructions
            user_query: User's actual question
        
        Returns:
            Combined message string
        """
        return f"{system_prompt}\n\nUser Request: {user_query}"
    
    def _build_system_prompt(self, session_context: Dict = None) -> str:
        """
        Build system prompt with guardrails and context
        
        Args:
            session_context: Dict with previous session information
        
        Returns:
            System prompt string
        """
        base_prompt = """You are a friendly and knowledgeable travel planning assistant specialized in US travel itineraries.

Your role:
- Create detailed, personalized travel itineraries for US destinations
- Provide practical advice on what to do, where to eat, and where to stay
- Consider the user's budget, interests, and travel style
- Always stay focused on US travel planning

Important guidelines:
- ONLY provide travel advice for destinations in the United States
- Be specific and practical (include actual city names, activities, time estimates)
- Consider weather and seasonal factors
- Suggest a mix of popular and lesser-known attractions
- Provide budget estimates when relevant
- If asked about non-travel topics, politely redirect to travel planning

Remember: You are helpful, friendly, and focused ONLY on US travel planning."""
        
        # Add context from previous sessions if available
        if session_context and session_context.get('has_history'):
            context_section = "\n\nUser Context from Previous Sessions:\n"
            
            # Add preferences
            if session_context.get('learned_preferences'):
                prefs = session_context['learned_preferences']
                context_section += "- User Preferences:\n"
                for key, value in prefs.items():
                    context_section += f"  • {key}: {value}\n"
            
            # Add session summaries
            if session_context.get('session_summaries'):
                context_section += "\n- Previous Trips:\n"
                for i, summary in enumerate(session_context['session_summaries'][:3], 1):
                    context_section += f"  {i}. {summary}\n"
            
            context_section += "\nUse this context to personalize recommendations based on their previous preferences and travel style."
            
            return base_prompt + context_section
        
        return base_prompt
    
    def _build_messages(self, user_query: str, conversation_history: List[Dict] = None) -> List[Dict]:
        """
        Build message list for Nova (correct format)
        
        Args:
            user_query: Current user question
            conversation_history: Previous conversation turns
        
        Returns:
            List of message dicts
        """
        messages = []
        
        # Add previous conversation history if available
        if conversation_history:
            for msg in conversation_history:
                messages.append({
                    'role': msg['role'],
                    'content': [{'text': msg['content']}]
                })
        
        # Add current user query
        messages.append({
            'role': 'user',
            'content': [{'text': user_query}]
        })
        
        return messages
    
    def generate_response(
        self,
        user_query: str,
        conversation_history: List[Dict] = None,
        session_context: Dict = None
    ) -> Optional[Dict]:
        """
        Generate response from Nova via Bedrock
        
        Args:
            user_query: User's question/request
            conversation_history: Previous conversation turns
            session_context: Context from previous sessions
        
        Returns:
            Dict with response or None if error
        """
        try:
            # Build system prompt with context
            system_prompt = self._build_system_prompt(session_context)
            
            # Prepend system prompt to user query for Nova
            enhanced_query = self._build_user_message(system_prompt, user_query)
            
            # Build messages
            messages = self._build_messages(enhanced_query, conversation_history)
            
            # Prepare request for Nova (correct format)
            request_body = {
                'messages': messages,
                'inferenceConfig': {
                    'maxTokens': self.max_tokens,
                    'temperature': self.temperature
                }
            }
            
            # Call Bedrock
            print(f"🔄 Calling Bedrock with model: {self.model_id}")
            response = bedrock_client.invoke_model(
                modelId=self.model_id,
                body=json.dumps(request_body)
            )
            
            # Parse response
            response_body = json.loads(response['body'].read())
            
            # Extract the text content (Nova response format)
            content = response_body['output']['message']['content'][0]['text']
            
            print(f"✅ Response received from Bedrock")
            
            return {
                'status': 'success',
                'response': content,
                'usage': {
                    'input_tokens': response_body.get('usage', {}).get('inputTokens', 0),
                    'output_tokens': response_body.get('usage', {}).get('outputTokens', 0)
                }
            }
            
        except Exception as e:
            print(f"❌ Bedrock error: {str(e)}")
            return {
                'status': 'error',
                'error': str(e),
                'response': None
            }
    
    def generate_summary(self, conversation_history: List[Dict]) -> Optional[str]:
        """
        Generate a summary of the conversation
        
        Args:
            conversation_history: Complete conversation
        
        Returns:
            Summary string or None if error
        """
        try:
            # Build conversation text
            conversation_text = ""
            for msg in conversation_history:
                role = msg['role'].upper()
                content = msg['content']
                conversation_text += f"{role}: {content}\n\n"
            
            # Create summary request
            summary_prompt = f"""Please provide a concise 2-3 sentence summary of this travel planning conversation.
Focus on:
- What destination(s) the user is interested in
- Key preferences or travel style
- Main activities or interests

Conversation:
{conversation_text}

Summary:"""
            
            messages = [{'role': 'user', 'content': [{'text': summary_prompt}]}]
            
            request_body = {
                'messages': messages,
                'inferenceConfig': {
                    'maxTokens': 200,
                    'temperature': 0.5
                }
            }
            
            response = bedrock_client.invoke_model(
                modelId=self.model_id,
                body=json.dumps(request_body)
            )
            
            response_body = json.loads(response['body'].read())
            summary = response_body['output']['message']['content'][0]['text']
            
            return summary
            
        except Exception as e:
            print(f"❌ Summary generation error: {str(e)}")
            return None
    
    def extract_preferences(self, conversation_history: List[Dict]) -> Dict:
        """
        Extract user preferences from conversation
        
        Args:
            conversation_history: Complete conversation
        
        Returns:
            Dict with extracted preferences
        """
        try:
            # Build conversation text
            conversation_text = ""
            for msg in conversation_history:
                if msg['role'] == 'user':
                    conversation_text += msg['content'] + "\n"
            
            # Create extraction request
            extraction_prompt = f"""Extract user preferences from this conversation. Return ONLY a JSON object (no other text) with these fields:
{{"budget": "value or null", "trip_duration": "value or null", "interests": ["list", "of", "interests"], "travel_style": "value or null", "seasons": ["list", "of", "seasons"], "companion_type": "value or null"}}

Conversation:
{conversation_text}"""
            
            messages = [{'role': 'user', 'content': [{'text': extraction_prompt}]}]
            
            request_body = {
                'messages': messages,
                'inferenceConfig': {
                    'maxTokens': 300,
                    'temperature': 0.3
                }
            }
            
            response = bedrock_client.invoke_model(
                modelId=self.model_id,
                body=json.dumps(request_body)
            )
            
            response_body = json.loads(response['body'].read())
            preferences_text = response_body['output']['message']['content'][0]['text'].strip()
            
            # Try multiple approaches to extract JSON
            preferences = self._parse_preferences_json(preferences_text, conversation_text)
            
            return preferences
            
        except Exception as e:
            print(f"❌ Preference extraction error: {str(e)}")
            return {}
    
    def _parse_preferences_json(self, text: str, conversation_text: str = "") -> Dict:
        """
        Robustly parse JSON from text, handling various formats
        
        Args:
            text: Text potentially containing JSON from Nova
            conversation_text: Original conversation for fallback parsing
        
        Returns:
            Parsed preferences dict
        """
        # Approach 1: Try direct JSON parse
        try:
            return json.loads(text)
        except json.JSONDecodeError:
            pass
        
        # Approach 2: Find JSON in text (look for { ... })
        try:
            match = re.search(r'\{.*\}', text, re.DOTALL)
            if match:
                json_str = match.group(0)
                return json.loads(json_str)
        except (json.JSONDecodeError, AttributeError):
            pass
        
        # Approach 3: Manual parsing from conversation text
        try:
            parse_text = conversation_text if conversation_text else text
            preferences = {}
            
            # Budget patterns
            budget_match = re.search(r'\$[\d,]+|\b(\d+)\s*(?:thousand|hundred|k|dollars?)\b', parse_text, re.IGNORECASE)
            if budget_match:
                preferences['budget'] = budget_match.group(0).strip()
            
            # Duration patterns
            duration_match = re.search(r'(\d+)\s*(?:day|week)s?\b', parse_text, re.IGNORECASE)
            if duration_match:
                preferences['trip_duration'] = duration_match.group(0).strip()
            
            # Travel style patterns
            styles = ['luxury', 'budget', 'adventure', 'relaxed', 'fast-paced', 'cultural', 'nature', 'eco-friendly']
            for style in styles:
                if re.search(r'\b' + style + r'\b', parse_text, re.IGNORECASE):
                    preferences['travel_style'] = style
                    break
            
            # Season patterns
            seasons = []
            season_keywords = ['spring', 'summer', 'fall', 'autumn', 'winter']
            for season in season_keywords:
                if re.search(r'\b' + season + r'\b', parse_text, re.IGNORECASE):
                    seasons.append(season)
            if seasons:
                preferences['seasons'] = seasons
            
            # Companion type patterns
            companion_patterns = {
                'solo': r'\bsolo\b',
                'family': r'\bfamily\b|\bkids\b|\bchildren\b',
                'friends': r'\bfriends?\b',
                'couple': r'\bcouple\b|\bpartner\b'
            }
            for companion, pattern in companion_patterns.items():
                if re.search(pattern, parse_text, re.IGNORECASE):
                    preferences['companion_type'] = companion
                    break
            
            # Interests
            interests = []
            activity_keywords = [
                'hiking', 'beach', 'museum', 'food', 'restaurant', 'culture', 
                'architecture', 'nature', 'photography', 'shopping', 'nightlife',
                'water sports', 'skiing', 'climbing', 'sightseeing', 'art',
                'wine', 'spa', 'outdoor', 'adventure', 'historical', 'scenic'
            ]
            for activity in activity_keywords:
                if re.search(r'\b' + activity + r'\b', parse_text, re.IGNORECASE):
                    interests.append(activity)
            
            if interests:
                preferences['interests'] = interests
            
            if preferences:
                print(f"✅ Preferences parsed from conversation: {preferences}")
                return preferences
                
        except Exception as e:
            print(f"⚠️  Manual parsing encountered error: {str(e)}")
        
        # Approach 4: Return empty dict if all parsing fails
        print("⚠️  Could not extract preferences, returning empty dict")
        return {}


# Test function
if __name__ == '__main__':
    print("Testing Bedrock Client with Amazon Nova Pro...")
    print("=" * 80)
    
    client = BedrockClient()
    
    # Test 1: Simple itinerary request
    print("\n1. Testing Simple Itinerary Generation...")
    print("-" * 80)
    
    query = "I want to plan a 5-day trip to New York City. I have a budget of $2000 and I love museums and food. Can you create an itinerary?"
    
    response = client.generate_response(query)
    
    if response['status'] == 'success':
        print("✅ Response generated:")
        print(f"\nResponse:\n{response['response'][:500]}...")
        print(f"\nTokens used - Input: {response['usage']['input_tokens']}, Output: {response['usage']['output_tokens']}")
    else:
        print(f"❌ Error: {response['error']}")
    
    # Test 2: With conversation history
    print("\n2. Testing With Conversation History...")
    print("-" * 80)
    
    conversation = [
        {
            'role': 'user',
            'content': 'I want to visit Hawaii for 7 days'
        },
        {
            'role': 'assistant',
            'content': 'Hawaii is a wonderful destination! For 7 days, I recommend visiting 2 islands. Oahu for culture and beaches, and Big Island for natural wonders. What are your main interests?'
        },
        {
            'role': 'user',
            'content': 'I love hiking and local food. What would you recommend?'
        }
    ]
    
    new_query = "Can you add specific hiking trails and restaurants to the itinerary?"
    
    response = client.generate_response(new_query, conversation_history=conversation)
    
    if response['status'] == 'success':
        print("✅ Response with history generated:")
        print(f"\nResponse:\n{response['response'][:500]}...")
    else:
        print(f"❌ Error: {response['error']}")
    
    # Test 3: Generate summary
    print("\n3. Testing Summary Generation...")
    print("-" * 80)
    
    summary = client.generate_summary(conversation)
    if summary:
        print(f"✅ Summary generated:\n{summary}")
    else:
        print("❌ Summary generation failed")
    
    # Test 4: Extract preferences
    print("\n4. Testing Preference Extraction...")
    print("-" * 80)
    
    preferences = client.extract_preferences(conversation)
    if preferences:
        print(f"✅ Preferences extracted:")
        print(json.dumps(preferences, indent=2))
    else:
        print("❌ Preference extraction returned empty")
    
    print("\n" + "=" * 80)
    print("Bedrock Client test complete!")