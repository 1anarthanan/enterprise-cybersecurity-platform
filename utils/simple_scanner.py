import socket
import subprocess
import requests
import json
from datetime import datetime
import threading

class NetworkScanner:
    def __init__(self):
        pass
    
    def scan_network(self, network_range="192.168.1"):
        """Simple network scan without nmap"""
        devices = []
        
        def ping_host(ip):
            try:
                result = subprocess.run(['ping', '-n', '1', '-w', '1000', ip], 
                                      capture_output=True, text=True)
                if result.returncode == 0:
                    hostname = self.get_hostname(ip)
                    devices.append({
                        'ip': ip,
                        'hostname': hostname,
                        'status': 'up',
                        'scan_time': datetime.now()
                    })
            except:
                pass
        
        threads = []
        for i in range(1, 255):
            ip = f"{network_range}.{i}"
            thread = threading.Thread(target=ping_host, args=(ip,))
            threads.append(thread)
            thread.start()
        
        for thread in threads:
            thread.join()
        
        return devices
    
    def get_hostname(self, ip):
        try:
            return socket.gethostbyaddr(ip)[0]
        except:
            return 'Unknown'
    
    def port_scan(self, target_ip, ports=[80, 443, 22, 3389, 21, 23]):
        """Simple port scan"""
        open_ports = {}
        for port in ports:
            try:
                sock = socket.socket(socket.AF_INET, socket.SOCK_STREAM)
                sock.settimeout(1)
                result = sock.connect_ex((target_ip, port))
                if result == 0:
                    open_ports[port] = {'state': 'open'}
                sock.close()
            except:
                pass
        return open_ports
    
    def detect_proxy(self, ip_address):
        """Simple proxy detection"""
        indicators = []
        
        try:
            hostname = socket.gethostbyaddr(ip_address)[0].lower()
            vpn_keywords = ['vpn', 'proxy', 'tunnel', 'anonymous']
            for keyword in vpn_keywords:
                if keyword in hostname:
                    indicators.append(f"VPN keyword in hostname: {keyword}")
        except:
            pass
        
        return indicators