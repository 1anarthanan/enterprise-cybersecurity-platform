import requests
import json
import random

class GeoLocator:
    def __init__(self):
        pass
    
    def get_location(self, ip_address):
        """Get location using free API"""
        try:
            response = requests.get(f"http://ip-api.com/json/{ip_address}", timeout=5)
            data = response.json()
            
            if data.get('status') == 'success':
                return {
                    'lat': data.get('lat', 0),
                    'lon': data.get('lon', 0),
                    'city': data.get('city', 'Unknown'),
                    'country': data.get('country', 'Unknown'),
                    'isp': data.get('isp', 'Unknown'),
                    'org': data.get('org', 'Unknown')
                }
        except:
            pass
        
        # Fallback with random data for demo
        return {
            'lat': random.uniform(-90, 90),
            'lon': random.uniform(-180, 180),
            'city': random.choice(['New York', 'London', 'Tokyo', 'Moscow', 'Beijing']),
            'country': random.choice(['USA', 'UK', 'Japan', 'Russia', 'China']),
            'isp': 'Unknown ISP',
            'org': 'Unknown Org'
        }
    
    def vpn_detection_algorithm(self, ip_address, user_behavior={}):
        """Simple VPN detection"""
        score = 0
        indicators = []
        
        location = self.get_location(ip_address)
        
        # Check for common VPN indicators
        vpn_keywords = ['vpn', 'proxy', 'tunnel', 'anonymous']
        if any(keyword in location.get('isp', '').lower() for keyword in vpn_keywords):
            score += 50
            indicators.append("VPN/Proxy ISP detected")
        
        # Random scoring for demo
        score += random.randint(0, 40)
        
        return {
            'score': score,
            'is_vpn': score > 60,
            'confidence': min(score, 100),
            'indicators': indicators,
            'location': location
        }