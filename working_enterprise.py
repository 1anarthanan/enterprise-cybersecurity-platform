from flask import Flask, render_template, request, redirect, url_for, flash, jsonify, session
from flask_sqlalchemy import SQLAlchemy
from werkzeug.security import generate_password_hash, check_password_hash
from datetime import datetime, timedelta
import os
import json
import random
from utils.ai_threat_detector import AIThreatDetector
from utils.siem_integration import SIEMIntegration
from utils.threat_intelligence import ThreatIntelligence
from utils.simple_scanner import NetworkScanner
from utils.simple_geo import GeoLocator
from utils.darkweb_monitor import DarkWebMonitor
from utils.penetration_tester import PenetrationTester
from utils.security_sandbox import SecuritySandbox

app = Flask(__name__)
app.config['SECRET_KEY'] = 'enterprise-security-platform'
app.config['SQLALCHEMY_DATABASE_URI'] = 'sqlite:///enterprise_security.db'
app.config['SQLALCHEMY_TRACK_MODIFICATIONS'] = False

db = SQLAlchemy(app)

# Initialize security engines
ai_detector = AIThreatDetector()
siem = SIEMIntegration()
threat_intel = ThreatIntelligence()
scanner = NetworkScanner()
geolocator = GeoLocator()
darkweb_monitor = DarkWebMonitor()
pen_tester = PenetrationTester()
sandbox = SecuritySandbox()

# Models
class SecurityIncident(db.Model):
    id = db.Column(db.Integer, primary_key=True)
    incident_id = db.Column(db.String(50), unique=True, nullable=False)
    source_ip = db.Column(db.String(45), nullable=False)
    threat_type = db.Column(db.String(100), nullable=False)
    severity = db.Column(db.String(20), nullable=False)
    risk_score = db.Column(db.Integer, nullable=False)
    status = db.Column(db.String(20), default='OPEN')
    detection_time = db.Column(db.DateTime, default=datetime.utcnow)
    response_time = db.Column(db.DateTime)
    analyst_assigned = db.Column(db.String(100))
    mitigation_actions = db.Column(db.Text)
    forensic_data = db.Column(db.Text)

class ThreatIntelligenceData(db.Model):
    id = db.Column(db.Integer, primary_key=True)
    indicator = db.Column(db.String(200), nullable=False)
    indicator_type = db.Column(db.String(50), nullable=False)
    threat_type = db.Column(db.String(100))
    confidence = db.Column(db.Integer)
    source = db.Column(db.String(100))
    first_seen = db.Column(db.DateTime, default=datetime.utcnow)
    last_seen = db.Column(db.DateTime, default=datetime.utcnow)
    is_active = db.Column(db.Boolean, default=True)

class User(db.Model):
    id = db.Column(db.Integer, primary_key=True)
    email = db.Column(db.String(120), unique=True, nullable=False)
    password_hash = db.Column(db.String(120), nullable=False)
    role = db.Column(db.String(50), default='analyst')
    is_admin = db.Column(db.Boolean, default=False)
    created_at = db.Column(db.DateTime, default=datetime.utcnow)

# Routes
@app.route('/')
def home():
    return render_template('enterprise_home.html')

@app.route('/register', methods=['GET', 'POST'])
def register():
    if request.method == 'POST':
        email = request.form['email']
        password = request.form['password']
        
        if User.query.filter_by(email=email).first():
            flash('Email already registered')
            return render_template('register.html')
        
        user = User(email=email, password_hash=generate_password_hash(password))
        db.session.add(user)
        db.session.commit()
        flash('Registration successful')
        return redirect(url_for('login'))
    
    return render_template('register.html')

@app.route('/login', methods=['GET', 'POST'])
def login():
    if request.method == 'POST':
        email = request.form['email']
        password = request.form['password']
        user = User.query.filter_by(email=email).first()
        
        if user and check_password_hash(user.password_hash, password):
            session['user_id'] = user.id
            session['role'] = user.role
            session['is_admin'] = user.is_admin
            return redirect(url_for('soc_dashboard'))
        flash('Invalid credentials')
    
    return render_template('login.html')

@app.route('/soc-dashboard')
def soc_dashboard():
    if 'user_id' not in session:
        return redirect(url_for('login'))
    
    open_incidents = SecurityIncident.query.filter_by(status='OPEN').count()
    critical_incidents = SecurityIncident.query.filter_by(severity='CRITICAL', status='OPEN').count()
    avg_response_time = calculate_avg_response_time()
    threat_intel_indicators = ThreatIntelligenceData.query.filter_by(is_active=True).count()
    
    recent_incidents = SecurityIncident.query.order_by(
        SecurityIncident.detection_time.desc()
    ).limit(10).all()
    
    return render_template('soc_dashboard.html',
                         open_incidents=open_incidents,
                         critical_incidents=critical_incidents,
                         avg_response_time=avg_response_time,
                         threat_intel_indicators=threat_intel_indicators,
                         recent_incidents=recent_incidents)

@app.route('/threat-hunting')
def threat_hunting():
    if 'user_id' not in session:
        return redirect(url_for('login'))
    return render_template('threat_hunting.html')

@app.route('/incident-response')
def incident_response():
    if 'user_id' not in session:
        return redirect(url_for('login'))
    
    incidents = SecurityIncident.query.order_by(
        SecurityIncident.detection_time.desc()
    ).all()
    
    return render_template('incident_response.html', incidents=incidents)

@app.route('/api/simulate-attack', methods=['POST'])
def simulate_attack():
    attack_type = request.get_json().get('type', 'sql_injection')
    
    simulated_requests = {
        'sql_injection': {
            'ip': f"192.168.1.{random.randint(100, 200)}",
            'payload': "' OR 1=1 --",
            'user_agent': 'Mozilla/5.0 (Attack Tool)',
            'url': '/login'
        },
        'xss': {
            'ip': f"10.0.0.{random.randint(100, 200)}",
            'payload': '<script>alert("XSS")</script>',
            'user_agent': 'Mozilla/5.0 (Malicious Browser)',
            'url': '/search'
        },
        'brute_force': {
            'ip': f"172.16.0.{random.randint(100, 200)}",
            'payload': 'admin:password123',
            'user_agent': 'Hydra/8.6',
            'url': '/login'
        }
    }
    
    request_data = simulated_requests.get(attack_type, simulated_requests['sql_injection'])
    
    # Process through detection pipeline
    analysis = ai_detector.analyze_request(request_data)
    
    if analysis['is_malicious']:
        location = geolocator.get_location(request_data.get('ip'))
        reputation = threat_intel.check_ip_reputation(request_data.get('ip'))
        incident = create_security_incident(request_data, analysis, location, reputation)
        
        return jsonify({
            'attack_simulated': attack_type,
            'request_data': request_data,
            'detection_result': {
                'threat_detected': True,
                'incident_id': incident.incident_id,
                'risk_score': analysis['risk_score']
            }
        })
    
    return jsonify({
        'attack_simulated': attack_type,
        'request_data': request_data,
        'detection_result': {'threat_detected': False}
    })

@app.route('/api/hunt-threats', methods=['POST'])
def hunt_threats():
    query = request.get_json()
    
    results = {
        'indicators_found': [],
        'suspicious_patterns': [],
        'recommendations': []
    }
    
    if query.get('ip_address'):
        ip_report = threat_intel.generate_threat_report(query['ip_address'])
        results['indicators_found'].append(ip_report)
    
    if query.get('search_patterns'):
        patterns = ai_detector.analyze_request({'payload': query['search_patterns']})
        results['suspicious_patterns'] = patterns['threats']
    
    return jsonify(results)

@app.route('/api/update-incident/<incident_id>', methods=['POST'])
def update_incident(incident_id):
    data = request.get_json()
    
    incident = SecurityIncident.query.filter_by(incident_id=incident_id).first()
    if incident:
        incident.status = data.get('status', incident.status)
        incident.analyst_assigned = data.get('analyst', incident.analyst_assigned)
        incident.mitigation_actions = data.get('actions', incident.mitigation_actions)
        
        if data.get('status') == 'RESOLVED':
            incident.response_time = datetime.utcnow()
        
        db.session.commit()
        return jsonify({'status': 'updated'})
    
    return jsonify({'error': 'Incident not found'}), 404

def create_security_incident(request_data, analysis, location, reputation):
    incident_id = f"INC-{datetime.now().strftime('%Y%m%d-%H%M%S')}-{random.randint(1000, 9999)}"
    
    incident = SecurityIncident(
        incident_id=incident_id,
        source_ip=request_data.get('ip'),
        threat_type=analysis['threats'][0]['type'] if analysis['threats'] else 'unknown',
        severity=determine_severity(analysis['risk_score']),
        risk_score=analysis['risk_score'],
        forensic_data=json.dumps({
            'request_data': request_data,
            'analysis': analysis,
            'location': location,
            'reputation': reputation
        })
    )
    
    db.session.add(incident)
    db.session.commit()
    return incident

def determine_severity(risk_score):
    if risk_score >= 80:
        return 'CRITICAL'
    elif risk_score >= 60:
        return 'HIGH'
    elif risk_score >= 40:
        return 'MEDIUM'
    else:
        return 'LOW'

def calculate_avg_response_time():
    resolved_incidents = SecurityIncident.query.filter(
        SecurityIncident.response_time.isnot(None)
    ).all()
    
    if not resolved_incidents:
        return "N/A"
    
    total_time = sum([
        (incident.response_time - incident.detection_time).total_seconds()
        for incident in resolved_incidents
    ])
    
    avg_seconds = total_time / len(resolved_incidents)
    avg_minutes = avg_seconds / 60
    
    return f"{avg_minutes:.1f} min"

@app.route('/dark-web-monitoring')
def dark_web_monitoring():
    if 'user_id' not in session:
        return redirect(url_for('login'))
    
    stats = darkweb_monitor.get_monitoring_stats()
    return render_template('darkweb_monitoring.html', stats=stats)

@app.route('/penetration-testing')
def penetration_testing():
    if 'user_id' not in session:
        return redirect(url_for('login'))
    
    return render_template('penetration_testing.html')

@app.route('/security-sandbox')
def security_sandbox():
    if 'user_id' not in session:
        return redirect(url_for('login'))
    
    stats = sandbox.get_sandbox_stats()
    return render_template('security_sandbox.html', stats=stats)

@app.route('/api/add-monitored-asset', methods=['POST'])
def add_monitored_asset():
    data = request.get_json()
    asset_id = darkweb_monitor.add_monitored_asset(
        data['type'], data['value'], data['organization']
    )
    return jsonify({'asset_id': asset_id, 'status': 'added'})

@app.route('/api/scan-dark-web', methods=['POST'])
def scan_dark_web():
    data = request.get_json()
    asset_id = data.get('asset_id')
    
    findings = darkweb_monitor.scan_dark_web(asset_id)
    
    return jsonify({
        'findings': findings,
        'scan_completed': True,
        'timestamp': datetime.now().isoformat()
    })

@app.route('/api/penetration-scan', methods=['POST'])
def penetration_scan():
    data = request.get_json()
    scan_type = data.get('type', 'network')
    target = data.get('target')
    
    if scan_type == 'network':
        results = pen_tester.network_scan(target)
    elif scan_type == 'web':
        results = pen_tester.web_application_scan(target)
    else:
        return jsonify({'error': 'Invalid scan type'}), 400
    
    # Generate executive report
    exec_report = pen_tester.generate_executive_report(results)
    
    return jsonify({
        'scan_results': results,
        'executive_report': exec_report
    })

@app.route('/api/sandbox-analyze', methods=['POST'])
def sandbox_analyze():
    data = request.get_json()
    file_path = data.get('file_path', 'suspicious_file.exe')
    file_content = data.get('file_content')
    
    analysis_result = sandbox.analyze_file(file_path, file_content)
    
    return jsonify(analysis_result)

@app.route('/api/create-test-environment', methods=['POST'])
def create_test_environment():
    data = request.get_json()
    scenario = data.get('scenario', 'malware_analysis')
    
    test_env = sandbox.create_test_environment(scenario)
    
    return jsonify(test_env)

@app.route('/logout')
def logout():
    session.clear()
    return redirect(url_for('home'))

if __name__ == '__main__':
    with app.app_context():
        db.create_all()
        
        # Create default users
        if not User.query.filter_by(email='soc@company.com').first():
            admin = User(
                email='soc@company.com',
                password_hash=generate_password_hash('SecureSOC123!'),
                role='soc_analyst',
                is_admin=True
            )
            db.session.add(admin)
        
        if not User.query.filter_by(email='admin@traffic.com').first():
            admin2 = User(
                email='admin@traffic.com',
                password_hash=generate_password_hash('admin123'),
                role='admin',
                is_admin=True
            )
            db.session.add(admin2)
        
        db.session.commit()
        
        threat_intel.update_threat_feeds()
    
    app.run(debug=True, host='0.0.0.0', port=5004)