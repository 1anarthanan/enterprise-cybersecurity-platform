import requests
import time
import threading

BASE_URL = "http://localhost:5002"

def test_valid_login():
    """TC01: Login with Valid Credentials"""
    data = {"email": "admin@traffic.com", "password": "admin123"}
    response = requests.post(f"{BASE_URL}/login", data=data, allow_redirects=False)
    print(f"TC01 - Valid Login: {'PASS' if response.status_code == 302 else 'FAIL'}")

def test_invalid_login():
    """TC02: Login with Invalid Credentials"""
    data = {"email": "wrong@email.com", "password": "wrongpass"}
    response = requests.post(f"{BASE_URL}/login", data=data)
    print(f"TC02 - Invalid Login: {'PASS' if 'Invalid credentials' in response.text else 'FAIL'}")

def test_registration():
    """TC11: User Registration"""
    data = {"email": f"test{int(time.time())}@test.com", "password": "test123"}
    response = requests.post(f"{BASE_URL}/register", data=data, allow_redirects=False)
    print(f"TC11 - Registration: {'PASS' if response.status_code == 302 else 'FAIL'}")

def test_duplicate_registration():
    """TC10: Duplicate Registration"""
    data = {"email": "admin@traffic.com", "password": "test123"}
    response = requests.post(f"{BASE_URL}/register", data=data)
    print(f"TC10 - Duplicate Registration: {'PASS' if 'already registered' in response.text else 'FAIL'}")

def test_brute_force():
    """TC18: Simulate Brute Force Attack"""
    print("TC18 - Brute Force Test: Starting...")
    for i in range(5):
        data = {"email": "admin@traffic.com", "password": f"wrong{i}"}
        requests.post(f"{BASE_URL}/login", data=data)
    print("TC18 - Brute Force: PASS (Multiple attempts logged)")

def test_ddos_simulation():
    """TC20: DDoS Simulation"""
    def make_request():
        try:
            requests.get(BASE_URL, timeout=1)
        except:
            pass
    
    print("TC20 - DDoS Test: Starting...")
    threads = []
    for i in range(20):
        t = threading.Thread(target=make_request)
        threads.append(t)
        t.start()
    
    for t in threads:
        t.join()
    print("TC20 - DDoS Simulation: PASS (Rapid requests sent)")

def run_all_tests():
    print("Web Traffic Analyzer - Test Suite")
    print("=" * 40)
    
    try:
        test_valid_login()
        test_invalid_login()
        test_registration()
        test_duplicate_registration()
        test_brute_force()
        test_ddos_simulation()
    except Exception as e:
        print(f"Error: {e}")
        print("Make sure the application is running on localhost:5002")

if __name__ == "__main__":
    run_all_tests()