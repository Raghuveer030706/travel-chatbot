"""
Application Configuration
Centralized settings for the travel chatbot
"""

import os
from dotenv import load_dotenv

# Load environment variables from .env file
load_dotenv()


class Config:
    """Base configuration"""
    
    # AWS Configuration
    AWS_REGION = os.getenv('AWS_REGION', 'us-east-1')
    AWS_PROFILE = os.getenv('AWS_PROFILE', 'default')
    
    # Bedrock Configuration
    BEDROCK_MODEL_ID = os.getenv('BEDROCK_MODEL_ID', 'anthropic.claude-3-5-sonnet-20241022-v2:0')
    BEDROCK_TEMPERATURE = float(os.getenv('BEDROCK_TEMPERATURE', '0.7'))
    BEDROCK_MAX_TOKENS = int(os.getenv('BEDROCK_MAX_TOKENS', '2048'))
    
    # DynamoDB Configuration
    DYNAMODB_TABLE_NAME = os.getenv('DYNAMODB_TABLE_NAME', 'travel-chatbot-sessions')
    
    # API Configuration
    API_KEY_HEADER = os.getenv('API_KEY_HEADER', 'X-API-Key')
    ENABLE_GUARDRAILS = os.getenv('ENABLE_GUARDRAILS', 'true').lower() == 'true'
    
    # External APIs
    OPENWEATHER_API_KEY = os.getenv('OPENWEATHER_API_KEY', '')
    GOOGLE_PLACES_API_KEY = os.getenv('GOOGLE_PLACES_API_KEY', '')
    
    # Development
    DEBUG = os.getenv('DEBUG', 'false').lower() == 'true'
    LOG_LEVEL = os.getenv('LOG_LEVEL', 'INFO')
    
    # Application Constants
    MAX_SESSIONS_TO_RETRIEVE = 3
    US_STATES = [
        'AL', 'AK', 'AZ', 'AR', 'CA', 'CO', 'CT', 'DE', 'FL', 'GA',
        'HI', 'ID', 'IL', 'IN', 'IA', 'KS', 'KY', 'LA', 'ME', 'MD',
        'MA', 'MI', 'MN', 'MS', 'MO', 'MT', 'NE', 'NV', 'NH', 'NJ',
        'NM', 'NY', 'NC', 'ND', 'OH', 'OK', 'OR', 'PA', 'RI', 'SC',
        'SD', 'TN', 'TX', 'UT', 'VT', 'VA', 'WA', 'WV', 'WI', 'WY'
    ]
    
    # US Bounding Box (includes Alaska and Hawaii)
    US_BOUNDING_BOX = {
        'north': 71.5,      # Northern Alaska
        'south': 18.9,      # Southern Hawaii (Oahu is ~21°N)
        'east': -66.9,      # Eastern Maine
        'west': -172.5      # Western Alaska
    }
    
    # Guardrails Configuration
    GUARDRAIL_TOPICS = [
        'US travel',
        'travel planning',
        'itinerary',
        'destinations',
        'attractions',
        'hotels',
        'restaurants',
        'activities'
    ]
    
    FORBIDDEN_TOPICS = [
        'politics',
        'religion',
        'illegal activities',
        'adult content',
        'personal financial advice',
        'medical advice',
        'legal advice'
    ]


class DevelopmentConfig(Config):
    """Development configuration"""
    DEBUG = True
    LOG_LEVEL = 'DEBUG'


class ProductionConfig(Config):
    """Production configuration"""
    DEBUG = False
    LOG_LEVEL = 'INFO'


# Determine which config to use
ENV = os.getenv('ENV', 'development')
config = DevelopmentConfig() if ENV == 'development' else ProductionConfig()