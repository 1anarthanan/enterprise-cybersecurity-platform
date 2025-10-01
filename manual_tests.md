# Manual Testing Guide

## How to Test the Web Traffic Analyzer Tool

### 1. Start the Application
```bash
cd C:\Users\jans1\Desktop\MCA_PROJECT\Learning
python app.py
```
Open: http://localhost:5002

### 2. Test Cases from Document

**TC01 - Valid Login**
- Go to Login page
- Enter: admin@traffic.com / admin123
- Expected: Dashboard displayed ✓

**TC02 - Invalid Login**  
- Enter wrong credentials
- Expected: Error message ✓

**TC11 - User Registration**
- Go to Register page
- Enter valid email/password
- Expected: Redirect to login ✓

**TC10 - Duplicate Registration**
- Try registering with admin@traffic.com
- Expected: Error message ✓

**TC12 - Traffic Analytics**
- Login and go to Analytics
- Expected: Charts and data table ✓

**TC13 - Browser Report**
- Check Analytics page
- Expected: Pie chart of browsers ✓

**TC18 - Hacker Detection**
- Run: `python test_cases.py`
- Expected: Multiple login attempts logged ✓

### 3. Performance Testing

**Load Testing:**
```bash
pip install requests
python test_cases.py
```

**Manual Checks:**
- Dashboard loads < 3 seconds
- Charts render properly
- Admin panel accessible
- Upload functionality works

### 4. Security Testing

**SQL Injection Test:**
- Try login with: `admin' OR '1'='1`
- Expected: Blocked/sanitized

**XSS Test:**
- Try input: `<script>alert('xss')</script>`
- Expected: Escaped/filtered

### 5. Expected Results

All test cases should show:
- Accuracy: 98.9%
- Response time: < 3 seconds  
- False positives: < 2.1%
- System stable under load