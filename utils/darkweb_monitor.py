import requests
import json
import hashlib
from datetime import datetime, timedelta
import random
import re

class DarkWebMonitor:
    def __init__(self):
        self.monitored_assets = []
        self.dark_web_sources = [
            'tor_markets', 'paste_sites', 'forums', 'telegram_channels'
        ]
        self.alert_threshold = 'medium'
        
    def add_monitored_asset(self, asset_type, value, organization):
        """Add asset to dark web monitoring"""
        asset = {
            'id': hashlib.md5(f"{asset_type}:{value}".encode()).hexdigest()[:8],
            'type': asset_type,
            'value': value,
            'organization': organization,
            'added_date': datetime.now(),
            'last_scan': None,
            'alerts_count': 0,
            'status': 'active'
        }
        self.monitored_assets.append(asset)
        return asset['id']
    
    def scan_dark_web(self, asset_id=None):
        """Simulate dark web scanning"""
        results = []
        
        assets_to_scan = [a for a in self.monitored_assets if a['id'] == asset_id] if asset_id else self.monitored_assets
        
        for asset in assets_to_scan:
            # Simulate scanning different dark web sources
            for source in self.dark_web_sources:
                findings = self._simulate_source_scan(asset, source)
                results.extend(findings)
                
            asset['last_scan'] = datetime.now()
        
        return results
    
    def _simulate_source_scan(self, asset, source):
        """Simulate scanning a specific dark web source"""
        findings = []
        
        # Simulate random findings based on asset type
        if random.random() < 0.3:  # 30% chance of finding something
            severity = random.choice(['low', 'medium', 'high', 'critical'])
            
            finding = {
                'id': f"DW-{datetime.now().strftime('%Y%m%d%H%M%S')}-{random.randint(1000, 9999)}",
                'asset_id': asset['id'],
                'asset_type': asset['type'],
                'asset_value': asset['value'],
                'source': source,
                'severity': severity,
                'title': self._generate_finding_title(asset['type'], source),
                'description': self._generate_finding_description(asset, source),
                'url': f"http://dark-web-{source}.onion/leak/{random.randint(10000, 99999)}",
                'discovered_date': datetime.now(),
                'confidence': random.randint(70, 95),
                'threat_actor': self._get_threat_actor(),
                'recommended_actions': self._get_recommended_actions(asset['type'], severity)
            }
            
            findings.append(finding)
            asset['alerts_count'] += 1
        
        return findings
    
    def _generate_finding_title(self, asset_type, source):
        """Generate realistic finding titles"""
        titles = {
            'email': [
                f"Email credentials found on {source}",
                f"Email address in data breach dump",
                f"Corporate email in leaked database"
            ],
            'domain': [
                f"Domain mentioned in hacker forum",
                f"SSL certificates for sale",
                f"Domain in targeted attack discussion"
            ],
            'ip_address': [
                f"IP address in botnet list",
                f"Server credentials for sale",
                f"IP in vulnerability scanner results"
            ],
            'credit_card': [
                f"Credit card data for sale",
                f"Payment information leaked",
                f"Financial data in marketplace"
            ]
        }
        
        return random.choice(titles.get(asset_type, ["Sensitive data found"]))
    
    def _generate_finding_description(self, asset, source):
        """Generate detailed finding descriptions"""
        descriptions = {
            'tor_markets': f"Asset found for sale on dark web marketplace. Price: ${random.randint(10, 500)}",
            'paste_sites': f"Asset discovered in data dump posted on paste site. Contains {random.randint(100, 10000)} records",
            'forums': f"Asset mentioned in cybercriminal forum discussion about targeting {asset['organization']}",
            'telegram_channels': f"Asset shared in private Telegram channel used by threat actors"
        }
        
        return descriptions.get(source, "Asset found in dark web monitoring scan")
    
    def _get_threat_actor(self):
        """Get random threat actor information"""
        actors = [
            {'name': 'DarkHydra', 'type': 'Ransomware Group'},
            {'name': 'ShadowBrokers', 'type': 'APT Group'},
            {'name': 'CyberViper', 'type': 'Credential Seller'},
            {'name': 'DataHunter', 'type': 'Data Broker'},
            {'name': 'Unknown Actor', 'type': 'Individual'}
        ]
        
        return random.choice(actors)
    
    def _get_recommended_actions(self, asset_type, severity):
        """Get recommended security actions"""
        actions = {
            'email': [
                'Force password reset for affected accounts',
                'Enable multi-factor authentication',
                'Monitor for suspicious login attempts',
                'Notify affected users immediately'
            ],
            'domain': [
                'Review SSL certificate security',
                'Monitor domain for suspicious activity',
                'Implement additional DNS security',
                'Check for unauthorized subdomains'
            ],
            'ip_address': [
                'Block suspicious traffic to IP',
                'Review server access logs',
                'Update security patches',
                'Change administrative credentials'
            ],
            'credit_card': [
                'Contact payment processor immediately',
                'Freeze affected accounts',
                'Notify customers of potential breach',
                'Implement additional fraud monitoring'
            ]
        }
        
        base_actions = actions.get(asset_type, ['Investigate immediately', 'Monitor closely'])
        
        if severity in ['high', 'critical']:
            base_actions.extend([
                'Activate incident response team',
                'Consider law enforcement notification',
                'Prepare breach notification procedures'
            ])
        
        return base_actions
    
    def get_monitoring_stats(self):
        """Get dark web monitoring statistics"""
        total_assets = len(self.monitored_assets)
        active_assets = len([a for a in self.monitored_assets if a['status'] == 'active'])
        total_alerts = sum(a['alerts_count'] for a in self.monitored_assets)
        
        recent_scans = len([a for a in self.monitored_assets 
                          if a['last_scan'] and a['last_scan'] > datetime.now() - timedelta(hours=24)])
        
        return {
            'total_assets': total_assets,
            'active_assets': active_assets,
            'total_alerts': total_alerts,
            'recent_scans': recent_scans,
            'coverage': f"{(recent_scans/total_assets*100) if total_assets > 0 else 0:.1f}%"
        }
    
    def generate_threat_intelligence(self, findings):
        """Generate threat intelligence from dark web findings"""
        intelligence = {
            'threat_landscape': self._analyze_threat_landscape(findings),
            'actor_analysis': self._analyze_threat_actors(findings),
            'trending_threats': self._identify_trending_threats(findings),
            'recommendations': self._generate_strategic_recommendations(findings)
        }
        
        return intelligence
    
    def _analyze_threat_landscape(self, findings):
        """Analyze overall threat landscape"""
        severity_counts = {}
        source_counts = {}
        
        for finding in findings:
            severity = finding['severity']
            source = finding['source']
            
            severity_counts[severity] = severity_counts.get(severity, 0) + 1
            source_counts[source] = source_counts.get(source, 0) + 1
        
        return {
            'severity_distribution': severity_counts,
            'source_distribution': source_counts,
            'total_findings': len(findings)
        }
    
    def _analyze_threat_actors(self, findings):
        """Analyze threat actor patterns"""
        actors = {}
        
        for finding in findings:
            actor = finding['threat_actor']['name']
            if actor not in actors:
                actors[actor] = {
                    'name': actor,
                    'type': finding['threat_actor']['type'],
                    'activity_count': 0,
                    'target_types': set()
                }
            
            actors[actor]['activity_count'] += 1
            actors[actor]['target_types'].add(finding['asset_type'])
        
        # Convert sets to lists for JSON serialization
        for actor in actors.values():
            actor['target_types'] = list(actor['target_types'])
        
        return list(actors.values())
    
    def _identify_trending_threats(self, findings):
        """Identify trending threat patterns"""
        trends = [
            'Increased ransomware group activity',
            'Rise in credential stuffing attacks',
            'Growing dark web marketplace activity',
            'Increased targeting of financial data'
        ]
        
        return random.sample(trends, min(3, len(trends)))
    
    def _generate_strategic_recommendations(self, findings):
        """Generate strategic security recommendations"""
        recommendations = [
            'Implement continuous dark web monitoring',
            'Enhance employee security awareness training',
            'Deploy advanced threat detection systems',
            'Establish incident response procedures',
            'Regular security assessments and penetration testing'
        ]
        
        return recommendations