"""
External API Clients
Handles calls to OpenWeather, Google Places, Wikipedia, and RestCountries APIs
All results filtered to US only
"""

import requests
from typing import Dict, List, Optional
from config.settings import config

class OpenWeatherClient:
    """Handles OpenWeather API calls"""
    
    BASE_URL = "https://api.openweathermap.org/data/2.5"
    
    @staticmethod
    def get_weather(city: str, state: str = None) -> Optional[Dict]:
        """
        Get current weather for a US city
        
        Args:
            city: City name (e.g., 'New York')
            state: State code (optional, e.g., 'NY')
        
        Returns:
            Dict with weather data or None if error
        """
        try:
            if not config.OPENWEATHER_API_KEY or config.OPENWEATHER_API_KEY == 'your_key_here':
                print("⚠️  OpenWeather API key not configured")
                return None
            
            # Format query
            query = f"{city}, {state}, US" if state else f"{city}, US"
            
            url = f"{OpenWeatherClient.BASE_URL}/weather"
            params = {
                'q': query,
                'appid': config.OPENWEATHER_API_KEY,
                'units': 'metric'
            }
            
            response = requests.get(url, params=params, timeout=5)
            response.raise_for_status()
            
            data = response.json()
            
            # Verify it's a US location
            if data.get('sys', {}).get('country') != 'US':
                print(f"⚠️  Location {query} is not in the US")
                return None
            
            return {
                'city': data['name'],
                'state': state,
                'temperature': data['main']['temp'],
                'feels_like': data['main']['feels_like'],
                'humidity': data['main']['humidity'],
                'description': data['weather'][0]['description'],
                'wind_speed': data['wind']['speed'],
                'pressure': data['main']['pressure']
            }
            
        except requests.exceptions.Timeout:
            print("❌ OpenWeather API timeout")
            return None
        except requests.exceptions.HTTPError as e:
            print(f"❌ OpenWeather API error: {e.response.status_code}")
            return None
        except Exception as e:
            print(f"❌ OpenWeather error: {str(e)}")
            return None
    
    @staticmethod
    def get_forecast(city: str, state: str = None) -> Optional[Dict]:
        """
        Get 5-day forecast for a US city
        
        Args:
            city: City name
            state: State code (optional)
        
        Returns:
            Dict with forecast data or None if error
        """
        try:
            if not config.OPENWEATHER_API_KEY or config.OPENWEATHER_API_KEY == 'your_key_here':
                return None
            
            query = f"{city}, {state}, US" if state else f"{city}, US"
            
            url = f"{OpenWeatherClient.BASE_URL}/forecast"
            params = {
                'q': query,
                'appid': config.OPENWEATHER_API_KEY,
                'units': 'metric'
            }
            
            response = requests.get(url, params=params, timeout=5)
            response.raise_for_status()
            
            data = response.json()
            
            # Extract daily forecast (one per day)
            forecasts = []
            seen_dates = set()
            
            for item in data['list'][:40]:  # 5 days of data
                dt = item['dt_txt'][:10]  # Extract date YYYY-MM-DD
                
                if dt not in seen_dates:
                    forecasts.append({
                        'date': dt,
                        'temp_high': item['main']['temp_max'],
                        'temp_low': item['main']['temp_min'],
                        'description': item['weather'][0]['description'],
                        'humidity': item['main']['humidity']
                    })
                    seen_dates.add(dt)
                    
                    if len(forecasts) >= 5:
                        break
            
            return {
                'city': data['city']['name'],
                'forecasts': forecasts
            }
            
        except Exception as e:
            print(f"❌ Forecast error: {str(e)}")
            return None


class GooglePlacesClient:
    """Handles Google Places API calls"""
    
    BASE_URL = "https://maps.googleapis.com/maps/api/place"
    
    @staticmethod
    def nearby_search(latitude: float, longitude: float, place_type: str, radius: int = 500) -> Optional[List[Dict]]:
        """
        Find nearby places (restaurants, hotels, attractions)
        
        Args:
            latitude: Location latitude (US only)
            longitude: Location longitude (US only)
            place_type: Type of place (restaurant, hotel, tourist_attraction, etc.)
            radius: Search radius in meters (default 500)
        
        Returns:
            List of places or None if error
        """
        try:
            if not config.GOOGLE_PLACES_API_KEY or config.GOOGLE_PLACES_API_KEY == 'your_key_here':
                print("⚠️  Google Places API key not configured")
                return None
            
            # Verify within US bounds
            if not (config.US_BOUNDING_BOX['south'] <= latitude <= config.US_BOUNDING_BOX['north'] and
                    config.US_BOUNDING_BOX['west'] <= longitude <= config.US_BOUNDING_BOX['east']):
                print("⚠️  Location is outside US bounds")
                return None
            
            url = f"{GooglePlacesClient.BASE_URL}/nearbysearch/json"
            params = {
                'location': f"{latitude},{longitude}",
                'radius': radius,
                'type': place_type,
                'key': config.GOOGLE_PLACES_API_KEY
            }
            
            response = requests.get(url, params=params, timeout=5)
            response.raise_for_status()
            
            data = response.json()
            
            if data['status'] != 'OK':
                print(f"⚠️  Google Places status: {data['status']}")
                return None
            
            places = []
            for result in data['results'][:10]:  # Top 10 results
                place = {
                    'name': result['name'],
                    'address': result.get('vicinity', 'N/A'),
                    'rating': result.get('rating', 'N/A'),
                    'types': result.get('types', []),
                    'latitude': result['geometry']['location']['lat'],
                    'longitude': result['geometry']['location']['lng']
                }
                places.append(place)
            
            return places
            
        except Exception as e:
            print(f"❌ Google Places error: {str(e)}")
            return None


class WikipediaClient:
    """Handles Wikipedia API calls"""
    
    BASE_URL = "https://en.wikipedia.org/api/rest_v1/page/summary"
    
    @staticmethod
    def get_summary(topic: str) -> Optional[Dict]:
        """
        Get Wikipedia summary for a US destination or topic
        
        Args:
            topic: Topic to search (e.g., 'Yellowstone National Park')
        
        Returns:
            Dict with summary or None if error
        """
        try:
            url = f"{WikipediaClient.BASE_URL}/{topic.replace(' ', '_')}"
            
            response = requests.get(url, timeout=5, headers={'User-Agent': 'TravelChatbot/1.0'})
            response.raise_for_status()
            
            data = response.json()
            
            if 'extract' not in data:
                return None
            
            return {
                'title': data.get('title'),
                'description': data.get('extract'),
                'image_url': data.get('thumbnail', {}).get('source'),
                'url': data.get('content_urls', {}).get('desktop', {}).get('page')
            }
            
        except Exception as e:
            print(f"❌ Wikipedia error: {str(e)}")
            return None


class RestCountriesClient:
    """Handles RestCountries API calls"""
    
    BASE_URL = "https://restcountries.com/v3.1"
    
    @staticmethod
    def get_us_info() -> Optional[Dict]:
        """
        Get US country information (timezone, currency, etc.)
        
        Returns:
            Dict with US info or None if error
        """
        try:
            url = f"{RestCountriesClient.BASE_URL}/name/United States"
            
            response = requests.get(url, timeout=5)
            response.raise_for_status()
            
            data = response.json()[0]  # First result
            
            return {
                'name': data['name']['common'],
                'capital': data.get('capital', ['N/A'])[0],
                'region': data.get('region'),
                'timezones': data.get('timezones', []),
                'currencies': data.get('currencies', {}),
                'languages': data.get('languages', {})
            }
            
        except Exception as e:
            print(f"❌ RestCountries error: {str(e)}")
            return None


class APIClients:
    """Unified API client interface"""
    
    def __init__(self):
        self.openweather = OpenWeatherClient()
        self.places = GooglePlacesClient()
        self.wikipedia = WikipediaClient()
        self.restcountries = RestCountriesClient()
    
    def get_destination_context(self, city: str, state: str = None, latitude: float = None, longitude: float = None) -> Dict:
        """
        Get comprehensive context about a destination
        
        Args:
            city: City name
            state: State code
            latitude: Latitude (for nearby places search)
            longitude: Longitude (for nearby places search)
        
        Returns:
            Dict with all available data
        """
        context = {
            'city': city,
            'state': state,
            'weather': None,
            'forecast': None,
            'nearby_restaurants': None,
            'nearby_hotels': None,
            'nearby_attractions': None,
            'destination_info': None,
            'us_info': None
        }
        
        # Get weather
        context['weather'] = self.openweather.get_weather(city, state)
        
        # Get forecast
        context['forecast'] = self.openweather.get_forecast(city, state)
        
        # Get nearby places if coordinates provided
        if latitude and longitude:
            context['nearby_restaurants'] = self.places.nearby_search(latitude, longitude, 'restaurant')
            context['nearby_hotels'] = self.places.nearby_search(latitude, longitude, 'hotel')
            context['nearby_attractions'] = self.places.nearby_search(latitude, longitude, 'tourist_attraction')
        
        # Get destination info
        context['destination_info'] = self.wikipedia.get_summary(city)
        
        # Get US info (only get once per session)
        context['us_info'] = self.restcountries.get_us_info()
        
        return context


# Test function
if __name__ == '__main__':
    print("Testing API Clients...")
    print("=" * 80)
    
    clients = APIClients()
    
    # Test 1: Get weather
    print("\n1. Testing OpenWeather API...")
    print("-" * 80)
    weather = clients.openweather.get_weather("New York", "NY")
    if weather:
        print(f"✅ Weather data retrieved:")
        print(f"   City: {weather['city']}")
        print(f"   Temperature: {weather['temperature']}°C")
        print(f"   Description: {weather['description']}")
    else:
        print("⚠️  Could not retrieve weather data")
    
    # Test 2: Get forecast
    print("\n2. Testing Weather Forecast...")
    print("-" * 80)
    forecast = clients.openweather.get_forecast("Los Angeles", "CA")
    if forecast:
        print(f"✅ Forecast retrieved for {forecast['city']}:")
        for day in forecast['forecasts'][:2]:
            print(f"   {day['date']}: {day['description']} ({day['temp_low']}°C - {day['temp_high']}°C)")
    else:
        print("⚠️  Could not retrieve forecast")
    
    # Test 3: Wikipedia
    print("\n3. Testing Wikipedia API...")
    print("-" * 80)
    wiki_info = clients.wikipedia.get_summary("Grand Canyon")
    if wiki_info:
        print(f"✅ Wikipedia info retrieved:")
        print(f"   Title: {wiki_info['title']}")
        print(f"   Description: {wiki_info['description'][:100]}...")
    else:
        print("⚠️  Could not retrieve Wikipedia data")
    
    # Test 4: RestCountries
    print("\n4. Testing RestCountries API...")
    print("-" * 80)
    us_info = clients.restcountries.get_us_info()
    if us_info:
        print(f"✅ US info retrieved:")
        print(f"   Country: {us_info['name']}")
        print(f"   Capital: {us_info['capital']}")
        print(f"   Timezones: {', '.join(us_info['timezones'][:3])}...")
    else:
        print("⚠️  Could not retrieve US info")
    
    # Test 5: Comprehensive destination context
    print("\n5. Testing Comprehensive Destination Context...")
    print("-" * 80)
    context = clients.get_destination_context("Miami", "FL", 25.7617, -80.1918)
    print(f"✅ Context retrieved for {context['city']}, {context['state']}")
    print(f"   Weather available: {context['weather'] is not None}")
    print(f"   Forecast available: {context['forecast'] is not None}")
    print(f"   Restaurants found: {len(context['nearby_restaurants']) if context['nearby_restaurants'] else 0}")
    print(f"   Hotels found: {len(context['nearby_hotels']) if context['nearby_hotels'] else 0}")
    
    print("\n" + "=" * 80)
    print("API Clients test complete!")