import requests
import json
from datetime import datetime, timedelta
import hashlib

class ThreatIntelligence:
    def __init__(self):
        self.threat_feeds = {
            'malware_ips': [],
            'tor_nodes': [],
            'known_attackers': [],
            'c2_servers': [],
            'phishing_domains': []
        }
        
        self.reputation_apis = [
            'https://api.abuseipdb.com/api/v2/check',
            'https://www.virustotal.com/vtapi/v2/ip-address/report',
            'https://api.shodan.io/shodan/host/'
        ]
    
    def check_ip_reputation(self, ip_address):
        """Check IP against multiple threat intelligence sources"""
        reputation_data = {
            'ip': ip_address,
            'is_malicious': False,
            'confidence': 0,
            'sources': [],
            'categories': [],
            'last_seen': None
        }
        
        # Check against local threat feeds
        local_check = self.check_local_feeds(ip_address)
        if local_check['is_threat']:
            reputation_data['is_malicious'] = True
            reputation_data['confidence'] += 30
            reputation_data['sources'].append('Local Threat Feed')
            reputation_data['categories'].extend(local_check['categories'])
        
        # Simulate external API checks (replace with real APIs in production)
        external_checks = self.simulate_external_checks(ip_address)
        for check in external_checks:
            if check['is_malicious']:
                reputation_data['is_malicious'] = True
                reputation_data['confidence'] += check['confidence']
                reputation_data['sources'].append(check['source'])
                reputation_data['categories'].extend(check['categories'])
        
        reputation_data['confidence'] = min(reputation_data['confidence'], 100)
        return reputation_data
    
    def check_local_feeds(self, ip_address):
        """Check against local threat intelligence feeds"""
        result = {
            'is_threat': False,
            'categories': []
        }
        
        # Check known malicious IPs
        if ip_address in self.threat_feeds['malware_ips']:
            result['is_threat'] = True
            result['categories'].append('Malware C&C')
        
        # Check Tor exit nodes
        if ip_address in self.threat_feeds['tor_nodes']:
            result['is_threat'] = True
            result['categories'].append('Tor Exit Node')
        
        # Check known attackers
        if ip_address in self.threat_feeds['known_attackers']:
            result['is_threat'] = True
            result['categories'].append('Known Attacker')
        
        return result
    
    def simulate_external_checks(self, ip_address):
        """Simulate external threat intelligence API checks"""
        # In production, replace with real API calls
        checks = []
        
        # Simulate AbuseIPDB check
        abuse_confidence = self.calculate_abuse_score(ip_address)
        checks.append({
            'source': 'AbuseIPDB',
            'is_malicious': abuse_confidence > 50,
            'confidence': abuse_confidence,
            'categories': ['Scanning', 'Brute Force'] if abuse_confidence > 50 else []
        })
        
        # Simulate VirusTotal check
        vt_detections = self.calculate_vt_detections(ip_address)
        checks.append({
            'source': 'VirusTotal',
            'is_malicious': vt_detections > 2,
            'confidence': min(vt_detections * 15, 100),
            'categories': ['Malware'] if vt_detections > 2 else []
        })
        
        return checks
    
    def calculate_abuse_score(self, ip_address):
        """Calculate simulated abuse confidence score"""
        # Simple hash-based simulation for demo
        hash_val = int(hashlib.md5(ip_address.encode()).hexdigest()[:8], 16)
        return hash_val % 100
    
    def calculate_vt_detections(self, ip_address):
        """Calculate simulated VirusTotal detections"""
        hash_val = int(hashlib.sha1(ip_address.encode()).hexdigest()[:8], 16)
        return hash_val % 10
    
    def update_threat_feeds(self):
        """Update threat intelligence feeds"""
        try:
            # Simulate downloading threat feeds
            self.threat_feeds['malware_ips'] = [
                '192.168.100.1', '10.0.0.100', '172.16.0.100'
            ]
            
            self.threat_feeds['tor_nodes'] = [
                '192.168.100.2', '10.0.0.101'
            ]
            
            self.threat_feeds['known_attackers'] = [
                '192.168.100.3', '10.0.0.102'
            ]
            
            print("Threat intelligence feeds updated successfully")
            return True
            
        except Exception as e:
            print(f"Failed to update threat feeds: {e}")
            return False
    
    def generate_threat_report(self, ip_address, timeframe_hours=24):
        """Generate comprehensive threat intelligence report"""
        end_time = datetime.now()
        start_time = end_time - timedelta(hours=timeframe_hours)
        
        reputation = self.check_ip_reputation(ip_address)
        
        report = {
            'ip_address': ip_address,
            'report_generated': end_time.isoformat(),
            'timeframe': f"{timeframe_hours} hours",
            'reputation_summary': reputation,
            'threat_categories': self.categorize_threats(reputation),
            'risk_assessment': self.assess_risk_level(reputation),
            'recommended_actions': self.get_mitigation_recommendations(reputation),
            'related_indicators': self.find_related_indicators(ip_address),
            'attribution': self.attempt_attribution(ip_address)
        }
        
        return report
    
    def categorize_threats(self, reputation_data):
        """Categorize detected threats"""
        categories = reputation_data.get('categories', [])
        
        threat_mapping = {
            'Malware C&C': 'Command and Control Infrastructure',
            'Tor Exit Node': 'Anonymization Service',
            'Known Attacker': 'Previously Identified Threat Actor',
            'Scanning': 'Reconnaissance Activity',
            'Brute Force': 'Credential Stuffing/Brute Force',
            'Malware': 'Malware Distribution'
        }
        
        return [threat_mapping.get(cat, cat) for cat in categories]
    
    def assess_risk_level(self, reputation_data):
        """Assess overall risk level"""
        confidence = reputation_data.get('confidence', 0)
        
        if confidence >= 80:
            return 'CRITICAL'
        elif confidence >= 60:
            return 'HIGH'
        elif confidence >= 40:
            return 'MEDIUM'
        elif confidence >= 20:
            return 'LOW'
        else:
            return 'MINIMAL'
    
    def get_mitigation_recommendations(self, reputation_data):
        """Get specific mitigation recommendations"""
        recommendations = []
        categories = reputation_data.get('categories', [])
        
        if 'Malware C&C' in categories:
            recommendations.extend([
                'Block IP at firewall level',
                'Scan internal systems for malware',
                'Monitor for data exfiltration'
            ])
        
        if 'Tor Exit Node' in categories:
            recommendations.extend([
                'Consider blocking Tor traffic',
                'Implement additional authentication',
                'Monitor for suspicious activity'
            ])
        
        if 'Brute Force' in categories:
            recommendations.extend([
                'Implement rate limiting',
                'Enable account lockout policies',
                'Deploy CAPTCHA protection'
            ])
        
        return recommendations or ['Monitor and log activity']
    
    def find_related_indicators(self, ip_address):
        """Find related indicators of compromise"""
        # Simulate finding related IOCs
        return {
            'related_ips': [f"{ip_address[:-1]}{i}" for i in range(2, 5)],
            'domains': [f"malicious{i}.example.com" for i in range(1, 3)],
            'file_hashes': ['a1b2c3d4e5f6...', 'f6e5d4c3b2a1...']
        }
    
    def attempt_attribution(self, ip_address):
        """Attempt to attribute the threat to known groups"""
        # Simulate threat attribution
        threat_groups = [
            'APT29 (Cozy Bear)',
            'Lazarus Group',
            'FIN7',
            'Carbanak',
            'Unknown Actor'
        ]
        
        # Simple hash-based assignment for demo
        hash_val = int(hashlib.md5(ip_address.encode()).hexdigest()[:8], 16)
        group_index = hash_val % len(threat_groups)
        
        return {
            'likely_group': threat_groups[group_index],
            'confidence': 'Low',
            'reasoning': 'Based on IP geolocation and attack patterns'
        }