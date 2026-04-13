// ===== DASHBOARD FUNCTIONALITY WITH REAL-TIME UPDATES =====

let dashboardCharts = {};
let healthSimulationInterval = null;

// Initialize dashboard when DOM is loaded
document.addEventListener('DOMContentLoaded', function() {
    if (window.location.pathname === '/' || window.location.pathname.includes('dashboard')) {
        initializeDashboard();
    }
});

function initializeDashboard() {
    console.log('📊 Initializing Dashboard');
    
    // Initialize charts
    initializeHealthCharts();
    
    // Set up real-time updates
    setupDashboardUpdates();
    
    // Initialize interactive elements
    setupInteractiveElements();
    
    // Load initial data
    loadDashboardData();
}

// ===== CHART INITIALIZATION =====

function initializeHealthCharts() {
    // Heart Rate Chart
    const heartRateCanvas = document.getElementById('heartRateChart');
    if (heartRateCanvas) {
        dashboardCharts.heartRate = new Chart(heartRateCanvas, {
            type: 'line',
            data: {
                labels: [],
                datasets: [{
                    label: 'Heart Rate (BPM)',
                    data: [],
                    borderColor: 'rgba(96, 165, 250, 1)',
                    backgroundColor: 'rgba(96, 165, 250, 0.1)',
                    borderWidth: 3,
                    fill: true,
                    tension: 0.4,
                    pointBackgroundColor: 'rgba(96, 165, 250, 1)',
                    pointBorderColor: '#ffffff',
                    pointBorderWidth: 2,
                    pointRadius: 5
                }]
            },
            options: {
                responsive: true,
                maintainAspectRatio: false,
                plugins: {
                    legend: {
                        labels: {
                            color: '#ffffff'
                        }
                    }
                },
                scales: {
                    x: {
                        ticks: { color: 'rgba(255, 255, 255, 0.8)' },
                        grid: { color: 'rgba(255, 255, 255, 0.1)' }
                    },
                    y: {
                        ticks: { color: 'rgba(255, 255, 255, 0.8)' },
                        grid: { color: 'rgba(255, 255, 255, 0.1)' },
                        min: 50,
                        max: 120
                    }
                }
            }
        });
    }
    
    // Activity Chart (Steps)
    const activityCanvas = document.getElementById('activityChart');
    if (activityCanvas) {
        dashboardCharts.activity = new Chart(activityCanvas, {
            type: 'bar',
            data: {
                labels: [],
                datasets: [{
                    label: 'Daily Steps',
                    data: [],
                    backgroundColor: 'rgba(16, 185, 129, 0.8)',
                    borderColor: 'rgba(16, 185, 129, 1)',
                    borderWidth: 1,
                    borderRadius: 8
                }]
            },
            options: {
                responsive: true,
                maintainAspectRatio: false,
                plugins: {
                    legend: {
                        labels: {
                            color: '#ffffff'
                        }
                    }
                },
                scales: {
                    x: {
                        ticks: { color: 'rgba(255, 255, 255, 0.8)' },
                        grid: { color: 'rgba(255, 255, 255, 0.1)' }
                    },
                    y: {
                        ticks: { color: 'rgba(255, 255, 255, 0.8)' },
                        grid: { color: 'rgba(255, 255, 255, 0.1)' },
                        beginAtZero: true
                    }
                }
            }
        });
    }
    
    // Wellness Score Doughnut Chart
    const wellnessCanvas = document.getElementById('wellnessChart');
    if (wellnessCanvas) {
        dashboardCharts.wellness = new Chart(wellnessCanvas, {
            type: 'doughnut',
            data: {
                labels: ['Activity', 'Sleep', 'Medication', 'Social'],
                datasets: [{
                    data: [75, 85, 90, 60],
                    backgroundColor: [
                        'rgba(96, 165, 250, 0.8)',
                        'rgba(59, 130, 246, 0.8)',
                        'rgba(147, 197, 253, 0.8)',
                        'rgba(30, 58, 138, 0.8)'
                    ],
                    borderColor: [
                        'rgba(96, 165, 250, 1)',
                        'rgba(59, 130, 246, 1)',
                        'rgba(147, 197, 253, 1)',
                        'rgba(30, 58, 138, 1)'
                    ],
                    borderWidth: 2
                }]
            },
            options: {
                responsive: true,
                maintainAspectRatio: false,
                plugins: {
                    legend: {
                        position: 'bottom',
                        labels: {
                            color: '#ffffff',
                            usePointStyle: true,
                            padding: 20
                        }
                    }
                },
                cutout: '60%'
            }
        });
    }
}

// ===== REAL-TIME UPDATES =====

function setupDashboardUpdates() {
    // Update dashboard every 30 seconds
    setInterval(loadDashboardData, 30000);
    
    // Update charts every minute
    setInterval(updateChartData, 60000);
    
    // Simulate health data every 5 minutes for demo
    healthSimulationInterval = setInterval(simulateHealthData, 300000);
}

async function loadDashboardData() {
    try {
        const response = await fetch('/api/dashboard');
        const data = await response.json();
        
        if (data) {
            updateDashboardCards(data);
            updateActivityFeed(data.recent_activities);
            updateTodaysReminders(data.todays_reminders);
            updateHealthOverview(data.health_data);
        }
    } catch (error) {
        console.error('Error loading dashboard data:', error);
    }
}

function updateDashboardCards(data) {
    // Update wellness score
    const wellnessScore = document.getElementById('wellnessScore');
    if (wellnessScore && data.health_data && data.health_data.today_report) {
        const score = Math.round(data.health_data.today_report.overall_score);
        wellnessScore.textContent = `${score}%`;
        
        // Update trend indicator
        const trendElement = wellnessScore.closest('.stat-card').querySelector('.stat-trend');
        if (trendElement) {
            const isUp = score > 75;
            trendElement.className = `stat-trend ${isUp ? 'up' : 'down'}`;
            trendElement.innerHTML = `<i class="fas fa-arrow-${isUp ? 'up' : 'down'}"></i> ${isUp ? '+' : '-'}${Math.abs(score - 75)}%`;
        }
    }
    
    // Update active reminders count
    const remindersCount = document.getElementById('remindersCount');
    if (remindersCount && data.todays_reminders) {
        remindersCount.textContent = data.todays_reminders.length;
    }
    
    // Update emergency alerts count
    const alertsCount = document.getElementById('alertsCount');
    if (alertsCount) {
        alertsCount.textContent = data.active_alerts || 0;
        
        // Update alert indicator
        const alertCard = alertsCount.closest('.stat-card');
        if (data.active_alerts > 0) {
            alertCard.style.borderLeft = '4px solid #ef4444';
            alertCard.style.animation = 'heartbeat 2s infinite';
        } else {
            alertCard.style.borderLeft = '4px solid #10b981';
            alertCard.style.animation = '';
        }
    }
    
    // Update last updated time
    const lastUpdated = document.getElementById('lastUpdated');
    if (lastUpdated) {
        lastUpdated.textContent = `Last updated: ${data.last_updated}`;
    }
}

function updateActivityFeed(activities) {
    const activityFeed = document.getElementById('activityFeed');
    if (!activityFeed || !activities) return;
    
    activityFeed.innerHTML = '';
    
    activities.slice(0, 5).forEach(activity => {
        const activityItem = document.createElement('div');
        activityItem.className = 'activity-item';
        
        const iconMap = {
            'movement': 'fas fa-walking',
            'voice_interaction': 'fas fa-microphone',
            'medication_taken': 'fas fa-pills',
            'emergency': 'fas fa-exclamation-triangle',
            'health_check': 'fas fa-heart',
            'default': 'fas fa-circle'
        };
        
        const icon = iconMap[activity.type] || iconMap.default;
        const confidence = Math.round((activity.confidence || 0) * 100);
        
        activityItem.innerHTML = `
            <div class="activity-icon">
                <i class="${icon}"></i>
            </div>
            <div class="activity-content">
                <div class="activity-title">${capitalizeFirst(activity.type.replace('_', ' '))}</div>
                <div class="activity-description">${activity.description}</div>
                <div class="activity-meta">
                    <span class="activity-time">${activity.timestamp}</span>
                    <span class="activity-confidence" title="AI Confidence">${confidence}%</span>
                </div>
            </div>
        `;
        
        activityFeed.appendChild(activityItem);
    });
}

function updateTodaysReminders(reminders) {
    const remindersList = document.getElementById('todaysReminders');
    if (!remindersList || !reminders) return;
    
    remindersList.innerHTML = '';
    
    if (reminders.length === 0) {
        remindersList.innerHTML = '<div class="no-reminders">No reminders for today</div>';
        return;
    }
    
    reminders.forEach(reminder => {
        const reminderItem = document.createElement('div');
        reminderItem.className = 'reminder-item';
        
        const typeIcon = {
            'medication': 'fas fa-pills',
            'task': 'fas fa-tasks',
            'appointment': 'fas fa-calendar-check'
        };
        
        reminderItem.innerHTML = `
            <div class="reminder-icon">
                <i class="${typeIcon[reminder.type] || 'fas fa-bell'}"></i>
            </div>
            <div class="reminder-content">
                <div class="reminder-title">${reminder.title}</div>
                <div class="reminder-time">${reminder.time}</div>
            </div>
            <button class="reminder-complete-btn" onclick="markReminderComplete(${reminder.id})">
                <i class="fas fa-check"></i>
            </button>
        `;
        
        remindersList.appendChild(reminderItem);
    });
}

function updateHealthOverview(healthData) {
    if (!healthData || !healthData.recent_metrics) return;
    
    // Update health metrics display
    Object.entries(healthData.recent_metrics).forEach(([metric, data]) => {
        const metricElement = document.getElementById(`metric_${metric}`);
        if (metricElement) {
            metricElement.querySelector('.metric-value').textContent = `${data.value} ${data.unit}`;
            metricElement.querySelector('.metric-time').textContent = data.timestamp;
        }
    });
    
    // Update wellness notes
    const wellnessNotes = document.getElementById('wellnessNotes');
    if (wellnessNotes && healthData.today_report) {
        wellnessNotes.textContent = healthData.today_report.notes;
    }
}

// ===== CHART UPDATES =====

async function updateChartData() {
    try {
        // Update heart rate chart
        if (dashboardCharts.heartRate) {
            const heartRateData = await fetchMetricData('heart_rate', 24);
            updateLineChart(dashboardCharts.heartRate, heartRateData);
        }
        
        // Update activity chart
        if (dashboardCharts.activity) {
            const activityData = await fetchMetricData('steps', 7);
            updateBarChart(dashboardCharts.activity, activityData);
        }
        
        // Update wellness chart
        if (dashboardCharts.wellness) {
            const wellnessData = await fetchWellnessData();
            updateDoughnutChart(dashboardCharts.wellness, wellnessData);
        }
        
    } catch (error) {
        console.error('Error updating charts:', error);
    }
}

async function fetchMetricData(metricType, hours) {
    const response = await fetch(`/api/health/metrics?type=${metricType}&hours=${hours}`);
    return await response.json();
}

async function fetchWellnessData() {
    const response = await fetch('/api/wellness/report');
    return await response.json();
}

function updateLineChart(chart, data) {
    if (!data || !Array.isArray(data)) return;
    
    const labels = data.map(item => new Date(item.timestamp).toLocaleTimeString([], {hour: '2-digit', minute: '2-digit'}));
    const values = data.map(item => item.value);
    
    chart.data.labels = labels.slice(-20); // Keep last 20 points
    chart.data.datasets[0].data = values.slice(-20);
    chart.update('none');
}

function updateBarChart(chart, data) {
    if (!data || !Array.isArray(data)) return;
    
    // Group data by day
    const dailyData = {};
    data.forEach(item => {
        const day = new Date(item.timestamp).toLocaleDateString([], {month: 'short', day: 'numeric'});
        dailyData[day] = (dailyData[day] || 0) + item.value;
    });
    
    chart.data.labels = Object.keys(dailyData).slice(-7); // Last 7 days
    chart.data.datasets[0].data = Object.values(dailyData).slice(-7);
    chart.update('none');
}

function updateDoughnutChart(chart, data) {
    if (!data || !data.report) return;
    
    const report = data.report;
    chart.data.datasets[0].data = [
        report.activity_score,
        report.sleep_score,
        report.medication_compliance,
        report.social_interaction_score
    ];
    chart.update('none');
}

// ===== INTERACTIVE ELEMENTS =====

function setupInteractiveElements() {
    // Health simulation button
    const simulateBtn = document.getElementById('simulateHealthBtn');
    if (simulateBtn) {
        simulateBtn.addEventListener('click', simulateHealthData);
    }
    
    // Quick action buttons
    const quickActionBtns = document.querySelectorAll('.quick-action-btn');
    quickActionBtns.forEach(btn => {
        btn.addEventListener('click', handleQuickAction);
    });
    
    // Refresh button
    const refreshBtn = document.getElementById('refreshDashboard');
    if (refreshBtn) {
        refreshBtn.addEventListener('click', () => {
            loadDashboardData();
            updateChartData();
            showNotification('Dashboard Refreshed', 'All data has been updated', 'success');
        });
    }
}

function handleQuickAction(event) {
    const action = event.currentTarget.dataset.action;
    
    switch (action) {
        case 'add_reminder':
            addReminder();
            break;
        case 'log_health':
            recordHealth();
            break;
        case 'emergency_test':
            testEmergencySystem();
            break;
        case 'voice_chat':
            startVoiceChat();
            break;
        default:
            console.log('Unknown action:', action);
    }
}

async function simulateHealthData() {
    try {
        showNotification('Simulating Data', 'Generating sample health metrics...', 'info');
        
        const response = await fetch('/api/health/simulate', {
            method: 'POST',
            headers: {
                'Content-Type': 'application/json'
            }
        });
        
        const result = await response.json();
        
        if (result.success) {
            showNotification('Data Simulated', 'New health data generated successfully', 'success');
            
            // Refresh dashboard after simulation
            setTimeout(() => {
                loadDashboardData();
                updateChartData();
            }, 1000);
        } else {
            showNotification('Simulation Failed', 'Could not generate health data', 'error');
        }
    } catch (error) {
        console.error('Error simulating health data:', error);
        showNotification('Error', 'Failed to simulate health data', 'error');
    }
}

async function testEmergencySystem() {
    try {
        showNotification('Testing Emergency System', 'Sending test alert...', 'info');
        
        const response = await fetch('/api/emergency/test', {
            method: 'POST',
            headers: {
                'Content-Type': 'application/json'
            }
        });
        
        const result = await response.json();
        
        if (result.success) {
            showNotification('Test Successful', result.message, 'success');
        } else {
            showNotification('Test Failed', result.message, 'warning');
        }
    } catch (error) {
        console.error('Error testing emergency system:', error);
        showNotification('Error', 'Failed to test emergency system', 'error');
    }
}

async function markReminderComplete(reminderId) {
    try {
        const response = await fetch(`/api/reminders/${reminderId}`, {
            method: 'DELETE'
        });
        
        const result = await response.json();
        
        if (result.success) {
            showNotification('Reminder Completed', 'Reminder marked as completed', 'success');
            loadDashboardData(); // Refresh the reminders list
        } else {
            showNotification('Error', 'Failed to mark reminder as completed', 'error');
        }
    } catch (error) {
        console.error('Error completing reminder:', error);
        showNotification('Error', 'Failed to complete reminder', 'error');
    }
}

// ===== DASHBOARD ANIMATIONS =====

function animateStatCards() {
    const statCards = document.querySelectorAll('.stat-card');
    statCards.forEach((card, index) => {
        setTimeout(() => {
            card.style.animation = 'bounceIn 0.6s ease-out';
        }, index * 100);
    });
}

function animateCharts() {
    Object.values(dashboardCharts).forEach(chart => {
        if (chart) {
            chart.update('active');
        }
    });
}

// ===== HEALTH INSIGHTS =====

function generateHealthInsights(healthData) {
    if (!healthData) return [];
    
    const insights = [];
    
    // Check recent metrics for insights
    if (healthData.recent_metrics) {
        const heartRate = healthData.recent_metrics.heart_rate;
        if (heartRate && heartRate.value > 100) {
            insights.push({
                type: 'warning',
                title: 'Elevated Heart Rate',
                message: `Your heart rate is ${heartRate.value} BPM, which is above normal. Consider relaxing or consulting a doctor.`,
                icon: 'fas fa-heart'
            });
        }
        
        const steps = healthData.recent_metrics.steps;
        if (steps && steps.value < 2000) {
            insights.push({
                type: 'info',
                title: 'Low Activity',
                message: `You've taken ${steps.value} steps today. Try to reach 5,000 steps for better health.`,
                icon: 'fas fa-walking'
            });
        }
    }
    
    // Check wellness trends
    if (healthData.wellness_trend && healthData.wellness_trend.trend_direction === 'declining') {
        insights.push({
            type: 'warning',
            title: 'Wellness Declining',
            message: 'Your overall wellness score has been declining. Consider speaking with a healthcare provider.',
            icon: 'fas fa-chart-line'
        });
    }
    
    return insights;
}

function displayHealthInsights(insights) {
    const insightsContainer = document.getElementById('healthInsights');
    if (!insightsContainer) return;
    
    insightsContainer.innerHTML = '';
    
    insights.forEach(insight => {
        const insightElement = document.createElement('div');
        insightElement.className = `health-insight ${insight.type}`;
        
        insightElement.innerHTML = `
            <div class="insight-icon">
                <i class="${insight.icon}"></i>
            </div>
            <div class="insight-content">
                <h4>${insight.title}</h4>
                <p>${insight.message}</p>
            </div>
        `;
        
        insightsContainer.appendChild(insightElement);
    });
}

// ===== CLEANUP =====

window.addEventListener('beforeunload', () => {
    // Clear intervals
    if (healthSimulationInterval) {
        clearInterval(healthSimulationInterval);
    }
    
    // Destroy charts
    Object.values(dashboardCharts).forEach(chart => {
        if (chart && typeof chart.destroy === 'function') {
            chart.destroy();
        }
    });
});

console.log('📊 Dashboard.js loaded - Interactive Dashboard Ready');
