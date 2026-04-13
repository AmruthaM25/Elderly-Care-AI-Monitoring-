// ===== 3D ANIMATED BACKGROUND WITH BLUE THEME =====

let scene, camera, renderer, particles, animationFrameId;
let mouseX = 0, mouseY = 0;
let windowHalfX = window.innerWidth / 2;
let windowHalfY = window.innerHeight / 2;

// Initialize 3D background animation
function initBackground() {
    const canvas = document.getElementById('backgroundCanvas');
    if (!canvas) return;

    // Scene setup
    scene = new THREE.Scene();
    camera = new THREE.PerspectiveCamera(75, window.innerWidth / window.innerHeight, 1, 10000);
    renderer = new THREE.WebGLRenderer({ canvas: canvas, alpha: true });
    renderer.setSize(window.innerWidth, window.innerHeight);
    renderer.setClearColor(0x000000, 0);

    // Create particle system with blue theme
    const particleCount = 150;
    const positions = new Float32Array(particleCount * 3);
    const colors = new Float32Array(particleCount * 3);
    
    // Blue color palette
    const blueColors = [
        { r: 0.12, g: 0.23, b: 0.54 }, // Primary blue
        { r: 0.23, g: 0.51, b: 0.96 }, // Secondary blue
        { r: 0.38, g: 0.65, b: 0.98 }, // Light blue
        { r: 0.58, g: 0.80, b: 1.00 }  // Pale blue
    ];

    for (let i = 0; i < particleCount; i++) {
        const i3 = i * 3;
        
        // Random positions
        positions[i3] = (Math.random() - 0.5) * 2000;
        positions[i3 + 1] = (Math.random() - 0.5) * 2000;
        positions[i3 + 2] = (Math.random() - 0.5) * 2000;
        
        // Random blue colors
        const color = blueColors[Math.floor(Math.random() * blueColors.length)];
        colors[i3] = color.r;
        colors[i3 + 1] = color.g;
        colors[i3 + 2] = color.b;
    }

    const geometry = new THREE.BufferGeometry();
    geometry.setAttribute('position', new THREE.BufferAttribute(positions, 3));
    geometry.setAttribute('color', new THREE.BufferAttribute(colors, 3));

    // Particle material with glowing effect
    const material = new THREE.PointsMaterial({
        size: 3,
        vertexColors: true,
        blending: THREE.AdditiveBlending,
        transparent: true,
        opacity: 0.8
    });

    particles = new THREE.Points(geometry, material);
    scene.add(particles);

    // Create floating orbs
    createFloatingOrbs();

    // Camera position
    camera.position.z = 1000;

    // Mouse interaction
    document.addEventListener('mousemove', onDocumentMouseMove, false);
    window.addEventListener('resize', onWindowResize, false);

    // Start animation
    animate();
}

function createFloatingOrbs() {
    const orbCount = 8;
    
    for (let i = 0; i < orbCount; i++) {
        // Create sphere geometry
        const geometry = new THREE.SphereGeometry(Math.random() * 20 + 10, 16, 16);
        
        // Create glowing material
        const material = new THREE.MeshBasicMaterial({
            color: new THREE.Color().setHSL(0.6 + Math.random() * 0.1, 0.7, 0.6),
            transparent: true,
            opacity: 0.3,
            blending: THREE.AdditiveBlending
        });
        
        const orb = new THREE.Mesh(geometry, material);
        
        // Random position
        orb.position.x = (Math.random() - 0.5) * 1500;
        orb.position.y = (Math.random() - 0.5) * 1500;
        orb.position.z = (Math.random() - 0.5) * 1000;
        
        // Animation properties
        orb.userData = {
            originalY: orb.position.y,
            floatSpeed: Math.random() * 0.02 + 0.01,
            rotationSpeed: Math.random() * 0.01 + 0.005
        };
        
        scene.add(orb);
    }
}

function onDocumentMouseMove(event) {
    mouseX = event.clientX - windowHalfX;
    mouseY = event.clientY - windowHalfY;
}

function onWindowResize() {
    windowHalfX = window.innerWidth / 2;
    windowHalfY = window.innerHeight / 2;
    
    camera.aspect = window.innerWidth / window.innerHeight;
    camera.updateProjectionMatrix();
    
    renderer.setSize(window.innerWidth, window.innerHeight);
}

function animate() {
    animationFrameId = requestAnimationFrame(animate);
    render();
}

function render() {
    const time = Date.now() * 0.00005;
    
    // Animate particles
    if (particles) {
        particles.rotation.x = time * 0.25;
        particles.rotation.y = time * 0.5;
    }
    
    // Animate orbs
    scene.traverse((object) => {
        if (object.isMesh && object.userData.floatSpeed) {
            object.position.y = object.userData.originalY + Math.sin(time * object.userData.floatSpeed * 100) * 30;
            object.rotation.x += object.userData.rotationSpeed;
            object.rotation.y += object.userData.rotationSpeed * 0.7;
        }
    });
    
    // Camera movement based on mouse
    camera.position.x += (mouseX - camera.position.x) * 0.05;
    camera.position.y += (-mouseY - camera.position.y) * 0.05;
    camera.lookAt(scene.position);
    
    renderer.render(scene, camera);
}

// Clean up on page unload
window.addEventListener('beforeunload', () => {
    if (animationFrameId) {
        cancelAnimationFrame(animationFrameId);
    }
});

// ===== MAIN APPLICATION FUNCTIONALITY =====

// Global state
let currentUser = null;
let dashboardData = {};
let updateInterval = null;

// Initialize application
function startRealtimeUpdates() {
    updateCurrentTime();
    updateDashboardData();
    
    // Update time every second
    setInterval(updateCurrentTime, 1000);
    
    // Update dashboard every 30 seconds
    updateInterval = setInterval(updateDashboardData, 30000);
}

// Update current time display
function updateCurrentTime() {
    const now = new Date();
    const timeDisplay = document.getElementById('currentTime');
    
    if (timeDisplay) {
        const timeElement = timeDisplay.querySelector('.time-display');
        const dateElement = timeDisplay.querySelector('.date-display');
        
        if (timeElement) {
            timeElement.textContent = now.toLocaleTimeString([], {
                hour: '2-digit',
                minute: '2-digit'
            });
        }
        
        if (dateElement) {
            dateElement.textContent = now.toLocaleDateString([], {
                weekday: 'short',
                month: 'short',
                day: 'numeric'
            });
        }
    }
}

// Update dashboard data
async function updateDashboardData() {
    try {
        const response = await fetch('/api/dashboard');
        const data = await response.json();
        
        if (data) {
            dashboardData = data;
            updateDashboardUI(data);
        }
    } catch (error) {
        console.error('Error updating dashboard data:', error);
        showNotification('Connection Error', 'Failed to update dashboard data', 'error');
    }
}

// Update dashboard UI elements
function updateDashboardUI(data) {
    // Update activity indicators
    const aiStatus = document.getElementById('aiStatus');
    if (aiStatus) {
        aiStatus.className = 'status-indicator active';
    }
    
    // Update any real-time elements on the current page
    if (window.location.pathname === '/') {
        updateMainDashboard(data);
    }
}

// Update main dashboard elements
function updateMainDashboard(data) {
    // This will be implemented in dashboard.js
    if (typeof updateDashboardCards === 'function') {
        updateDashboardCards(data);
    }
}

// ===== FLOATING ACTION BUTTON =====

let fabMenuOpen = false;

document.addEventListener('DOMContentLoaded', () => {
    const fabButton = document.getElementById('fabButton');
    const fabMenu = document.getElementById('fabMenu');
    
    if (fabButton && fabMenu) {
        fabButton.addEventListener('click', toggleFabMenu);
        
        // Close FAB menu when clicking outside
        document.addEventListener('click', (e) => {
            if (!fabButton.contains(e.target) && !fabMenu.contains(e.target)) {
                closeFabMenu();
            }
        });
    }
});

function toggleFabMenu() {
    fabMenuOpen = !fabMenuOpen;
    const fabMenu = document.getElementById('fabMenu');
    const fabButton = document.getElementById('fabButton');
    
    if (fabMenu && fabButton) {
        if (fabMenuOpen) {
            fabMenu.classList.add('active');
            fabButton.style.transform = 'rotate(45deg)';
        } else {
            fabMenu.classList.remove('active');
            fabButton.style.transform = 'rotate(0deg)';
        }
    }
}

function closeFabMenu() {
    fabMenuOpen = false;
    const fabMenu = document.getElementById('fabMenu');
    const fabButton = document.getElementById('fabButton');
    
    if (fabMenu && fabButton) {
        fabMenu.classList.remove('active');
        fabButton.style.transform = 'rotate(0deg)';
    }
}

// ===== FAB MENU ACTIONS =====

function addReminder() {
    closeFabMenu();
    showAddReminderModal();
}

function recordHealth() {
    closeFabMenu();
    showAddHealthModal();
}

function startVoiceChat() {
    closeFabMenu();
    showVoiceChatModal();
}

// ===== MODAL SYSTEM =====

function showModal(modalId) {
    const modal = document.getElementById(modalId);
    if (modal) {
        modal.classList.add('active');
        document.body.style.overflow = 'hidden';
    }
}

function hideModal(modalId) {
    const modal = document.getElementById(modalId);
    if (modal) {
        modal.classList.remove('active');
        document.body.style.overflow = '';
    }
}

function showAddReminderModal() {
    // Create dynamic reminder modal
    const modalHTML = `
        <div id="addReminderModal" class="modal active">
            <div class="modal-content">
                <div class="voice-chat-header">
                    <h3>Add New Reminder</h3>
                    <button class="close-btn" onclick="hideModal('addReminderModal')">
                        <i class="fas fa-times"></i>
                    </button>
                </div>
                <form id="reminderForm">
                    <div class="form-group">
                        <label class="form-label">Reminder Title</label>
                        <input type="text" class="form-input" name="title" required placeholder="e.g., Take morning medication">
                    </div>
                    <div class="form-group">
                        <label class="form-label">Description</label>
                        <input type="text" class="form-input" name="description" placeholder="Optional details">
                    </div>
                    <div class="form-group">
                        <label class="form-label">Type</label>
                        <select class="form-select" name="type" required>
                            <option value="medication">Medication</option>
                            <option value="task">Daily Task</option>
                            <option value="appointment">Appointment</option>
                        </select>
                    </div>
                    <div class="form-group">
                        <label class="form-label">Time</label>
                        <input type="time" class="form-input" name="time" required>
                    </div>
                    <div class="form-group">
                        <label class="form-label">Frequency</label>
                        <select class="form-select" name="frequency" required>
                            <option value="daily">Daily</option>
                            <option value="weekly">Weekly</option>
                            <option value="monthly">Monthly</option>
                        </select>
                    </div>
                    <div class="form-group">
                        <button type="submit" class="btn btn-primary w-full">
                            <i class="fas fa-plus"></i> Add Reminder
                        </button>
                    </div>
                </form>
            </div>
        </div>
    `;
    
    document.body.insertAdjacentHTML('beforeend', modalHTML);
    
    // Handle form submission
    document.getElementById('reminderForm').addEventListener('submit', handleAddReminder);
}

function showAddHealthModal() {
    // Create dynamic health modal
    const modalHTML = `
        <div id="addHealthModal" class="modal active">
            <div class="modal-content">
                <div class="voice-chat-header">
                    <h3>Log Health Metric</h3>
                    <button class="close-btn" onclick="hideModal('addHealthModal')">
                        <i class="fas fa-times"></i>
                    </button>
                </div>
                <form id="healthForm">
                    <div class="form-group">
                        <label class="form-label">Metric Type</label>
                        <select class="form-select" name="type" required>
                            <option value="heart_rate">Heart Rate</option>
                            <option value="blood_pressure_systolic">Blood Pressure (Systolic)</option>
                            <option value="blood_pressure_diastolic">Blood Pressure (Diastolic)</option>
                            <option value="temperature">Temperature</option>
                            <option value="weight">Weight</option>
                            <option value="sleep_hours">Sleep Hours</option>
                            <option value="steps">Steps</option>
                        </select>
                    </div>
                    <div class="form-group">
                        <label class="form-label">Value</label>
                        <input type="number" class="form-input" name="value" required step="0.1" placeholder="Enter measurement">
                    </div>
                    <div class="form-group">
                        <label class="form-label">Unit</label>
                        <input type="text" class="form-input" name="unit" required placeholder="e.g., bpm, mmHg, °C">
                    </div>
                    <div class="form-group">
                        <button type="submit" class="btn btn-primary w-full">
                            <i class="fas fa-heart"></i> Log Health Data
                        </button>
                    </div>
                </form>
            </div>
        </div>
    `;
    
    document.body.insertAdjacentHTML('beforeend', modalHTML);
    
    // Handle form submission
    document.getElementById('healthForm').addEventListener('submit', handleAddHealth);
}

// ===== FORM HANDLERS =====

async function handleAddReminder(e) {
    e.preventDefault();
    
    const formData = new FormData(e.target);
    const reminderData = {
        title: formData.get('title'),
        description: formData.get('description'),
        type: formData.get('type'),
        time: formData.get('time'),
        frequency: formData.get('frequency'),
        voice_enabled: true
    };
    
    try {
        const response = await fetch('/api/reminders', {
            method: 'POST',
            headers: {
                'Content-Type': 'application/json'
            },
            body: JSON.stringify(reminderData)
        });
        
        const result = await response.json();
        
        if (result.success) {
            showNotification('Success', 'Reminder added successfully', 'success');
            hideModal('addReminderModal');
            document.getElementById('addReminderModal').remove();
            
            // Refresh page if on reminders page
            if (window.location.pathname === '/reminders') {
                window.location.reload();
            }
        } else {
            showNotification('Error', result.error || 'Failed to add reminder', 'error');
        }
    } catch (error) {
        console.error('Error adding reminder:', error);
        showNotification('Error', 'Failed to add reminder', 'error');
    }
}

async function handleAddHealth(e) {
    e.preventDefault();
    
    const formData = new FormData(e.target);
    const healthData = {
        type: formData.get('type'),
        value: parseFloat(formData.get('value')),
        unit: formData.get('unit'),
        source: 'manual'
    };
    
    try {
        const response = await fetch('/api/health/metrics', {
            method: 'POST',
            headers: {
                'Content-Type': 'application/json'
            },
            body: JSON.stringify(healthData)
        });
        
        const result = await response.json();
        
        if (result.success) {
            showNotification('Success', 'Health data recorded successfully', 'success');
            hideModal('addHealthModal');
            document.getElementById('addHealthModal').remove();
            
            // Refresh page if on health page
            if (window.location.pathname === '/health') {
                window.location.reload();
            }
        } else {
            showNotification('Error', result.error || 'Failed to record health data', 'error');
        }
    } catch (error) {
        console.error('Error recording health data:', error);
        showNotification('Error', 'Failed to record health data', 'error');
    }
}

// ===== NOTIFICATION SYSTEM =====

function showNotification(title, message, type = 'success') {
    const container = document.getElementById('notificationContainer');
    if (!container) return;
    
    const notificationId = 'notification_' + Date.now();
    const iconMap = {
        success: 'fas fa-check-circle',
        error: 'fas fa-exclamation-circle',
        warning: 'fas fa-exclamation-triangle',
        info: 'fas fa-info-circle'
    };
    
    const notificationHTML = `
        <div id="${notificationId}" class="notification ${type}">
            <div class="notification-content">
                <div class="notification-icon">
                    <i class="${iconMap[type] || iconMap.info}"></i>
                </div>
                <div class="notification-text">
                    <div class="notification-title">${title}</div>
                    <div class="notification-message">${message}</div>
                </div>
                <button class="notification-close" onclick="hideNotification('${notificationId}')">
                    <i class="fas fa-times"></i>
                </button>
            </div>
        </div>
    `;
    
    container.insertAdjacentHTML('beforeend', notificationHTML);
    
    // Auto-hide after 5 seconds
    setTimeout(() => {
        hideNotification(notificationId);
    }, 5000);
}

function hideNotification(notificationId) {
    const notification = document.getElementById(notificationId);
    if (notification) {
        notification.style.animation = 'slideOutToRight 0.3s ease-out';
        setTimeout(() => {
            notification.remove();
        }, 300);
    }
}

// ===== PANIC BUTTON =====

document.addEventListener('DOMContentLoaded', () => {
    const panicButton = document.getElementById('panicButton');
    
    if (panicButton) {
        panicButton.addEventListener('click', handlePanicButton);
    }
});

async function handlePanicButton() {
    if (confirm('🚨 This will send an emergency alert to your contacts. Are you sure?')) {
        try {
            const response = await fetch('/api/emergency/panic', {
                method: 'POST',
                headers: {
                    'Content-Type': 'application/json'
                }
            });
            
            const result = await response.json();
            
            if (result.success) {
                showNotification('Emergency Alert Sent', 'Your emergency contacts have been notified', 'success');
            } else {
                showNotification('Error', result.error || 'Failed to send emergency alert', 'error');
            }
        } catch (error) {
            console.error('Error triggering panic button:', error);
            showNotification('Error', 'Failed to send emergency alert', 'error');
        }
    }
}

// ===== UTILITY FUNCTIONS =====

function formatTime(dateString) {
    const date = new Date(dateString);
    return date.toLocaleTimeString([], { hour: '2-digit', minute: '2-digit' });
}

function formatDate(dateString) {
    const date = new Date(dateString);
    return date.toLocaleDateString();
}

function capitalizeFirst(str) {
    return str.charAt(0).toUpperCase() + str.slice(1);
}

// Add slide animation for removing elements
const style = document.createElement('style');
style.textContent = `
    @keyframes slideOutToRight {
        0% { transform: translateX(0); opacity: 1; }
        100% { transform: translateX(100%); opacity: 0; }
    }
`;
document.head.appendChild(style);

// ===== VOICE CHAT MODAL =====

function showVoiceChatModal() {
    const modal = document.getElementById('voiceChatModal');
    if (modal) {
        modal.classList.add('active');
        document.body.style.overflow = 'hidden';
    }
}

function closeVoiceChat() {
    const modal = document.getElementById('voiceChatModal');
    if (modal) {
        modal.classList.remove('active');
        document.body.style.overflow = '';
    }
}

// ===== RESPONSIVE SIDEBAR =====

let sidebarOpen = false;

function toggleSidebar() {
    const sidebar = document.querySelector('.sidebar');
    sidebarOpen = !sidebarOpen;
    
    if (sidebar) {
        sidebar.classList.toggle('mobile-open', sidebarOpen);
    }
}

// Add mobile menu button if needed
if (window.innerWidth <= 768) {
    document.addEventListener('DOMContentLoaded', () => {
        const topBar = document.querySelector('.top-bar');
        if (topBar && !document.querySelector('.mobile-menu-btn')) {
            const menuButton = document.createElement('button');
            menuButton.className = 'mobile-menu-btn btn btn-secondary';
            menuButton.innerHTML = '<i class="fas fa-bars"></i>';
            menuButton.onclick = toggleSidebar;
            topBar.insertBefore(menuButton, topBar.firstChild);
        }
    });
}

console.log('🏠 Main.js loaded - 3D Background and Core Functionality Ready');
