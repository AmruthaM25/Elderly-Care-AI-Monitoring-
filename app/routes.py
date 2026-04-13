from flask import Blueprint, render_template, request, jsonify, redirect, url_for, session, flash
from datetime import datetime, time
import json
from .models import db, User, Reminder, EmergencyContact, HealthMetric, ActivityLog, EmergencyAlert, WellnessReport
from .voice_assistant import VoiceAssistant
from .emergency import EmergencyHandler
from .health_monitor import HealthMonitor

main_bp = Blueprint('main', __name__)

# Initialize components
voice_assistant = VoiceAssistant()
emergency_handler = EmergencyHandler()
health_monitor = HealthMonitor()

@main_bp.route('/')
def index():
    """Main dashboard page"""
    # For demo purposes, create or get the first user
    user = User.query.first()
    if not user:
        # Create demo user
        user = User(
            name="Demo User",
            email="demo@eldercare.com",
            phone="+1234567890",
            age=75,
            medical_conditions="Hypertension, Diabetes",
            emergency_contact_name="John Doe",
            emergency_contact_phone="+1234567891"
        )
        db.session.add(user)
        db.session.commit()
        
        # Create some demo data
        setup_demo_data(user.id)
    
    session['user_id'] = user.id
    
    # Get dashboard data
    dashboard_data = get_dashboard_data(user.id)
    
    return render_template('dashboard.html', 
                         user=user, 
                         dashboard_data=dashboard_data)

@main_bp.route('/settings')
def settings():
    """Settings page"""
    user_id = session.get('user_id')
    if not user_id:
        return redirect(url_for('main.index'))
    
    user = User.query.get(user_id)
    emergency_contacts = EmergencyContact.query.filter_by(user_id=user_id).all()
    
    return render_template('settings.html', user=user, contacts=emergency_contacts)

@main_bp.route('/reminders')
def reminders():
    """Reminders management page"""
    user_id = session.get('user_id')
    if not user_id:
        return redirect(url_for('main.index'))
    
    user_reminders = Reminder.query.filter_by(user_id=user_id, is_active=True).all()
    
    return render_template('reminders.html', reminders=user_reminders)

@main_bp.route('/emergency')
def emergency():
    """Emergency contacts and alerts page"""
    user_id = session.get('user_id')
    if not user_id:
        return redirect(url_for('main.index'))
    
    contacts = EmergencyContact.query.filter_by(user_id=user_id, is_active=True).all()
    active_alerts = emergency_handler.get_active_alerts(user_id)
    
    return render_template('emergency.html', contacts=contacts, alerts=active_alerts)

@main_bp.route('/health')
def health():
    """Health monitoring page"""
    user_id = session.get('user_id')
    if not user_id:
        return redirect(url_for('main.index'))
    
    health_data = health_monitor.get_health_dashboard_data(user_id)
    
    return render_template('health.html', health_data=health_data)

# API Routes
@main_bp.route('/api/voice/listen', methods=['POST'])
def api_voice_listen():
    """Voice listening endpoint"""
    user_id = session.get('user_id')
    if not user_id:
        return jsonify({'error': 'No user session'}), 401
    
    try:
        # This would integrate with browser Web Speech API
        # For now, return a demo response
        return jsonify({
            'success': True,
            'message': 'Voice listening activated. Say "Hello" to start.',
            'listening': True
        })
    except Exception as e:
        return jsonify({'error': str(e)}), 500

@main_bp.route('/api/voice/process', methods=['POST'])
def api_voice_process():
    """Process voice command"""
    user_id = session.get('user_id')
    if not user_id:
        return jsonify({'error': 'No user session'}), 401
    
    try:
        data = request.get_json()
        command = data.get('command', '')
        
        response = voice_assistant.process_command(command, user_id)
        
        return jsonify({
            'success': True,
            'response': response,
            'command': command
        })
    except Exception as e:
        return jsonify({'error': str(e)}), 500

@main_bp.route('/api/reminders', methods=['GET', 'POST'])
def api_reminders():
    """Reminders API"""
    user_id = session.get('user_id')
    if not user_id:
        return jsonify({'error': 'No user session'}), 401
    
    if request.method == 'GET':
        reminders = Reminder.query.filter_by(user_id=user_id, is_active=True).all()
        return jsonify([{
            'id': r.id,
            'title': r.title,
            'description': r.description,
            'type': r.reminder_type,
            'time': r.time_scheduled.strftime('%H:%M'),
            'frequency': r.frequency
        } for r in reminders])
    
    elif request.method == 'POST':
        try:
            data = request.get_json()
            
            reminder = Reminder(
                user_id=user_id,
                title=data['title'],
                description=data.get('description', ''),
                reminder_type=data['type'],
                time_scheduled=datetime.strptime(data['time'], '%H:%M').time(),
                frequency=data['frequency'],
                voice_enabled=data.get('voice_enabled', True)
            )
            
            db.session.add(reminder)
            db.session.commit()
            
            return jsonify({'success': True, 'id': reminder.id})
        except Exception as e:
            return jsonify({'error': str(e)}), 400

@main_bp.route('/api/reminders/<int:reminder_id>', methods=['DELETE'])
def api_delete_reminder(reminder_id):
    """Delete reminder"""
    user_id = session.get('user_id')
    if not user_id:
        return jsonify({'error': 'No user session'}), 401
    
    try:
        reminder = Reminder.query.filter_by(id=reminder_id, user_id=user_id).first()
        if reminder:
            reminder.is_active = False
            db.session.commit()
            return jsonify({'success': True})
        else:
            return jsonify({'error': 'Reminder not found'}), 404
    except Exception as e:
        return jsonify({'error': str(e)}), 500

@main_bp.route('/api/emergency/contacts', methods=['GET', 'POST'])
def api_emergency_contacts():
    """Emergency contacts API"""
    user_id = session.get('user_id')
    if not user_id:
        return jsonify({'error': 'No user session'}), 401
    
    if request.method == 'GET':
        contacts = EmergencyContact.query.filter_by(user_id=user_id, is_active=True).all()
        return jsonify([{
            'id': c.id,
            'name': c.name,
            'phone': c.phone,
            'relationship': c.relationship,
            'priority': c.priority
        } for c in contacts])
    
    elif request.method == 'POST':
        try:
            data = request.get_json()
            
            contact = EmergencyContact(
                user_id=user_id,
                name=data['name'],
                phone=data['phone'],
                relationship=data.get('relationship', ''),
                priority=data.get('priority', 1)
            )
            
            db.session.add(contact)
            db.session.commit()
            
            return jsonify({'success': True, 'id': contact.id})
        except Exception as e:
            return jsonify({'error': str(e)}), 400

@main_bp.route('/api/emergency/panic', methods=['POST'])
def api_panic_button():
    """Panic button endpoint"""
    user_id = session.get('user_id')
    if not user_id:
        return jsonify({'error': 'No user session'}), 401
    
    try:
        alert_id = emergency_handler.trigger_alert(
            user_id, 
            'panic', 
            'high', 
            'Panic button activated by user'
        )
        
        return jsonify({
            'success': True, 
            'alert_id': alert_id,
            'message': 'Emergency alert sent to contacts'
        })
    except Exception as e:
        return jsonify({'error': str(e)}), 500

@main_bp.route('/api/emergency/test', methods=['POST'])
def api_test_emergency():
    """Test emergency system"""
    user_id = session.get('user_id')
    if not user_id:
        return jsonify({'error': 'No user session'}), 401
    
    try:
        success, message = emergency_handler.test_emergency_system(user_id)
        return jsonify({'success': success, 'message': message})
    except Exception as e:
        return jsonify({'error': str(e)}), 500

@main_bp.route('/api/emergency/log', methods=['POST'])
def api_emergency_log():
    """Log emergency detection events"""
    user_id = session.get('user_id')
    if not user_id:
        return jsonify({'error': 'No user session'}), 401
    
    try:
        data = request.get_json()
        
        # Log the emergency detection to activity log
        activity = ActivityLog(
            user_id=user_id,
            activity_type='emergency_detection',
            description=f"Emergency detected: {data.get('transcript', 'Unknown')}",
            confidence_score=0.9
        )
        db.session.add(activity)
        db.session.commit()
        
        return jsonify({'success': True})
    except Exception as e:
        return jsonify({'error': str(e)}), 500

@main_bp.route('/api/health/metrics', methods=['GET', 'POST'])
def api_health_metrics():
    """Health metrics API"""
    user_id = session.get('user_id')
    if not user_id:
        return jsonify({'error': 'No user session'}), 401
    
    if request.method == 'GET':
        metric_type = request.args.get('type')
        days = int(request.args.get('days', 7))
        
        metrics = health_monitor.get_health_metrics(user_id, metric_type, days)
        
        return jsonify([{
            'id': m.id,
            'type': m.metric_type,
            'value': m.value,
            'unit': m.unit,
            'timestamp': m.recorded_at.isoformat(),
            'source': m.source
        } for m in metrics])
    
    elif request.method == 'POST':
        try:
            data = request.get_json()
            
            metric_id = health_monitor.record_health_metric(
                user_id,
                data['type'],
                data['value'],
                data['unit'],
                data.get('source', 'manual')
            )
            
            return jsonify({'success': True, 'id': metric_id})
        except Exception as e:
            return jsonify({'error': str(e)}), 400

@main_bp.route('/api/health/simulate', methods=['POST'])
def api_simulate_health_data():
    """Simulate health data for demo"""
    user_id = session.get('user_id')
    if not user_id:
        return jsonify({'error': 'No user session'}), 401
    
    try:
        success = health_monitor.simulate_health_data(user_id)
        return jsonify({'success': success})
    except Exception as e:
        return jsonify({'error': str(e)}), 500

@main_bp.route('/api/wellness/report')
def api_wellness_report():
    """Get wellness report"""
    user_id = session.get('user_id')
    if not user_id:
        return jsonify({'error': 'No user session'}), 401
    
    try:
        report = health_monitor.generate_wellness_report(user_id)
        
        if report:
            return jsonify({
                'success': True,
                'report': {
                    'date': report.date.isoformat(),
                    'overall_score': report.overall_score,
                    'activity_score': report.activity_score,
                    'sleep_score': report.sleep_score,
                    'medication_compliance': report.medication_compliance,
                    'social_interaction_score': report.social_interaction_score,
                    'notes': report.notes
                }
            })
        else:
            return jsonify({'error': 'Could not generate report'}), 500
    except Exception as e:
        return jsonify({'error': str(e)}), 500

@main_bp.route('/api/dashboard')
def api_dashboard():
    """Dashboard data API"""
    user_id = session.get('user_id')
    if not user_id:
        return jsonify({'error': 'No user session'}), 401
    
    try:
        dashboard_data = get_dashboard_data(user_id)
        return jsonify(dashboard_data)
    except Exception as e:
        return jsonify({'error': str(e)}), 500

def get_dashboard_data(user_id):
    """Get comprehensive dashboard data"""
    try:
        # Get recent activity
        recent_activities = ActivityLog.query.filter_by(user_id=user_id)\
            .order_by(ActivityLog.timestamp.desc()).limit(10).all()
        
        # Get today's reminders
        today_reminders = Reminder.query.filter_by(
            user_id=user_id, is_active=True
        ).all()
        
        # Get active alerts
        active_alerts = emergency_handler.get_active_alerts(user_id)
        
        # Get health data
        health_data = health_monitor.get_health_dashboard_data(user_id)
        
        return {
            'recent_activities': [{
                'type': a.activity_type,
                'description': a.description,
                'timestamp': a.timestamp.strftime('%H:%M'),
                'confidence': a.confidence_score or 0
            } for a in recent_activities],
            'todays_reminders': [{
                'id': r.id,
                'title': r.title,
                'time': r.time_scheduled.strftime('%H:%M'),
                'type': r.reminder_type
            } for r in today_reminders],
            'active_alerts': len(active_alerts),
            'health_data': health_data,
            'last_updated': datetime.now().strftime('%H:%M')
        }
    except Exception as e:
        print(f"Error getting dashboard data: {e}")
        return {
            'recent_activities': [],
            'todays_reminders': [],
            'active_alerts': 0,
            'health_data': None,
            'last_updated': datetime.now().strftime('%H:%M')
        }

def setup_demo_data(user_id):
    """Set up demo data for new users"""
    try:
        # Create demo emergency contacts
        contacts = [
            EmergencyContact(
                user_id=user_id,
                name="John Doe (Son)",
                phone="+1234567891",
                relationship="Son",
                priority=1
            ),
            EmergencyContact(
                user_id=user_id,
                name="Dr. Smith",
                phone="+1234567892",
                relationship="Doctor",
                priority=2
            )
        ]
        
        for contact in contacts:
            db.session.add(contact)
        
        # Create demo reminders
        reminders = [
            Reminder(
                user_id=user_id,
                title="Morning Medication",
                description="Take blood pressure medication",
                reminder_type="medication",
                time_scheduled=time(8, 0),
                frequency="daily"
            ),
            Reminder(
                user_id=user_id,
                title="Evening Walk",
                description="30-minute walk around the neighborhood",
                reminder_type="task",
                time_scheduled=time(17, 0),
                frequency="daily"
            ),
            Reminder(
                user_id=user_id,
                title="Doctor Appointment",
                description="Monthly checkup with Dr. Smith",
                reminder_type="appointment",
                time_scheduled=time(10, 0),
                frequency="monthly"
            )
        ]
        
        for reminder in reminders:
            db.session.add(reminder)
        
        # Generate some demo health data
        health_monitor.simulate_health_data(user_id)
        
        db.session.commit()
        print("Demo data created successfully")
        
    except Exception as e:
        print(f"Error creating demo data: {e}")
        db.session.rollback()
