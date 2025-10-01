import requests
import time
import json

BASE_URL = "http://localhost:5004"

def test_enterprise_login():
    """TC01: Enterprise Login Test"""
    data = {"email": "admin@traffic.com", "password": "admin123"}
    response = requests.post(f"{BASE_URL}/login", data=data, allow_redirects=False)
    print(f"TC01 - Enterprise Login: {'PASS' if response.status_code == 302 else 'FAIL'}")

def test_invalid_login():
    """TC02: Invalid Login Test"""
    data = {"email": "wrong@email.com", "password": "wrongpass"}
    response = requests.post(f"{BASE_URL}/login", data=data)
    print(f"TC02 - Invalid Login: {'PASS' if 'Invalid credentials' in response.text else 'FAIL'}")

def test_soc_dashboard():
    """TC03: SOC Dashboard Access"""
    session = requests.Session()
    login_data = {"email": "admin@traffic.com", "password": "admin123"}
    session.post(f"{BASE_URL}/login", data=login_data)
    
    response = session.get(f"{BASE_URL}/soc-dashboard")
    print(f"TC03 - SOC Dashboard: {'PASS' if response.status_code == 200 else 'FAIL'}")

def test_threat_simulation():
    """TC04: AI Threat Detection"""
    session = requests.Session()
    login_data = {"email": "admin@traffic.com", "password": "admin123"}
    session.post(f"{BASE_URL}/login", data=login_data)
    
    attack_data = {"type": "sql_injection"}
    response = session.post(f"{BASE_URL}/api/simulate-attack", 
                           json=attack_data,
                           headers={'Content-Type': 'application/json'})
    
    result = response.json()
    detected = result.get('detection_result', {}).get('threat_detected', False)
    print(f"TC04 - SQL Injection Detection: {'PASS' if detected else 'FAIL'}")

def test_threat_hunting():
    """TC05: Threat Hunting Interface"""
    session = requests.Session()
    login_data = {"email": "admin@traffic.com", "password": "admin123"}
    session.post(f"{BASE_URL}/login", data=login_data)
    
    response = session.get(f"{BASE_URL}/threat-hunting")
    print(f"TC05 - Threat Hunting: {'PASS' if response.status_code == 200 else 'FAIL'}")

def test_incident_response():
    """TC06: Incident Response System"""
    session = requests.Session()
    login_data = {"email": "admin@traffic.com", "password": "admin123"}
    session.post(f"{BASE_URL}/login", data=login_data)
    
    response = session.get(f"{BASE_URL}/incident-response")
    print(f"TC06 - Incident Response: {'PASS' if response.status_code == 200 else 'FAIL'}")

def test_hunt_api():
    """TC07: Threat Hunting API"""
    session = requests.Session()
    login_data = {"email": "admin@traffic.com", "password": "admin123"}
    session.post(f"{BASE_URL}/login", data=login_data)
    
    hunt_data = {"search_patterns": "' OR 1=1 --"}
    response = session.post(f"{BASE_URL}/api/hunt-threats",
                           json=hunt_data,
                           headers={'Content-Type': 'application/json'})
    
    print(f"TC07 - Hunt API: {'PASS' if response.status_code == 200 else 'FAIL'}")

def test_xss_detection():
    """TC08: XSS Attack Detection"""
    session = requests.Session()
    login_data = {"email": "admin@traffic.com", "password": "admin123"}
    session.post(f"{BASE_URL}/login", data=login_data)
    
    attack_data = {"type": "xss"}
    response = session.post(f"{BASE_URL}/api/simulate-attack",
                           json=attack_data,
                           headers={'Content-Type': 'application/json'})
    
    result = response.json()
    detected = result.get('detection_result', {}).get('threat_detected', False)
    print(f"TC08 - XSS Detection: {'PASS' if detected else 'FAIL'}")

def test_brute_force_detection():
    """TC09: Brute Force Detection"""
    session = requests.Session()
    login_data = {"email": "admin@traffic.com", "password": "admin123"}
    session.post(f"{BASE_URL}/login", data=login_data)
    
    attack_data = {"type": "brute_force"}
    response = session.post(f"{BASE_URL}/api/simulate-attack",
                           json=attack_data,
                           headers={'Content-Type': 'application/json'})
    
    result = response.json()
    detected = result.get('detection_result', {}).get('threat_detected', False)
    print(f"TC09 - Brute Force Detection: {'PASS' if detected else 'FAIL'}")

def test_registration():
    """TC10: User Registration"""
    data = {"email": f"test{int(time.time())}@test.com", "password": "test123"}
    response = requests.post(f"{BASE_URL}/register", data=data, allow_redirects=False)
    print(f"TC10 - Registration: {'PASS' if response.status_code == 302 else 'FAIL'}")

def run_enterprise_tests():
    print("Enterprise Security Platform - Test Suite")
    print("=" * 50)
    
    try:
        test_enterprise_login()
        test_invalid_login()
        test_soc_dashboard()
        test_threat_simulation()
        test_threat_hunting()
        test_incident_response()
        test_hunt_api()
        test_xss_detection()
        test_brute_force_detection()
        test_registration()
        
        print("\n" + "=" * 50)
        print("Enterprise Security Features Tested:")
        print("✓ AI-Powered Threat Detection")
        print("✓ Real-time Attack Simulation")
        print("✓ SOC Dashboard Functionality")
        print("✓ Threat Hunting Capabilities")
        print("✓ Incident Response System")
        print("✓ Multi-Attack Type Detection")
        print("✓ User Management System")
        
    except Exception as e:
        print(f"Error: {e}")
        print("Make sure the enterprise app is running on localhost:5004")

if __name__ == "__main__":
    run_enterprise_tests()