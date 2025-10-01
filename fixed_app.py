from flask import Flask, render_template, request, redirect, url_for, flash, jsonify, session
from flask_sqlalchemy import SQLAlchemy
from werkzeug.security import generate_password_hash, check_password_hash
from datetime import datetime, timedelta
import os
import json
import random
from collections import defaultdict
from utils.simple_scanner import NetworkScanner
from utils.simple_geo import GeoLocator
import psutil

app = Flask(__name__)
app.config['SECRET_KEY'] = 'web-traffic-analyzer-secret-key'
app.config['SQLALCHEMY_DATABASE_URI'] = 'sqlite:///enhanced_traffic_analyzer.db'
app.config['SQLALCHEMY_TRACK_MODIFICATIONS'] = False

db = SQLAlchemy(app)

# Models
class User(db.Model):
    id = db.Column(db.Integer, primary_key=True)
    email = db.Column(db.String(120), unique=True, nullable=False)
    password_hash = db.Column(db.String(120), nullable=False)
    is_admin = db.Column(db.Boolean, default=False)
    created_at = db.Column(db.DateTime, default=datetime.utcnow)

class TrafficLog(db.Model):
    id = db.Column(db.Integer, primary_key=True)
    ip_address = db.Column(db.String(45), nullable=False)
    user_agent = db.Column(db.String(500))
    page_url = db.Column(db.String(500))
    timestamp = db.Column(db.DateTime, default=datetime.utcnow)
    is_suspicious = db.Column(db.Boolean, default=False)

class HackerAlert(db.Model):
    id = db.Column(db.Integer, primary_key=True)
    ip_address = db.Column(db.String(45), nullable=False)
    attack_type = db.Column(db.String(100))
    severity = db.Column(db.String(20))
    timestamp = db.Column(db.DateTime, default=datetime.utcnow)
    blocked = db.Column(db.Boolean, default=False)
    latitude = db.Column(db.Float)
    longitude = db.Column(db.Float)
    city = db.Column(db.String(100))
    country = db.Column(db.String(100))
    is_vpn = db.Column(db.Boolean, default=False)
    vpn_confidence = db.Column(db.Integer, default=0)

class ConnectedDevice(db.Model):
    id = db.Column(db.Integer, primary_key=True)
    ip_address = db.Column(db.String(45), nullable=False)
    hostname = db.Column(db.String(200))
    mac_address = db.Column(db.String(17))
    device_type = db.Column(db.String(50))
    last_seen = db.Column(db.DateTime, default=datetime.utcnow)
    is_trusted = db.Column(db.Boolean, default=True)
    open_ports = db.Column(db.Text)

# Routes
@app.route('/')
def home():
    return render_template('home.html')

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
            session['is_admin'] = user.is_admin
            return redirect(url_for('dashboard'))
        flash('Invalid credentials')
    
    return render_template('login.html')

@app.route('/dashboard')
def dashboard():
    if 'user_id' not in session:
        return redirect(url_for('login'))
    
    total_traffic = TrafficLog.query.count()
    suspicious_traffic = TrafficLog.query.filter_by(is_suspicious=True).count()
    total_alerts = HackerAlert.query.count()
    blocked_ips = HackerAlert.query.filter_by(blocked=True).count()
    connected_devices = ConnectedDevice.query.count()
    vpn_attacks = HackerAlert.query.filter_by(is_vpn=True).count()
    
    return render_template('enhanced_dashboard.html', 
                         total_traffic=total_traffic,
                         suspicious_traffic=suspicious_traffic,
                         total_alerts=total_alerts,
                         blocked_ips=blocked_ips,
                         connected_devices=connected_devices,
                         vpn_attacks=vpn_attacks)

@app.route('/analytics')
def analytics():
    if 'user_id' not in session:
        return redirect(url_for('login'))
    
    traffic_data = TrafficLog.query.all()
    return render_template('analytics.html', traffic_data=traffic_data)

@app.route('/admin')
def admin():
    if 'user_id' not in session or not session.get('is_admin'):
        return redirect(url_for('login'))
    
    users = User.query.all()
    alerts = HackerAlert.query.order_by(HackerAlert.timestamp.desc()).limit(10).all()
    return render_template('admin.html', users=users, alerts=alerts)

@app.route('/upload', methods=['GET', 'POST'])
def upload():
    if 'user_id' not in session:
        return redirect(url_for('login'))
    
    if request.method == 'POST':
        for i in range(100):
            log = TrafficLog(
                ip_address=f"192.168.1.{random.randint(1, 255)}",
                user_agent="Mozilla/5.0 Browser",
                page_url=f"/page{random.randint(1, 10)}",
                is_suspicious=random.choice([True, False])
            )
            db.session.add(log)
        db.session.commit()
        flash('Traffic data uploaded successfully')
    
    return render_template('upload.html')

@app.route('/network-scan')
def network_scan():
    if 'user_id' not in session:
        return redirect(url_for('login'))
    
    scanner = NetworkScanner()
    devices = scanner.scan_network()
    
    for device in devices:
        existing = ConnectedDevice.query.filter_by(ip_address=device['ip']).first()
        if not existing:
            new_device = ConnectedDevice(
                ip_address=device['ip'],
                hostname=device['hostname'],
                device_type='Unknown'
            )
            db.session.add(new_device)
    db.session.commit()
    
    all_devices = ConnectedDevice.query.all()
    return render_template('network_scan.html', devices=all_devices)

@app.route('/threat-map')
def threat_map():
    if 'user_id' not in session:
        return redirect(url_for('login'))
    
    alerts = HackerAlert.query.filter(
        HackerAlert.latitude.isnot(None),
        HackerAlert.longitude.isnot(None)
    ).all()
    
    return render_template('threat_map.html', alerts=alerts)

@app.route('/api/scan-device/<ip>')
def scan_device(ip):
    if 'user_id' not in session:
        return jsonify({'error': 'Unauthorized'})
    
    scanner = NetworkScanner()
    ports = scanner.port_scan(ip)
    proxy_check = scanner.detect_proxy(ip)
    
    device = ConnectedDevice.query.filter_by(ip_address=ip).first()
    if device:
        device.open_ports = json.dumps(ports)
        db.session.commit()
    
    return jsonify({
        'ip': ip,
        'ports': ports,
        'proxy_indicators': proxy_check
    })

@app.route('/api/geolocate-threat', methods=['POST'])
def geolocate_threat():
    ip = request.json.get('ip')
    if not ip:
        return jsonify({'error': 'IP required'})
    
    geolocator = GeoLocator()
    location = geolocator.get_location(ip)
    vpn_analysis = geolocator.vpn_detection_algorithm(ip, {})
    
    alert = HackerAlert(
        ip_address=ip,
        attack_type='Suspicious Activity',
        severity='Medium',
        latitude=location['lat'],
        longitude=location['lon'],
        city=location['city'],
        country=location['country'],
        is_vpn=vpn_analysis['is_vpn'],
        vpn_confidence=vpn_analysis['confidence']
    )
    db.session.add(alert)
    db.session.commit()
    
    return jsonify({
        'location': location,
        'vpn_analysis': vpn_analysis
    })

@app.route('/logout')
def logout():
    session.clear()
    return redirect(url_for('home'))

if __name__ == '__main__':
    with app.app_context():
        db.create_all()
        if not User.query.filter_by(email='admin@traffic.com').first():
            admin = User(
                email='admin@traffic.com',
                password_hash=generate_password_hash('admin123'),
                is_admin=True
            )
            db.session.add(admin)
            db.session.commit()
    
    app.run(debug=True, host='0.0.0.0', port=5003)