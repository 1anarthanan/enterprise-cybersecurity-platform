// Traffic Chart
const ctx = document.getElementById('trafficChart');
if (ctx) {
    new Chart(ctx, {
        type: 'line',
        data: {
            labels: ['Mon', 'Tue', 'Wed', 'Thu', 'Fri', 'Sat', 'Sun'],
            datasets: [{
                label: 'Normal Traffic',
                data: [1200, 1900, 3000, 5000, 2000, 3000, 4500],
                borderColor: '#28a745',
                backgroundColor: 'rgba(40, 167, 69, 0.1)'
            }, {
                label: 'Suspicious Traffic',
                data: [65, 59, 80, 81, 56, 55, 40],
                borderColor: '#dc3545',
                backgroundColor: 'rgba(220, 53, 69, 0.1)'
            }]
        }
    });
}

// Browser Chart
const browserCtx = document.getElementById('browserChart');
if (browserCtx) {
    new Chart(browserCtx, {
        type: 'pie',
        data: {
            labels: ['Chrome', 'Firefox', 'Safari', 'Edge', 'Other'],
            datasets: [{
                data: [45, 25, 15, 10, 5],
                backgroundColor: ['#007bff', '#ff6384', '#36a2eb', '#ffce56', '#4bc0c0']
            }]
        }
    });
}

// Attack Chart
const attackCtx = document.getElementById('attackChart');
if (attackCtx) {
    new Chart(attackCtx, {
        type: 'doughnut',
        data: {
            labels: ['SQL Injection', 'DDoS', 'Brute Force', 'XSS'],
            datasets: [{
                data: [30, 25, 25, 20],
                backgroundColor: ['#dc3545', '#ffc107', '#fd7e14', '#e83e8c']
            }]
        }
    });
}