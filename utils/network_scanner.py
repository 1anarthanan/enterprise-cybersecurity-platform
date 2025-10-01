import nmap
import socket
import requests
import json
from datetime import datetime

class NetworkScanner:
    def __init__(self):
        self.nm = nmap.PortScanner()
    
    def scan_network(self, network_range="192.168.1.0/24"):
        """Scan network for connected devices"""
        devices = []
        try:
            self.nm.scan(hosts=network_range, arguments='-sn')
            for host in self.nm.all_hosts():
                if self.nm[host].state() == 'up':
                    hostname = self.nm[host].hostname() or 'Unknown'
                    devices.append({
                        'ip': host,
                        'hostname': hostname,
                        'status': 'up',
                        'scan_time': datetime.now()
                    })
        except Exception as e:
            print(f"Scan error: {e}")
        return devices
    
    def port_scan(self, target_ip, ports="22,80,443,3389"):
        """Scan specific ports on target"""
        try:
            self.nm.scan(target_ip, ports)
            return self.nm[target_ip]['tcp'] if target_ip in self.nm.all_hosts() else {}
        except:
            return {}
    
    def detect_proxy(self, ip_address):
        """Detect if IP is using proxy/VPN"""
        proxy_indicators = []
        
        # Check against known proxy/VPN providers
        vpn_providers = ['nordvpn', 'expressvpn', 'surfshark', 'cyberghost']
        
        try:
            # Reverse DNS lookup
            hostname = socket.gethostbyaddr(ip_address)[0].lower()
            for provider in vpn_providers:
                if provider in hostname:
                    proxy_indicators.append(f"VPN Provider: {provider}")
        except:
            pass
        
        # Check for datacenter/hosting IPs
        try:
            response = requests.get(f"http://ip-api.com/json/{ip_address}", timeout=5)
            data = response.json()
            if data.get('org', '').lower() in ['amazon', 'google', 'microsoft', 'digitalocean']:
                proxy_indicators.append("Datacenter IP")
        except:
            pass
        
        return proxy_indicators