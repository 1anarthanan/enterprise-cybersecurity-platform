import json
import requests
from datetime import datetime
import smtplib
from email.mime.text import MIMEText
from email.mime.multipart import MIMEMultipart

class SIEMIntegration:
    def __init__(self):
        self.alert_channels = {
            'email': True,
            'webhook': True,
            'syslog': True
        }
        
    def send_security_alert(self, threat_data, severity='HIGH'):
        """Send real-time security alerts"""
        alert = {
            'timestamp': datetime.now().isoformat(),
            'severity': severity,
            'source_ip': threat_data.get('ip'),
            'threat_type': threat_data.get('threat_type'),
            'description': self.generate_alert_description(threat_data),
            'recommended_actions': self.get_recommended_actions(threat_data),
            'risk_score': threat_data.get('risk_score', 0)
        }
        
        # Send to multiple channels
        if self.alert_channels['email']:
            self.send_email_alert(alert)
        
        if self.alert_channels['webhook']:
            self.send_webhook_alert(alert)
        
        return alert
    
    def send_email_alert(self, alert):
        """Send email notification to security team"""
        try:
            msg = MIMEMultipart()
            msg['From'] = 'security@company.com'
            msg['To'] = 'soc@company.com'
            msg['Subject'] = f"SECURITY ALERT - {alert['severity']} - {alert['threat_type']}"
            
            body = f"""
            SECURITY INCIDENT DETECTED
            
            Timestamp: {alert['timestamp']}
            Severity: {alert['severity']}
            Source IP: {alert['source_ip']}
            Threat Type: {alert['threat_type']}
            Risk Score: {alert['risk_score']}/100
            
            Description:
            {alert['description']}
            
            Recommended Actions:
            {chr(10).join(alert['recommended_actions'])}
            
            This is an automated alert from the Web Traffic Analyzer.
            """
            
            msg.attach(MIMEText(body, 'plain'))
            
            # Note: Configure SMTP settings for production
            print(f"EMAIL ALERT: {alert['threat_type']} from {alert['source_ip']}")
            
        except Exception as e:
            print(f"Email alert failed: {e}")
    
    def send_webhook_alert(self, alert):
        """Send webhook to SIEM/SOAR platforms"""
        webhook_urls = [
            'https://hooks.slack.com/services/YOUR/SLACK/WEBHOOK',  # Slack
            'https://your-siem-platform.com/api/alerts',           # SIEM
            'https://your-soar-platform.com/api/incidents'         # SOAR
        ]
        
        for url in webhook_urls:
            try:
                # Format for different platforms
                if 'slack' in url:
                    payload = self.format_slack_alert(alert)
                else:
                    payload = alert
                
                # Simulate webhook (replace with actual HTTP request in production)
                print(f"WEBHOOK ALERT to {url}: {alert['threat_type']}")
                
            except Exception as e:
                print(f"Webhook alert failed for {url}: {e}")
    
    def format_slack_alert(self, alert):
        """Format alert for Slack"""
        color = {
            'LOW': 'good',
            'MEDIUM': 'warning', 
            'HIGH': 'danger',
            'CRITICAL': 'danger'
        }.get(alert['severity'], 'warning')
        
        return {
            'text': f"Security Alert: {alert['threat_type']}",
            'attachments': [{
                'color': color,
                'fields': [
                    {'title': 'Source IP', 'value': alert['source_ip'], 'short': True},
                    {'title': 'Severity', 'value': alert['severity'], 'short': True},
                    {'title': 'Risk Score', 'value': f"{alert['risk_score']}/100", 'short': True},
                    {'title': 'Description', 'value': alert['description'], 'short': False}
                ]
            }]
        }
    
    def generate_alert_description(self, threat_data):
        """Generate human-readable alert description"""
        descriptions = {
            'sql_injection': 'SQL Injection attack detected in web request parameters',
            'xss': 'Cross-Site Scripting (XSS) attempt identified',
            'brute_force': 'Brute force login attack in progress',
            'ddos': 'Distributed Denial of Service (DDoS) attack detected',
            'command_injection': 'Command injection vulnerability exploitation attempt',
            'suspicious_behavior': 'Anomalous behavior pattern detected'
        }
        
        threat_type = threat_data.get('threat_type', 'unknown')
        return descriptions.get(threat_type, f'Security threat detected: {threat_type}')
    
    def get_recommended_actions(self, threat_data):
        """Get recommended response actions"""
        actions = {
            'sql_injection': [
                'Block source IP immediately',
                'Review and sanitize database queries',
                'Check for data exfiltration',
                'Update WAF rules'
            ],
            'xss': [
                'Block malicious requests',
                'Sanitize user inputs',
                'Review content security policy',
                'Check for session hijacking'
            ],
            'brute_force': [
                'Implement rate limiting',
                'Block source IP',
                'Force password reset for targeted accounts',
                'Enable account lockout policies'
            ],
            'ddos': [
                'Activate DDoS mitigation',
                'Scale infrastructure',
                'Block attack sources',
                'Contact ISP if needed'
            ]
        }
        
        threat_type = threat_data.get('threat_type', 'unknown')
        return actions.get(threat_type, ['Investigate further', 'Monitor closely'])
    
    def generate_incident_report(self, threat_data):
        """Generate detailed incident report"""
        report = {
            'incident_id': f"INC-{datetime.now().strftime('%Y%m%d-%H%M%S')}",
            'detection_time': datetime.now().isoformat(),
            'threat_summary': threat_data,
            'impact_assessment': self.assess_impact(threat_data),
            'timeline': self.generate_timeline(threat_data),
            'forensic_data': self.collect_forensic_data(threat_data)
        }
        
        return report
    
    def assess_impact(self, threat_data):
        """Assess potential impact of the threat"""
        risk_score = threat_data.get('risk_score', 0)
        
        if risk_score >= 80:
            return 'CRITICAL - Immediate action required'
        elif risk_score >= 60:
            return 'HIGH - Urgent response needed'
        elif risk_score >= 40:
            return 'MEDIUM - Monitor and investigate'
        else:
            return 'LOW - Log and track'
    
    def collect_forensic_data(self, threat_data):
        """Collect forensic evidence"""
        return {
            'source_ip': threat_data.get('ip'),
            'user_agent': threat_data.get('user_agent'),
            'request_payload': threat_data.get('payload'),
            'headers': threat_data.get('headers', {}),
            'geolocation': threat_data.get('location', {}),
            'reputation_data': threat_data.get('reputation', {})
        }
    
    def generate_timeline(self, threat_data):
        """Generate attack timeline"""
        return [
            {
                'time': datetime.now().isoformat(),
                'event': 'Threat detected',
                'details': f"AI engine identified {threat_data.get('threat_type')} attack"
            },
            {
                'time': datetime.now().isoformat(),
                'event': 'Alert generated',
                'details': 'Security team notified via multiple channels'
            }
        ]