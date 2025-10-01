import requests
import json
import math

class GeoLocator:
    def __init__(self):
        self.api_endpoints = [
            "http://ip-api.com/json/",
            "https://ipapi.co/{}/json/",
            "http://www.geoplugin.net/json.gp?ip="
        ]
    
    def get_location(self, ip_address):
        """Get geolocation data for IP address"""
        for endpoint in self.api_endpoints:
            try:
                url = endpoint.format(ip_address) if '{}' in endpoint else endpoint + ip_address
                response = requests.get(url, timeout=5)
                data = response.json()
                
                # Normalize response format
                location = self._normalize_response(data, endpoint)
                if location.get('lat') and location.get('lon'):
                    return location
            except Exception as e:
                continue
        
        return {'lat': 0, 'lon': 0, 'city': 'Unknown', 'country': 'Unknown'}
    
    def _normalize_response(self, data, endpoint):
        """Normalize different API response formats"""
        if 'ip-api.com' in endpoint:
            return {
                'lat': data.get('lat', 0),
                'lon': data.get('lon', 0),
                'city': data.get('city', 'Unknown'),
                'country': data.get('country', 'Unknown'),
                'isp': data.get('isp', 'Unknown'),
                'org': data.get('org', 'Unknown')
            }
        elif 'ipapi.co' in endpoint:
            return {
                'lat': data.get('latitude', 0),
                'lon': data.get('longitude', 0),
                'city': data.get('city', 'Unknown'),
                'country': data.get('country_name', 'Unknown'),
                'isp': data.get('org', 'Unknown'),
                'org': data.get('org', 'Unknown')
            }
        elif 'geoplugin' in endpoint:
            return {
                'lat': float(data.get('geoplugin_latitude', 0) or 0),
                'lon': float(data.get('geoplugin_longitude', 0) or 0),
                'city': data.get('geoplugin_city', 'Unknown'),
                'country': data.get('geoplugin_countryName', 'Unknown'),
                'isp': data.get('geoplugin_isp', 'Unknown'),
                'org': data.get('geoplugin_organization', 'Unknown')
            }
        return {}
    
    def calculate_distance(self, lat1, lon1, lat2, lon2):
        """Calculate distance between two coordinates"""
        R = 6371  # Earth's radius in km
        
        lat1, lon1, lat2, lon2 = map(math.radians, [lat1, lon1, lat2, lon2])
        dlat = lat2 - lat1
        dlon = lon2 - lon1
        
        a = math.sin(dlat/2)**2 + math.cos(lat1) * math.cos(lat2) * math.sin(dlon/2)**2
        c = 2 * math.asin(math.sqrt(a))
        
        return R * c
    
    def vpn_detection_algorithm(self, ip_address, user_behavior):
        """Advanced VPN/Proxy detection algorithm"""
        score = 0
        indicators = []
        
        location = self.get_location(ip_address)
        
        # Check for rapid location changes
        if user_behavior.get('location_changes', 0) > 3:
            score += 30
            indicators.append("Rapid location changes")
        
        # Check for datacenter IPs
        if any(term in location.get('org', '').lower() for term in ['amazon', 'google', 'microsoft', 'digitalocean']):
            score += 40
            indicators.append("Datacenter IP")
        
        # Check for VPN/Proxy keywords in ISP
        vpn_keywords = ['vpn', 'proxy', 'tunnel', 'anonymous', 'private']
        if any(keyword in location.get('isp', '').lower() for keyword in vpn_keywords):
            score += 50
            indicators.append("VPN/Proxy ISP")
        
        # Time zone inconsistency
        if user_behavior.get('timezone_mismatch'):
            score += 25
            indicators.append("Timezone mismatch")
        
        return {
            'score': score,
            'is_vpn': score > 60,
            'confidence': min(score, 100),
            'indicators': indicators,
            'location': location
        }