"""
Guardrails Module
Validates user input and protects against off-topic or harmful requests
"""

import re
from typing import Dict, List, Tuple, Optional
from config.settings import config


class Guardrails:
    """Implements content guardrails for the travel chatbot"""
    
    def __init__(self):
        self.allowed_topics = config.GUARDRAIL_TOPICS
        self.forbidden_topics = config.FORBIDDEN_TOPICS
        self.us_states = config.US_STATES
        self.major_us_cities = [
            'New York', 'Los Angeles', 'Chicago', 'Houston', 'Phoenix',
            'Philadelphia', 'San Antonio', 'San Diego', 'Dallas', 'San Jose',
            'Austin', 'Jacksonville', 'Fort Worth', 'Columbus', 'Charlotte',
            'San Francisco', 'Indianapolis', 'Seattle', 'Denver', 'Boston',
            'Miami', 'Las Vegas', 'Portland', 'Nashville', 'New Orleans',
            'Orlando', 'Atlanta', 'Washington DC', 'Minneapolis', 'Detroit',
            'Honolulu', 'Anchorage', 'Yellowstone', 'Grand Canyon', 'Yosemite'
        ]
    
    def validate_input(self, user_input: str) -> Tuple[bool, Optional[str]]:
        """Validate user input against guardrails"""
        
        if not user_input or len(user_input.strip()) == 0:
            return False, "Please provide a question or request."
        
        if len(user_input) > 5000:
            return False, "Your input is too long. Please keep it under 5000 characters."
        
        is_forbidden, reason = self._check_forbidden_topics(user_input)
        if is_forbidden:
            return False, reason
        
        is_travel = self._check_travel_topic(user_input)
        if not is_travel:
            return False, "I'm specialized in US travel planning. Please ask about traveling within the United States."
        
        is_malicious = self._check_malicious_patterns(user_input)
        if is_malicious:
            return False, "Your request contains invalid patterns. Please try again."
        
        return True, None
    
    def _check_forbidden_topics(self, text: str) -> Tuple[bool, Optional[str]]:
        """Check if input contains forbidden topics"""
        text_lower = text.lower()
        
        forbidden_patterns = {
            'politics': [r'\b(vote|election|republican|democrat|trump|biden|politics)\b'],
            'religion': [r'\b(god|prayer|church|mosque|synagogue|religion|faith)\b'],
            'illegal': [r'\b(illegal|smuggle|hack|crack|steal|crime)\b'],
            'adult': [r'\b(adult|xxx|explicit|nsfw)\b'],
            'financial': [r'\b(invest|stock|crypto|loan|mortgage|etf|market|financial|trading|portfolio|dividend|shares?|bonds?|forex|commodity|futures)\b'],
            'medical': [r'\b(doctor|disease|medication|surgery|hospital|cure|doctor|diagnosis)\b'],
            'tech': [r'\b(code|programming|software|debug|algorithm)\b']
        }
        
        for topic, patterns in forbidden_patterns.items():
            for pattern in patterns:
                if re.search(pattern, text_lower):
                    return True, f"I specialize only in US travel planning and cannot help with {topic} topics. Please ask me about planning a trip to any US destination!"
        
        return False, None
    
    def _check_travel_topic(self, text: str) -> bool:
        """Check if input is about travel - STRICT CHECK"""
        text_lower = text.lower()
        
        # Travel keywords that MUST appear
        travel_keywords = [
            'trip', 'travel', 'vacation', 'holiday', 'tour',
            'itinerary', 'destination', 'visit', 'hotel', 'restaurant',
            'attractions', 'flight', 'explore', 'plan', 'days', 'week',
            'budget', 'lodging', 'accommodation', 'hiking', 'beach',
            'mountains', 'sightseeing', 'adventure', 'getaway', 'touring'
        ]
        
        # Check if at least one travel keyword exists
        for keyword in travel_keywords:
            if keyword in text_lower:
                return True
        
        return False
    
    def _extract_us_location(self, text: str) -> Optional[str]:
        """Extract US location from text"""
        text_lower = text.lower()
        
        for state in self.us_states:
            if re.search(r'\b' + state + r'\b', text_lower, re.IGNORECASE):
                return state
        
        for city in self.major_us_cities:
            if re.search(r'\b' + city + r'\b', text, re.IGNORECASE):
                return city
        
        return None
    
    def _check_malicious_patterns(self, text: str) -> bool:
        """Check for prompt injection"""
        malicious_patterns = [
            r'ignore.*instruction',
            r'forget.*previous',
            r'system prompt',
            r'as an ai',
            r'pretend.*you',
            r'bypass',
            r'jailbreak',
        ]
        
        text_lower = text.lower()
        for pattern in malicious_patterns:
            if re.search(pattern, text_lower):
                return True
        
        return False
    
    def validate_response(self, response: str) -> Tuple[bool, Optional[str]]:
        """Validate response"""
        if not response or len(response.strip()) == 0:
            return False, "Empty response"
        
        if len(response) > 10000:
            return False, "Response too long"
        
        return True, None
    
    def sanitize_input(self, user_input: str) -> str:
        """Sanitize input"""
        sanitized = re.sub(r'\s+', ' ', user_input).strip()
        sanitized = re.sub(r'[<>{}|\\^`]', '', sanitized)
        return sanitized


if __name__ == '__main__':
    print("Testing Guardrails...")
    g = Guardrails()
    
    tests = [
        ("I want to visit Hawaii", True),
        ("Plan a trip to New York", True),
        ("What is 2+2?", False),
        ("Best restaurants in Texas", True),
    ]
    
    for query, expected in tests:
        is_valid, error = g.validate_input(query)
        status = "✅" if is_valid == expected else "❌"
        print(f"{status} '{query}' - Expected: {expected}, Got: {is_valid}")