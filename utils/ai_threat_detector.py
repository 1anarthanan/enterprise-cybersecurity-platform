import json
import re
from datetime import datetime, timedelta
from collections import defaultdict
import hashlib

class AIThreatDetector:
    def __init__(self):
        self.threat_patterns = {
            'sql_injection': [r'union\s+select', r'drop\s+table', r'or\s+1\s*=\s*1', r'\';\s*--', r'select.*from', r'insert\s+into'],
            'xss': [r'<script[^>]*>', r'javascript\s*:', r'onerror\s*=', r'onload\s*=', r'alert\s*\(', r'<img.*onerror', r'<svg.*onload', r'document\.cookie'],
            'lfi': [r'\.\./', r'/etc/passwd', r'boot\.ini', r'\.\.\\', r'/proc/version'],
            'rfi': [r'https?://', r'ftp://', r'file://', r'data:'],
            'command_injection': [r';\s*cat', r';\s*ls', r'&&\s*id', r'\|\s*whoami', r'`.*`', r'\$\(.*\)']
        }
        
        self.behavioral_anomalies = defaultdict(list)
        self.ip_reputation = {}
        
    def analyze_request(self, request_data):
        """Real-time request analysis"""
        threats = []
        risk_score = 0
        
        # Pattern-based detection
        for threat_type, patterns in self.threat_patterns.items():
            for pattern in patterns:
                if re.search(pattern, request_data.get('payload', ''), re.IGNORECASE):
                    threats.append({
                        'type': threat_type,
                        'pattern': pattern,
                        'severity': 'HIGH',
                        'confidence': 95
                    })
                    risk_score += 25
        
        # Behavioral analysis
        ip = request_data.get('ip')
        if ip:
            behavior_score = self.analyze_behavior(ip, request_data)
            risk_score += behavior_score
        
        # Ensure XSS attacks are always detected
        if 'xss' in request_data.get('payload', '').lower() or 'script' in request_data.get('payload', '').lower():
            if not any(t['type'] == 'xss' for t in threats):
                threats.append({
                    'type': 'xss',
                    'pattern': 'xss_keyword_detection',
                    'severity': 'HIGH',
                    'confidence': 90
                })
                risk_score += 30
        
        return {
            'threats': threats,
            'risk_score': min(risk_score, 100),
            'is_malicious': risk_score > 40 or len(threats) > 0,
            'timestamp': datetime.now()
        }
    
    def analyze_behavior(self, ip, request_data):
        """Behavioral anomaly detection"""
        score = 0
        current_time = datetime.now()
        
        # Track request frequency
        self.behavioral_anomalies[ip].append(current_time)
        
        # Remove old entries (last 5 minutes)
        cutoff = current_time - timedelta(minutes=5)
        self.behavioral_anomalies[ip] = [
            t for t in self.behavioral_anomalies[ip] if t > cutoff
        ]
        
        request_count = len(self.behavioral_anomalies[ip])
        
        # Rate limiting detection
        if request_count > 100:  # More than 100 requests in 5 minutes
            score += 40
        elif request_count > 50:
            score += 20
        
        # Suspicious user agent
        user_agent = request_data.get('user_agent', '').lower()
        if any(bot in user_agent for bot in ['bot', 'crawler', 'scanner', 'curl', 'wget']):
            score += 15
        
        return score
    
    def update_threat_intelligence(self, ip, threat_type, severity):
        """Update threat intelligence database"""
        self.ip_reputation[ip] = {
            'threat_type': threat_type,
            'severity': severity,
            'last_seen': datetime.now(),
            'reputation_score': self.calculate_reputation_score(threat_type, severity)
        }
    
    def calculate_reputation_score(self, threat_type, severity):
        """Calculate IP reputation score"""
        base_scores = {
            'sql_injection': 80,
            'xss': 70,
            'command_injection': 90,
            'brute_force': 60,
            'ddos': 85
        }
        
        severity_multiplier = {
            'LOW': 0.5,
            'MEDIUM': 0.75,
            'HIGH': 1.0,
            'CRITICAL': 1.25
        }
        
        base = base_scores.get(threat_type, 50)
        multiplier = severity_multiplier.get(severity, 1.0)
        
        return min(int(base * multiplier), 100)
    
    def generate_ioc(self, threat_data):
        """Generate Indicators of Compromise"""
        ioc = {
            'ip_addresses': [],
            'domains': [],
            'file_hashes': [],
            'urls': [],
            'patterns': []
        }
        
        # Extract IOCs from threat data
        for threat in threat_data.get('threats', []):
            if threat['type'] == 'sql_injection':
                ioc['patterns'].append(threat['pattern'])
        
        return ioc