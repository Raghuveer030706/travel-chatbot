"""
Test External API Keys
"""

import os
import requests
from dotenv import load_dotenv

# Load environment variables
load_dotenv()

OPENWEATHER_API_KEY = os.getenv('OPENWEATHER_API_KEY')
GOOGLE_PLACES_API_KEY = os.getenv('GOOGLE_PLACES_API_KEY')

print("=" * 60)
print("TESTING EXTERNAL API KEYS")
print("=" * 60)

# Test 1: OpenWeather API
print("\n1. Testing OpenWeather API...")
print("-" * 60)

if not OPENWEATHER_API_KEY or OPENWEATHER_API_KEY == 'your_key_here':
    print("❌ OpenWeather API Key not configured")
else:
    try:
        # Test with New York (US)
        url = f"https://api.openweathermap.org/data/2.5/weather?q=New%20York&appid={OPENWEATHER_API_KEY}&units=metric"
        response = requests.get(url, timeout=5)
        
        if response.status_code == 200:
            data = response.json()
            print(f"✅ OpenWeather API Key is VALID")
            print(f"   Location: {data['name']}, {data['sys']['country']}")
            print(f"   Temperature: {data['main']['temp']}°C")
            print(f"   Description: {data['weather'][0]['description']}")
        else:
            print(f"❌ OpenWeather API Error: {response.status_code}")
            print(f"   Response: {response.text}")
    except Exception as e:
        print(f"❌ OpenWeather API Error: {str(e)}")

# Test 2: Google Places API
print("\n2. Testing Google Places API...")
print("-" * 60)

if not GOOGLE_PLACES_API_KEY or GOOGLE_PLACES_API_KEY == 'GOOGLE_PLACES_API_KEY':
    print("❌ Google Places API Key not configured")
else:
    try:
        # Test with NYC coordinates
        url = f"https://maps.googleapis.com/maps/api/place/nearbysearch/json?location=40.7128,-74.0060&radius=500&type=restaurant&key={GOOGLE_PLACES_API_KEY}"
        response = requests.get(url, timeout=5)
        
        if response.status_code == 200:
            data = response.json()
            status = data.get('status')
            
            if status == 'OK':
                print(f"✅ Google Places API Key is VALID")
                print(f"   Found {len(data['results'])} restaurants nearby")
                if data['results']:
                    first_place = data['results'][0]
                    print(f"   Example: {first_place['name']}")
                    print(f"   Rating: {first_place.get('rating', 'N/A')}")
            elif status == 'ZERO_RESULTS':
                print(f"✅ Google Places API Key is VALID (but no results in this area)")
            else:
                print(f"⚠️  Google Places API Status: {status}")
                print(f"   Message: {data.get('error_message', 'N/A')}")
        else:
            print(f"❌ Google Places API Error: {response.status_code}")
            print(f"   Response: {response.text}")
    except Exception as e:
        print(f"❌ Google Places API Error: {str(e)}")

# Test 3: AWS Credentials
print("\n3. Testing AWS Credentials...")
print("-" * 60)

try:
    import boto3
    sts = boto3.client('sts')
    identity = sts.get_caller_identity()
    
    print(f"✅ AWS Credentials are VALID")
    print(f"   Account: {identity['Account']}")
    print(f"   User ARN: {identity['Arn']}")
except Exception as e:
    print(f"❌ AWS Credentials Error: {str(e)}")

print("\n" + "=" * 60)
print("API KEY TEST COMPLETE")
print("=" * 60)
