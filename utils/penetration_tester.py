import socket
import subprocess
import requests
import json
from datetime import datetime
import random
import threading
import time

class PenetrationTester:
    def __init__(self):
        self.scan_results = []
        self.vulnerability_db = self._load_vulnerability_db()
        
    def _load_vulnerability_db(self):
        """Load vulnerability database"""
        return {
            'web_vulns': [
                {'id': 'SQL-001', 'name': 'SQL Injection', 'severity': 'High', 'cvss': 8.5},
                {'id': 'XSS-001', 'name': 'Cross-Site Scripting', 'severity': 'Medium', 'cvss': 6.1},
                {'id': 'CSRF-001', 'name': 'Cross-Site Request Forgery', 'severity': 'Medium', 'cvss': 5.4},
                {'id': 'LFI-001', 'name': 'Local File Inclusion', 'severity': 'High', 'cvss': 7.8},
                {'id': 'RFI-001', 'name': 'Remote File Inclusion', 'severity': 'Critical', 'cvss': 9.2}
            ],
            'network_vulns': [
                {'id': 'NET-001', 'name': 'Open SSH with Weak Credentials', 'severity': 'High', 'cvss': 8.1},
                {'id': 'NET-002', 'name': 'Unencrypted FTP Service', 'severity': 'Medium', 'cvss': 6.5},
                {'id': 'NET-003', 'name': 'SMB Signing Disabled', 'severity': 'Medium', 'cvss': 5.9},
                {'id': 'NET-004', 'name': 'Telnet Service Enabled', 'severity': 'High', 'cvss': 7.5}
            ],
            'system_vulns': [
                {'id': 'SYS-001', 'name': 'Outdated Operating System', 'severity': 'High', 'cvss': 8.0},
                {'id': 'SYS-002', 'name': 'Missing Security Patches', 'severity': 'Critical', 'cvss': 9.5},
                {'id': 'SYS-003', 'name': 'Weak Password Policy', 'severity': 'Medium', 'cvss': 6.0},
                {'id': 'SYS-004', 'name': 'Unnecessary Services Running', 'severity': 'Low', 'cvss': 3.5}
            ]
        }
    
    def network_scan(self, target_range, ports=[21, 22, 23, 25, 53, 80, 110, 443, 993, 995]):
        """Perform network vulnerability scan"""
        results = {
            'scan_id': f"NET-{datetime.now().strftime('%Y%m%d%H%M%S')}",
            'target': target_range,
            'start_time': datetime.now(),
            'hosts_discovered': [],
            'vulnerabilities': [],
            'recommendations': []
        }
        
        # Simulate host discovery
        base_ip = target_range.split('/')[0].rsplit('.', 1)[0]
        for i in range(1, 11):  # Simulate 10 hosts
            host_ip = f"{base_ip}.{i}"
            host_info = self._scan_host(host_ip, ports)
            if host_info:
                results['hosts_discovered'].append(host_info)
        
        # Generate vulnerabilities
        results['vulnerabilities'] = self._generate_network_vulnerabilities(results['hosts_discovered'])
        results['recommendations'] = self._generate_network_recommendations(results['vulnerabilities'])
        results['end_time'] = datetime.now()
        
        return results
    
    def web_application_scan(self, target_url):
        """Perform web application vulnerability scan"""
        results = {
            'scan_id': f"WEB-{datetime.now().strftime('%Y%m%d%H%M%S')}",
            'target': target_url,
            'start_time': datetime.now(),
            'vulnerabilities': [],
            'security_headers': {},
            'ssl_analysis': {},
            'recommendations': []
        }
        
        # Simulate web vulnerability scanning
        results['vulnerabilities'] = self._simulate_web_vulnerabilities(target_url)
        results['security_headers'] = self._analyze_security_headers(target_url)
        results['ssl_analysis'] = self._analyze_ssl_configuration(target_url)
        results['recommendations'] = self._generate_web_recommendations(results['vulnerabilities'])
        results['end_time'] = datetime.now()
        
        return results
    
    def _scan_host(self, host_ip, ports):
        """Simulate host scanning"""
        # Simulate random host availability
        if random.random() < 0.7:  # 70% chance host is up
            open_ports = []
            for port in ports:
                if random.random() < 0.3:  # 30% chance port is open
                    service = self._identify_service(port)
                    open_ports.append({
                        'port': port,
                        'service': service,
                        'version': f"{service} {random.randint(1, 5)}.{random.randint(0, 9)}"
                    })
            
            return {
                'ip': host_ip,
                'hostname': f"host-{host_ip.split('.')[-1]}.local",
                'os': random.choice(['Windows 10', 'Ubuntu 20.04', 'CentOS 7', 'Windows Server 2019']),
                'open_ports': open_ports,
                'response_time': random.randint(1, 100)
            }
        
        return None
    
    def _identify_service(self, port):
        """Identify service running on port"""
        services = {
            21: 'FTP', 22: 'SSH', 23: 'Telnet', 25: 'SMTP',
            53: 'DNS', 80: 'HTTP', 110: 'POP3', 443: 'HTTPS',
            993: 'IMAPS', 995: 'POP3S'
        }
        return services.get(port, 'Unknown')
    
    def _generate_network_vulnerabilities(self, hosts):
        """Generate network vulnerabilities"""
        vulnerabilities = []
        
        for host in hosts:
            for port_info in host['open_ports']:
                # Simulate vulnerability detection
                if random.random() < 0.4:  # 40% chance of vulnerability
                    vuln = random.choice(self.vulnerability_db['network_vulns']).copy()
                    vuln.update({
                        'host': host['ip'],
                        'port': port_info['port'],
                        'service': port_info['service'],
                        'discovered_at': datetime.now(),
                        'proof_of_concept': self._generate_poc(vuln['name']),
                        'remediation': self._get_remediation(vuln['name'])
                    })
                    vulnerabilities.append(vuln)
        
        return vulnerabilities
    
    def _simulate_web_vulnerabilities(self, target_url):
        """Simulate web application vulnerabilities"""
        vulnerabilities = []
        
        # Simulate finding random web vulnerabilities
        for _ in range(random.randint(1, 5)):
            if random.random() < 0.6:  # 60% chance of finding vulnerability
                vuln = random.choice(self.vulnerability_db['web_vulns']).copy()
                vuln.update({
                    'url': f"{target_url}/{random.choice(['login', 'search', 'admin', 'api'])}",
                    'parameter': random.choice(['id', 'user', 'search', 'file']),
                    'payload': self._generate_payload(vuln['name']),
                    'discovered_at': datetime.now(),
                    'remediation': self._get_remediation(vuln['name'])
                })
                vulnerabilities.append(vuln)
        
        return vulnerabilities
    
    def _generate_payload(self, vuln_name):
        """Generate exploit payload"""
        payloads = {
            'SQL Injection': "' OR 1=1 --",
            'Cross-Site Scripting': '<script>alert("XSS")</script>',
            'Local File Inclusion': '../../../etc/passwd',
            'Remote File Inclusion': 'http://evil.com/shell.php',
            'Cross-Site Request Forgery': '<img src="http://victim.com/transfer?amount=1000">'
        }
        return payloads.get(vuln_name, 'Generic payload')
    
    def _generate_poc(self, vuln_name):
        """Generate proof of concept"""
        pocs = {
            'Open SSH with Weak Credentials': 'ssh admin:admin@target_host',
            'Unencrypted FTP Service': 'ftp anonymous@target_host',
            'SMB Signing Disabled': 'smbclient //target_host/share',
            'Telnet Service Enabled': 'telnet target_host 23'
        }
        return pocs.get(vuln_name, 'Manual verification required')
    
    def _get_remediation(self, vuln_name):
        """Get remediation steps"""
        remediations = {
            'SQL Injection': 'Use parameterized queries and input validation',
            'Cross-Site Scripting': 'Implement output encoding and CSP headers',
            'Local File Inclusion': 'Validate and sanitize file path inputs',
            'Remote File Inclusion': 'Disable remote file inclusion and validate inputs',
            'Open SSH with Weak Credentials': 'Implement strong password policy and key-based auth',
            'Unencrypted FTP Service': 'Replace with SFTP or disable FTP service',
            'SMB Signing Disabled': 'Enable SMB signing in domain policy',
            'Telnet Service Enabled': 'Disable Telnet and use SSH instead'
        }
        return remediations.get(vuln_name, 'Consult security documentation')
    
    def _analyze_security_headers(self, target_url):
        """Analyze HTTP security headers"""
        return {
            'content_security_policy': random.choice([True, False]),
            'x_frame_options': random.choice([True, False]),
            'x_content_type_options': random.choice([True, False]),
            'strict_transport_security': random.choice([True, False]),
            'x_xss_protection': random.choice([True, False])
        }
    
    def _analyze_ssl_configuration(self, target_url):
        """Analyze SSL/TLS configuration"""
        return {
            'certificate_valid': random.choice([True, False]),
            'strong_cipher_suites': random.choice([True, False]),
            'tls_version': random.choice(['TLS 1.2', 'TLS 1.3', 'TLS 1.1']),
            'certificate_expiry': '2024-12-31',
            'weak_protocols': random.choice([True, False])
        }
    
    def _generate_network_recommendations(self, vulnerabilities):
        """Generate network security recommendations"""
        recommendations = [
            'Implement network segmentation',
            'Deploy intrusion detection systems',
            'Regular security patch management',
            'Strong authentication mechanisms',
            'Network access control (NAC)'
        ]
        
        if vulnerabilities:
            recommendations.extend([
                'Immediate patching of critical vulnerabilities',
                'Disable unnecessary services',
                'Implement firewall rules'
            ])
        
        return recommendations
    
    def _generate_web_recommendations(self, vulnerabilities):
        """Generate web application security recommendations"""
        recommendations = [
            'Implement Web Application Firewall (WAF)',
            'Regular security code reviews',
            'Input validation and sanitization',
            'Secure coding practices training',
            'Automated security testing in CI/CD'
        ]
        
        if vulnerabilities:
            recommendations.extend([
                'Fix identified vulnerabilities immediately',
                'Implement security headers',
                'Regular penetration testing'
            ])
        
        return recommendations
    
    def generate_executive_report(self, scan_results):
        """Generate executive summary report"""
        total_vulns = len(scan_results.get('vulnerabilities', []))
        critical_vulns = len([v for v in scan_results.get('vulnerabilities', []) if v['severity'] == 'Critical'])
        high_vulns = len([v for v in scan_results.get('vulnerabilities', []) if v['severity'] == 'High'])
        
        risk_score = self._calculate_risk_score(scan_results.get('vulnerabilities', []))
        
        report = {
            'executive_summary': {
                'total_vulnerabilities': total_vulns,
                'critical_vulnerabilities': critical_vulns,
                'high_vulnerabilities': high_vulns,
                'overall_risk_score': risk_score,
                'security_posture': self._assess_security_posture(risk_score)
            },
            'key_findings': self._extract_key_findings(scan_results.get('vulnerabilities', [])),
            'business_impact': self._assess_business_impact(scan_results.get('vulnerabilities', [])),
            'immediate_actions': self._get_immediate_actions(scan_results.get('vulnerabilities', [])),
            'long_term_strategy': self._get_long_term_strategy()
        }
        
        return report
    
    def _calculate_risk_score(self, vulnerabilities):
        """Calculate overall risk score"""
        if not vulnerabilities:
            return 0
        
        total_cvss = sum(v.get('cvss', 0) for v in vulnerabilities)
        avg_cvss = total_cvss / len(vulnerabilities)
        
        return round(avg_cvss, 1)
    
    def _assess_security_posture(self, risk_score):
        """Assess overall security posture"""
        if risk_score >= 8.0:
            return 'Critical - Immediate action required'
        elif risk_score >= 6.0:
            return 'High Risk - Urgent remediation needed'
        elif risk_score >= 4.0:
            return 'Medium Risk - Plan remediation'
        else:
            return 'Low Risk - Monitor and maintain'
    
    def _extract_key_findings(self, vulnerabilities):
        """Extract key security findings"""
        findings = []
        
        critical_vulns = [v for v in vulnerabilities if v['severity'] == 'Critical']
        if critical_vulns:
            findings.append(f"Found {len(critical_vulns)} critical vulnerabilities requiring immediate attention")
        
        sql_vulns = [v for v in vulnerabilities if 'SQL' in v['name']]
        if sql_vulns:
            findings.append("SQL injection vulnerabilities detected - high data breach risk")
        
        return findings[:5]  # Top 5 findings
    
    def _assess_business_impact(self, vulnerabilities):
        """Assess business impact of vulnerabilities"""
        impacts = [
            'Potential data breach and regulatory fines',
            'Service disruption and downtime',
            'Reputation damage and customer loss',
            'Intellectual property theft',
            'Financial fraud and monetary loss'
        ]
        
        return random.sample(impacts, min(3, len(impacts)))
    
    def _get_immediate_actions(self, vulnerabilities):
        """Get immediate action items"""
        actions = [
            'Patch critical vulnerabilities within 24 hours',
            'Implement temporary mitigations',
            'Monitor affected systems closely',
            'Notify incident response team',
            'Review access controls'
        ]
        
        return actions
    
    def _get_long_term_strategy(self):
        """Get long-term security strategy"""
        return [
            'Implement continuous security monitoring',
            'Regular penetration testing program',
            'Security awareness training for staff',
            'Develop secure coding standards',
            'Establish vulnerability management process'
        ]