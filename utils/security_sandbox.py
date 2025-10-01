import os
import subprocess
import json
import hashlib
from datetime import datetime
import tempfile
import shutil
import random

class SecuritySandbox:
    def __init__(self):
        self.sandbox_dir = tempfile.mkdtemp(prefix='security_sandbox_')
        self.analysis_results = []
        self.malware_signatures = self._load_malware_signatures()
        
    def _load_malware_signatures(self):
        """Load malware signature database"""
        return {
            'trojans': ['trojan.win32.generic', 'backdoor.remote.access'],
            'ransomware': ['ransom.crypto.locker', 'ransom.file.encrypt'],
            'spyware': ['spy.keylogger.stealth', 'spy.data.harvest'],
            'adware': ['adware.popup.display', 'adware.browser.hijack'],
            'rootkits': ['rootkit.system.hide', 'rootkit.process.inject']
        }
    
    def analyze_file(self, file_path, file_content=None):
        """Analyze suspicious file in sandbox"""
        analysis_id = f"SAND-{datetime.now().strftime('%Y%m%d%H%M%S')}-{random.randint(1000, 9999)}"
        
        result = {
            'analysis_id': analysis_id,
            'file_path': file_path,
            'start_time': datetime.now(),
            'file_hash': self._calculate_file_hash(file_content or file_path),
            'file_size': len(file_content) if file_content else os.path.getsize(file_path) if os.path.exists(file_path) else 0,
            'threat_detected': False,
            'threat_type': None,
            'severity': 'low',
            'behavioral_analysis': {},
            'static_analysis': {},
            'network_activity': [],
            'file_operations': [],
            'registry_changes': [],
            'recommendations': []
        }
        
        # Perform static analysis
        result['static_analysis'] = self._static_analysis(file_path, file_content)
        
        # Perform behavioral analysis
        result['behavioral_analysis'] = self._behavioral_analysis(file_path)
        
        # Check for threats
        threat_info = self._detect_threats(result)
        result.update(threat_info)
        
        # Generate recommendations
        result['recommendations'] = self._generate_recommendations(result)
        
        result['end_time'] = datetime.now()
        result['analysis_duration'] = (result['end_time'] - result['start_time']).total_seconds()
        
        self.analysis_results.append(result)
        return result
    
    def _calculate_file_hash(self, file_input):
        """Calculate file hash"""
        if isinstance(file_input, str) and os.path.exists(file_input):
            with open(file_input, 'rb') as f:
                content = f.read()
        elif isinstance(file_input, (str, bytes)):
            content = file_input.encode() if isinstance(file_input, str) else file_input
        else:
            content = b'unknown'
        
        return {
            'md5': hashlib.md5(content).hexdigest(),
            'sha1': hashlib.sha1(content).hexdigest(),
            'sha256': hashlib.sha256(content).hexdigest()
        }
    
    def _static_analysis(self, file_path, file_content):
        """Perform static file analysis"""
        analysis = {
            'file_type': self._detect_file_type(file_path),
            'entropy': random.uniform(0.5, 8.0),  # Simulate entropy calculation
            'suspicious_strings': [],
            'imports': [],
            'exports': [],
            'sections': [],
            'packer_detected': random.choice([True, False])
        }
        
        # Simulate suspicious string detection
        suspicious_patterns = [
            'CreateRemoteThread', 'VirtualAlloc', 'WriteProcessMemory',
            'RegSetValueEx', 'CreateFile', 'InternetOpen', 'HttpSendRequest'
        ]
        
        analysis['suspicious_strings'] = random.sample(suspicious_patterns, random.randint(0, 3))
        
        # Simulate import analysis
        common_imports = [
            'kernel32.dll', 'user32.dll', 'advapi32.dll', 'wininet.dll', 'ntdll.dll'
        ]
        analysis['imports'] = random.sample(common_imports, random.randint(1, 4))
        
        return analysis
    
    def _behavioral_analysis(self, file_path):
        """Perform behavioral analysis"""
        analysis = {
            'execution_attempted': random.choice([True, False]),
            'process_created': random.choice([True, False]),
            'network_connections': random.randint(0, 5),
            'files_created': random.randint(0, 10),
            'registry_modifications': random.randint(0, 8),
            'mutex_created': random.choice([True, False]),
            'service_installed': random.choice([True, False]),
            'persistence_mechanisms': []
        }
        
        # Simulate persistence detection
        persistence_methods = [
            'Registry Run Key', 'Scheduled Task', 'Service Installation',
            'Startup Folder', 'DLL Hijacking'
        ]
        
        if random.random() < 0.3:  # 30% chance of persistence
            analysis['persistence_mechanisms'] = random.sample(persistence_methods, random.randint(1, 2))
        
        return analysis
    
    def _detect_threats(self, analysis_result):
        """Detect threats based on analysis"""
        threat_info = {
            'threat_detected': False,
            'threat_type': None,
            'severity': 'low',
            'confidence': 0,
            'threat_family': None,
            'malware_names': []
        }
        
        # Check static analysis indicators
        static = analysis_result['static_analysis']
        behavioral = analysis_result['behavioral_analysis']
        
        threat_score = 0
        
        # High entropy indicates packing/encryption
        if static['entropy'] > 7.0:
            threat_score += 20
        
        # Suspicious strings
        if len(static['suspicious_strings']) > 2:
            threat_score += 30
        
        # Behavioral indicators
        if behavioral['network_connections'] > 3:
            threat_score += 25
        
        if behavioral['registry_modifications'] > 5:
            threat_score += 20
        
        if behavioral['persistence_mechanisms']:
            threat_score += 40
        
        if behavioral['service_installed']:
            threat_score += 35
        
        # Determine threat level
        if threat_score >= 70:
            threat_info.update({
                'threat_detected': True,
                'threat_type': random.choice(['trojan', 'ransomware', 'spyware']),
                'severity': 'critical',
                'confidence': random.randint(85, 95),
                'threat_family': random.choice(['Emotet', 'TrickBot', 'Ryuk', 'Cobalt Strike']),
                'malware_names': [f"Trojan.Generic.{random.randint(100000, 999999)}"]
            })
        elif threat_score >= 50:
            threat_info.update({
                'threat_detected': True,
                'threat_type': random.choice(['adware', 'potentially_unwanted']),
                'severity': 'medium',
                'confidence': random.randint(70, 84),
                'threat_family': 'Generic PUA',
                'malware_names': [f"PUA.Generic.{random.randint(10000, 99999)}"]
            })
        elif threat_score >= 30:
            threat_info.update({
                'threat_detected': True,
                'threat_type': 'suspicious',
                'severity': 'low',
                'confidence': random.randint(50, 69),
                'threat_family': 'Suspicious Activity',
                'malware_names': []
            })
        
        return threat_info
    
    def _detect_file_type(self, file_path):
        """Detect file type"""
        if not file_path:
            return 'unknown'
        
        extension = os.path.splitext(file_path)[1].lower()
        
        file_types = {
            '.exe': 'Windows Executable',
            '.dll': 'Dynamic Link Library',
            '.pdf': 'PDF Document',
            '.doc': 'Word Document',
            '.docx': 'Word Document',
            '.zip': 'ZIP Archive',
            '.rar': 'RAR Archive',
            '.js': 'JavaScript',
            '.vbs': 'VBScript',
            '.bat': 'Batch File',
            '.ps1': 'PowerShell Script'
        }
        
        return file_types.get(extension, 'Unknown File Type')
    
    def _generate_recommendations(self, analysis_result):
        """Generate security recommendations"""
        recommendations = []
        
        if analysis_result['threat_detected']:
            if analysis_result['severity'] == 'critical':
                recommendations.extend([
                    'IMMEDIATE: Quarantine the file immediately',
                    'IMMEDIATE: Scan all systems for similar threats',
                    'IMMEDIATE: Check for data exfiltration',
                    'IMMEDIATE: Reset credentials for affected systems'
                ])
            elif analysis_result['severity'] == 'medium':
                recommendations.extend([
                    'Quarantine the file for further analysis',
                    'Monitor system for unusual activity',
                    'Update antivirus signatures'
                ])
            else:
                recommendations.extend([
                    'Monitor the file behavior',
                    'Consider additional analysis if needed'
                ])
        else:
            recommendations.append('File appears to be clean - continue monitoring')
        
        # General recommendations
        recommendations.extend([
            'Regular system updates and patching',
            'Employee security awareness training',
            'Implement email security filters',
            'Deploy endpoint detection and response (EDR)'
        ])
        
        return recommendations
    
    def create_test_environment(self, scenario_type):
        """Create isolated test environment"""
        test_env = {
            'environment_id': f"TEST-{datetime.now().strftime('%Y%m%d%H%M%S')}",
            'scenario': scenario_type,
            'created_at': datetime.now(),
            'status': 'active',
            'network_isolation': True,
            'monitoring_enabled': True,
            'test_files': [],
            'simulated_attacks': []
        }
        
        # Create scenario-specific test files
        if scenario_type == 'malware_analysis':
            test_env['test_files'] = self._create_malware_samples()
        elif scenario_type == 'phishing_simulation':
            test_env['test_files'] = self._create_phishing_samples()
        elif scenario_type == 'exploit_testing':
            test_env['test_files'] = self._create_exploit_samples()
        
        return test_env
    
    def _create_malware_samples(self):
        """Create simulated malware samples for testing"""
        samples = []
        
        malware_types = ['trojan', 'ransomware', 'keylogger', 'backdoor']
        
        for i in range(5):
            sample = {
                'filename': f"sample_{i+1}.exe",
                'type': random.choice(malware_types),
                'size': random.randint(1024, 1024*1024),  # 1KB to 1MB
                'hash': hashlib.md5(f"sample_{i+1}".encode()).hexdigest(),
                'description': f"Simulated {random.choice(malware_types)} sample for testing"
            }
            samples.append(sample)
        
        return samples
    
    def _create_phishing_samples(self):
        """Create simulated phishing samples"""
        samples = []
        
        phishing_types = ['credential_harvesting', 'malware_delivery', 'business_email_compromise']
        
        for i in range(3):
            sample = {
                'filename': f"phishing_email_{i+1}.eml",
                'type': random.choice(phishing_types),
                'sender': f"attacker{i+1}@suspicious-domain.com",
                'subject': f"Urgent: Action Required - Sample {i+1}",
                'description': f"Simulated {random.choice(phishing_types)} email"
            }
            samples.append(sample)
        
        return samples
    
    def _create_exploit_samples(self):
        """Create simulated exploit samples"""
        samples = []
        
        exploit_types = ['buffer_overflow', 'sql_injection', 'xss_payload', 'command_injection']
        
        for i in range(4):
            sample = {
                'filename': f"exploit_{i+1}.py",
                'type': random.choice(exploit_types),
                'target': f"Vulnerable Application {i+1}",
                'cve': f"CVE-2024-{random.randint(1000, 9999)}",
                'description': f"Simulated {random.choice(exploit_types)} exploit"
            }
            samples.append(sample)
        
        return samples
    
    def get_sandbox_stats(self):
        """Get sandbox statistics"""
        total_analyses = len(self.analysis_results)
        threats_detected = len([r for r in self.analysis_results if r['threat_detected']])
        
        severity_counts = {}
        for result in self.analysis_results:
            if result['threat_detected']:
                severity = result['severity']
                severity_counts[severity] = severity_counts.get(severity, 0) + 1
        
        return {
            'total_analyses': total_analyses,
            'threats_detected': threats_detected,
            'clean_files': total_analyses - threats_detected,
            'detection_rate': f"{(threats_detected/total_analyses*100) if total_analyses > 0 else 0:.1f}%",
            'severity_distribution': severity_counts,
            'sandbox_uptime': '99.9%'
        }
    
    def cleanup_sandbox(self):
        """Clean up sandbox environment"""
        try:
            if os.path.exists(self.sandbox_dir):
                shutil.rmtree(self.sandbox_dir)
            return True
        except Exception as e:
            return False