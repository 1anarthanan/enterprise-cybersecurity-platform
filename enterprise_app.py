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

# Enhanced Models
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
    
    # Real-time SOC metrics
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

@app.route('/api/analyze-traffic', methods=['POST'])
def analyze_traffic():
    """Real-time traffic analysis endpoint"""
    data = request.get_json()
    
    # AI-powered threat detection
    analysis = ai_detector.analyze_request(data)
    
    if analysis['is_malicious']:
        # Get geolocation
        location = geolocator.get_location(data.get('ip'))
        
        # Check threat intelligence
        reputation = threat_intel.check_ip_reputation(data.get('ip'))
        
        # Create security incident
        incident = create_security_incident(data, analysis, location, reputation)
        
        # Send real-time alerts
        alert_data = {
            'ip': data.get('ip'),
            'threat_type': analysis['threats'][0]['type'] if analysis['threats'] else 'unknown',
            'risk_score': analysis['risk_score'],
            'location': location,
            'reputation': reputation
        }
        
        siem.send_security_alert(alert_data, analysis.get('severity', 'HIGH'))
        
        return jsonify({
            'status': 'threat_detected',
            'incident_id': incident.incident_id,
            'analysis': analysis,
            'location': location,
            'reputation': reputation
        })
    
    return jsonify({
        'status': 'clean',
        'analysis': analysis
    })

@app.route('/api/hunt-threats', methods=['POST'])
def hunt_threats():
    """Proactive threat hunting endpoint"""
    query = request.get_json()
    
    results = {
        'indicators_found': [],
        'suspicious_patterns': [],
        'recommendations': []
    }
    
    # Search for IOCs
    if query.get('ip_address'):
        ip_report = threat_intel.generate_threat_report(query['ip_address'])
        results['indicators_found'].append(ip_report)
    
    # Pattern analysis
    if query.get('search_patterns'):
        patterns = ai_detector.analyze_request({'payload': query['search_patterns']})
        results['suspicious_patterns'] = patterns['threats']
    
    return jsonify(results)

@app.route('/api/update-incident/<incident_id>', methods=['POST'])
def update_incident(incident_id):
    """Update incident status and response actions"""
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

@app.route('/api/threat-intelligence')
def get_threat_intelligence():
    """Get latest threat intelligence data"""
    indicators = ThreatIntelligenceData.query.filter_by(is_active=True).limit(100).all()
    
    data = []
    for indicator in indicators:
        data.append({
            'indicator': indicator.indicator,
            'type': indicator.indicator_type,
            'threat_type': indicator.threat_type,
            'confidence': indicator.confidence,
            'source': indicator.source,
            'last_seen': indicator.last_seen.isoformat()
        })
    
    return jsonify(data)

@app.route('/api/simulate-attack', methods=['POST'])
def simulate_attack():
    """Simulate various attack scenarios for testing"""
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
    analysis_result = analyze_traffic_internal(request_data)
    
    return jsonify({
        'attack_simulated': attack_type,
        'request_data': request_data,
        'detection_result': analysis_result
    })

def analyze_traffic_internal(data):
    """Internal traffic analysis function"""
    analysis = ai_detector.analyze_request(data)
    
    if analysis['is_malicious']:
        location = geolocator.get_location(data.get('ip'))
        reputation = threat_intel.check_ip_reputation(data.get('ip'))
        incident = create_security_incident(data, analysis, location, reputation)
        
        return {
            'threat_detected': True,
            'incident_id': incident.incident_id,
            'risk_score': analysis['risk_score']
        }
    
    return {'threat_detected': False}

def create_security_incident(request_data, analysis, location, reputation):
    """Create new security incident"""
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
    """Determine incident severity based on risk score"""
    if risk_score >= 80:
        return 'CRITICAL'
    elif risk_score >= 60:
        return 'HIGH'
    elif risk_score >= 40:
        return 'MEDIUM'
    else:
        return 'LOW'

def calculate_avg_response_time():
    """Calculate average incident response time"""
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

@app.route('/logout')
def logout():
    session.clear()
    return redirect(url_for('home'))

if __name__ == '__main__':
    with app.app_context():
        db.create_all()
        
        # Create default admin user
        if not User.query.filter_by(email='soc@company.com').first():
            admin = User(
                email='soc@company.com',
                password_hash=generate_password_hash('SecureSOC123!'),
                role='soc_analyst',
                is_admin=True
            )
            db.session.add(admin)
            db.session.commit()
        
        # Update threat intelligence feeds
        threat_intel.update_threat_feeds()
    
    app.run(debug=True, host='0.0.0.0', port=5004)