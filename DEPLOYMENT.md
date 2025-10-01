# Deployment Guide

## Quick Deployment

### Local Development
```bash
# Clone repository
git clone https://github.com/yourusername/enterprise-cybersecurity-platform.git
cd enterprise-cybersecurity-platform

# Install dependencies
pip install -r requirements.txt

# Run application
python working_enterprise.py
```

Access at: http://localhost:5004
Login: admin@traffic.com / admin123

### Windows Quick Start
```batch
# Run the setup script
setup_git.bat

# Or run directly
run_working.bat
```

## Production Deployment

### Docker Deployment
```dockerfile
# Build image
docker build -t cybersecurity-platform .

# Run container
docker run -p 5004:5004 -v $(pwd)/instance:/app/instance cybersecurity-platform
```

### Docker Compose
```yaml
version: '3.8'
services:
  app:
    build: .
    ports:
      - "5004:5004"
    volumes:
      - ./instance:/app/instance
      - ./static/uploads:/app/static/uploads
    environment:
      - FLASK_ENV=production
      - SECRET_KEY=your-secret-key
```

### Kubernetes Deployment
```yaml
apiVersion: apps/v1
kind: Deployment
metadata:
  name: cybersecurity-platform
spec:
  replicas: 3
  selector:
    matchLabels:
      app: cybersecurity-platform
  template:
    metadata:
      labels:
        app: cybersecurity-platform
    spec:
      containers:
      - name: app
        image: cybersecurity-platform:latest
        ports:
        - containerPort: 5004
        env:
        - name: FLASK_ENV
          value: "production"
---
apiVersion: v1
kind: Service
metadata:
  name: cybersecurity-platform-service
spec:
  selector:
    app: cybersecurity-platform
  ports:
  - port: 80
    targetPort: 5004
  type: LoadBalancer
```

## Environment Configuration

### Development
```python
DEBUG = True
DATABASE_URL = 'sqlite:///instance/enterprise_security.db'
SECRET_KEY = 'dev-secret-key'
```

### Production
```python
DEBUG = False
DATABASE_URL = 'postgresql://user:pass@localhost/cybersecurity'
SECRET_KEY = os.environ.get('SECRET_KEY')
REDIS_URL = 'redis://localhost:6379'
```

## Security Hardening

### SSL/TLS Configuration
```nginx
server {
    listen 443 ssl;
    server_name your-domain.com;
    
    ssl_certificate /path/to/cert.pem;
    ssl_certificate_key /path/to/key.pem;
    
    location / {
        proxy_pass http://localhost:5004;
        proxy_set_header Host $host;
        proxy_set_header X-Real-IP $remote_addr;
    }
}
```

### Firewall Rules
```bash
# Allow only necessary ports
ufw allow 22/tcp    # SSH
ufw allow 80/tcp    # HTTP
ufw allow 443/tcp   # HTTPS
ufw deny 5004/tcp   # Block direct app access
ufw enable
```

## Database Setup

### SQLite (Development)
```python
# Automatic setup - no configuration needed
# Database created in instance/ directory
```

### PostgreSQL (Production)
```sql
-- Create database
CREATE DATABASE cybersecurity_platform;
CREATE USER cybersec_user WITH PASSWORD 'secure_password';
GRANT ALL PRIVILEGES ON DATABASE cybersecurity_platform TO cybersec_user;

-- Update connection string
DATABASE_URL = 'postgresql://cybersec_user:secure_password@localhost/cybersecurity_platform'
```

## Monitoring Setup

### Application Monitoring
```python
# Add to working_enterprise.py
from flask import Flask
import logging
from logging.handlers import RotatingFileHandler

app = Flask(__name__)

# Setup logging
if not app.debug:
    file_handler = RotatingFileHandler('logs/cybersecurity.log', maxBytes=10240, backupCount=10)
    file_handler.setFormatter(logging.Formatter(
        '%(asctime)s %(levelname)s: %(message)s [in %(pathname)s:%(lineno)d]'
    ))
    file_handler.setLevel(logging.INFO)
    app.logger.addHandler(file_handler)
```

### System Monitoring
```bash
# Install monitoring tools
pip install prometheus-flask-exporter

# Add metrics endpoint
from prometheus_flask_exporter import PrometheusMetrics
metrics = PrometheusMetrics(app)
```

## Backup Strategy

### Database Backup
```bash
#!/bin/bash
# backup_db.sh
DATE=$(date +%Y%m%d_%H%M%S)
sqlite3 instance/enterprise_security.db ".backup backup_${DATE}.db"
aws s3 cp backup_${DATE}.db s3://your-backup-bucket/
```

### File Backup
```bash
#!/bin/bash
# backup_files.sh
tar -czf backup_$(date +%Y%m%d).tar.gz static/uploads/ instance/
aws s3 cp backup_$(date +%Y%m%d).tar.gz s3://your-backup-bucket/
```

## Performance Optimization

### Caching
```python
from flask_caching import Cache

cache = Cache(app, config={'CACHE_TYPE': 'redis'})

@app.route('/dashboard')
@cache.cached(timeout=300)
def dashboard():
    return render_template('dashboard.html')
```

### Database Optimization
```sql
-- Add indexes for better performance
CREATE INDEX idx_traffic_logs_timestamp ON traffic_logs(timestamp);
CREATE INDEX idx_traffic_logs_ip ON traffic_logs(ip_address);
CREATE INDEX idx_incidents_status ON incidents(status);
```

## Scaling Considerations

### Horizontal Scaling
- Use load balancer (nginx, HAProxy)
- Implement session storage (Redis)
- Database connection pooling
- Stateless application design

### Vertical Scaling
- Increase server resources
- Optimize database queries
- Implement caching layers
- Use CDN for static assets

## Troubleshooting

### Common Issues
1. **Port 5004 already in use**
   ```bash
   netstat -ano | findstr :5004
   taskkill /PID <process_id> /F
   ```

2. **Database connection errors**
   ```bash
   # Check database file permissions
   ls -la instance/
   # Recreate database if corrupted
   rm instance/enterprise_security.db
   python working_enterprise.py
   ```

3. **Module import errors**
   ```bash
   # Install missing dependencies
   pip install -r requirements.txt
   # Check Python path
   echo $PYTHONPATH
   ```

### Log Analysis
```bash
# Check application logs
tail -f logs/cybersecurity.log

# Check system logs
journalctl -u cybersecurity-platform -f

# Check error patterns
grep "ERROR" logs/cybersecurity.log | tail -20
```

## Health Checks

### Application Health
```python
@app.route('/health')
def health_check():
    try:
        # Check database connection
        db.session.execute('SELECT 1')
        return {'status': 'healthy', 'timestamp': datetime.utcnow()}
    except Exception as e:
        return {'status': 'unhealthy', 'error': str(e)}, 500
```

### System Health
```bash
#!/bin/bash
# health_check.sh
curl -f http://localhost:5004/health || exit 1
ps aux | grep python | grep working_enterprise || exit 1
df -h | awk '$5 > 90 {exit 1}' || exit 1
```

## Maintenance

### Regular Tasks
- Update dependencies monthly
- Rotate logs weekly
- Backup database daily
- Security scan weekly
- Performance review monthly

### Update Process
```bash
# 1. Backup current version
cp -r /app /app_backup

# 2. Pull latest changes
git pull origin main

# 3. Update dependencies
pip install -r requirements.txt

# 4. Run tests
python enterprise_test_cases.py

# 5. Restart application
systemctl restart cybersecurity-platform
```