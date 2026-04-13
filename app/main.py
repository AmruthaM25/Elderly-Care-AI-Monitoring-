from flask import Blueprint, render_template, request, redirect, url_for, flash, jsonify, session
from app import db
from app.models import User, DailyLog, Reminder, CognitiveGame, GameSession
from app.auth import login_required
from datetime import datetime, date, timedelta
import json


main = Blueprint('main', __name__)

@main.route('/')
def index():
    """Landing page - redirect to dashboard if logged in, otherwise show login"""
    user_id = session.get('user_id')
    if user_id:
        return redirect(url_for('main.dashboard'))
    return redirect(url_for('auth.login'))

@main.route('/dashboard')
@login_required
def dashboard():
    """Main dashboard page"""
    user = request.current_user
    
    # Get today's log
    today = date.today()
    todays_log = DailyLog.query.filter_by(user_id=user.id, date=today).first()
    
    # Get recent logs for chart
    week_ago = today - timedelta(days=7)
    recent_logs = DailyLog.query.filter(
        DailyLog.user_id == user.id,
        DailyLog.date >= week_ago
    ).order_by(DailyLog.date.desc()).all()
    
    # Get upcoming reminders
    upcoming_reminders = Reminder.query.filter_by(
        user_id=user.id,
        is_active=True
    ).order_by(Reminder.reminder_time).limit(5).all()
    
    # Get recent game sessions
    recent_games = GameSession.query.filter_by(
        user_id=user.id
    ).order_by(GameSession.played_at.desc()).limit(5).all()
    
    # Calculate streaks and stats
    stats = {
        'total_logs': DailyLog.query.filter_by(user_id=user.id).count(),
        'current_mood_avg': 0,
        'games_played': GameSession.query.filter_by(user_id=user.id).count(),
        'avg_game_score': 0
    }
    
    if recent_logs:
        mood_sum = sum([log.mood_rating for log in recent_logs if log.mood_rating])
        if mood_sum > 0:
            stats['current_mood_avg'] = round(mood_sum / len(recent_logs), 1)
    
    if recent_games:
        score_sum = sum([game.score for game in recent_games])
        stats['avg_game_score'] = round(score_sum / len(recent_games), 1)
    
    return render_template('main/dashboard.html', 
                         user=user,
                         todays_log=todays_log,
                         recent_logs=recent_logs,
                         upcoming_reminders=upcoming_reminders,
                         recent_games=recent_games,
                         stats=stats)

@main.route('/profile_setup', methods=['GET', 'POST'])
@login_required
def profile_setup():
    """Profile setup page for new users"""
    user = request.current_user
    
    if request.method == 'POST':
        # Update user profile
        user.phone = request.form.get('phone')
        user.age = int(request.form.get('age')) if request.form.get('age') else None
        user.gender = request.form.get('gender')
        user.address = request.form.get('address')
        user.medical_conditions = request.form.get('medical_conditions')
        user.current_medications = request.form.get('current_medications')
        user.allergies = request.form.get('allergies')
        user.doctor_name = request.form.get('doctor_name')
        user.doctor_phone = request.form.get('doctor_phone')
        user.insurance_info = request.form.get('insurance_info')
        
        # Emergency contacts
        emergency_contacts = []
        for i in range(1, 4):  # Up to 3 emergency contacts
            name = request.form.get(f'emergency_contact_{i}_name')
            phone = request.form.get(f'emergency_contact_{i}_phone')
            relationship = request.form.get(f'emergency_contact_{i}_relationship')
            
            if name and phone:
                emergency_contacts.append({
                    'name': name,
                    'phone': phone,
                    'relationship': relationship
                })
        
        if emergency_contacts:
            user.emergency_contacts = json.dumps(emergency_contacts)
        
        user.profile_completed = True
        
        try:
            db.session.commit()
            flash('Profile completed successfully!', 'success')
            return redirect(url_for('main.dashboard'))
        except Exception as e:
            db.session.rollback()
            flash('Error saving profile. Please try again.', 'error')
    
    return render_template('main/profile_setup.html', user=user)

@main.route('/profile', methods=['GET', 'POST'])
@login_required
def profile():
    """View and edit user profile"""
    user = request.current_user
    
    if request.method == 'POST':
        # Update profile (same logic as profile_setup)
        user.name = request.form.get('name')
        user.phone = request.form.get('phone')
        user.age = int(request.form.get('age')) if request.form.get('age') else None
        user.gender = request.form.get('gender')
        user.address = request.form.get('address')
        user.medical_conditions = request.form.get('medical_conditions')
        user.current_medications = request.form.get('current_medications')
        user.allergies = request.form.get('allergies')
        user.doctor_name = request.form.get('doctor_name')
        user.doctor_phone = request.form.get('doctor_phone')
        user.insurance_info = request.form.get('insurance_info')
        
        # Emergency contacts
        emergency_contacts = []
        for i in range(1, 4):  # Up to 3 emergency contacts
            name = request.form.get(f'emergency_contact_{i}_name')
            phone = request.form.get(f'emergency_contact_{i}_phone')
            relationship = request.form.get(f'emergency_contact_{i}_relationship')
            
            if name and phone:
                emergency_contacts.append({
                    'name': name,
                    'phone': phone,
                    'relationship': relationship
                })
        
        if emergency_contacts:
            user.emergency_contacts = json.dumps(emergency_contacts)
        
        try:
            db.session.commit()
            flash('Profile updated successfully!', 'success')
        except Exception as e:
            db.session.rollback()
            flash('Error updating profile. Please try again.', 'error')
    
    # Parse emergency contacts for display
    emergency_contacts = []
    if user.emergency_contacts:
        try:
            emergency_contacts = json.loads(user.emergency_contacts)
        except:
            emergency_contacts = []
    
    return render_template('main/profile.html', user=user, emergency_contacts=emergency_contacts)

@main.route('/daily_log', methods=['GET', 'POST'])
@login_required
def daily_log():
    """Daily log entry page"""
    user = request.current_user
    today = date.today()
    
    # Get or create today's log
    log = DailyLog.query.filter_by(user_id=user.id, date=today).first()
    
    if request.method == 'POST':
        if not log:
            log = DailyLog(user_id=user.id, date=today)
        
        # Update log fields
        log.mood_rating = int(request.form.get('mood_rating')) if request.form.get('mood_rating') else None
        log.energy_level = int(request.form.get('energy_level')) if request.form.get('energy_level') else None
        log.pain_level = int(request.form.get('pain_level')) if request.form.get('pain_level') else None
        log.sleep_quality = int(request.form.get('sleep_quality')) if request.form.get('sleep_quality') else None
        log.appetite = request.form.get('appetite')
        log.symptoms = request.form.get('symptoms')
        log.activities = request.form.get('activities')
        log.medication_taken = 'medication_taken' in request.form
        log.exercise_done = 'exercise_done' in request.form
        log.social_interaction = 'social_interaction' in request.form
        log.notes = request.form.get('notes')
        
        try:
            if not log.id:
                db.session.add(log)
            db.session.commit()
            flash('Daily log saved successfully!', 'success')
        except Exception as e:
            db.session.rollback()
            flash('Error saving daily log. Please try again.', 'error')
    
    return render_template('main/daily_log.html', log=log, today=today)

@main.route('/logs_history')
@login_required
def logs_history():
    """View historical daily logs"""
    user = request.current_user
    
    # Get all logs for user, paginated
    page = request.args.get('page', 1, type=int)
    logs = DailyLog.query.filter_by(user_id=user.id).order_by(
        DailyLog.date.desc()
    ).paginate(page=page, per_page=20, error_out=False)
    
    return render_template('main/logs_history.html', logs=logs)

@main.route('/reminders')
@login_required
def reminders():
    """View and manage reminders"""
    user = request.current_user
    
    active_reminders = Reminder.query.filter_by(
        user_id=user.id,
        is_active=True
    ).order_by(Reminder.reminder_time).all()
    
    return render_template('main/reminders.html', reminders=active_reminders)

@main.route('/games')
@login_required
def games():
    """Cognitive games page"""
    user = request.current_user
    
    available_games = CognitiveGame.query.filter_by(is_active=True).all()
    recent_sessions = GameSession.query.filter_by(
        user_id=user.id
    ).order_by(GameSession.played_at.desc()).limit(10).all()
    
    return render_template('main/games.html', 
                         games=available_games,
                         recent_sessions=recent_sessions)

@main.route('/api/daily_log_chart')
@login_required
def daily_log_chart():
    """API endpoint for daily log chart data"""
    user = request.current_user
    days = request.args.get('days', 30, type=int)
    
    start_date = date.today() - timedelta(days=days)
    logs = DailyLog.query.filter(
        DailyLog.user_id == user.id,
        DailyLog.date >= start_date
    ).order_by(DailyLog.date).all()
    
    chart_data = {
        'labels': [],
        'mood': [],
        'energy': [],
        'sleep': [],
        'pain': []
    }
    
    for log in logs:
        chart_data['labels'].append(log.date.strftime('%m/%d'))
        chart_data['mood'].append(log.mood_rating or 0)
        chart_data['energy'].append(log.energy_level or 0)
        chart_data['sleep'].append(log.sleep_quality or 0)
        chart_data['pain'].append(log.pain_level or 0)
    
    return jsonify(chart_data)

@main.route('/emergency')
@login_required
def emergency():
    """Emergency contact page"""
    user = request.current_user
    
    emergency_contacts = []
    if user.emergency_contacts:
        try:
            emergency_contacts = json.loads(user.emergency_contacts)
        except:
            emergency_contacts = []
    
    return render_template('main/emergency.html', 
                         user=user,
                         emergency_contacts=emergency_contacts)

@main.route('/ai_recommendations')
@login_required
def ai_recommendations():
    """AI-powered diet and routine recommendations"""
    user = request.current_user
    
    # Get recent logs for analysis
    recent_logs = DailyLog.query.filter_by(user_id=user.id).order_by(
        DailyLog.date.desc()
    ).limit(30).all()
    
    # Generate recommendations based on user profile and logs
    recommendations = generate_ai_recommendations(user, recent_logs)
    
    return render_template('main/ai_recommendations.html', 
                         user=user,
                         recommendations=recommendations,
                         recent_logs=recent_logs)

@main.route('/doctor_details')
@login_required
def doctor_details():
    """Doctor and healthcare provider details"""
    user = request.current_user
    
    return render_template('main/doctor_details.html', user=user)

@main.route('/api/generate_recommendations', methods=['POST'])
@login_required
def api_generate_recommendations():
    """API endpoint to generate fresh AI recommendations"""
    user = request.current_user
    
    # Get recent logs for analysis
    recent_logs = DailyLog.query.filter_by(user_id=user.id).order_by(
        DailyLog.date.desc()
    ).limit(30).all()
    
    # Generate new recommendations
    recommendations = generate_ai_recommendations(user, recent_logs)
    
    return jsonify(recommendations)

def generate_ai_recommendations(user, recent_logs):
    """Generate AI-powered recommendations based on user profile and logs"""
    recommendations = {
        'diet': [],
        'exercise': [],
        'wellness': [],
        'medication': [],
        'sleep': []
    }
    
    # Analyze user's medical conditions for diet recommendations
    if user.medical_conditions:
        conditions = user.medical_conditions.lower()
        
        if 'diabetes' in conditions:
            recommendations['diet'].extend([
                {
                    'title': 'Low Glycemic Index Foods',
                    'description': 'Focus on foods with low GI to help manage blood sugar levels.',
                    'details': ['Whole grains', 'Legumes', 'Non-starchy vegetables', 'Lean proteins'],
                    'priority': 'high'
                },
                {
                    'title': 'Regular Meal Timing',
                    'description': 'Eat meals at consistent times to help stabilize blood sugar.',
                    'details': ['Breakfast: 7-8 AM', 'Lunch: 12-1 PM', 'Dinner: 6-7 PM', 'Small healthy snacks between meals'],
                    'priority': 'high'
                }
            ])
        
        if 'heart' in conditions or 'hypertension' in conditions:
            recommendations['diet'].extend([
                {
                    'title': 'DASH Diet Principles',
                    'description': 'Follow heart-healthy eating patterns to support cardiovascular health.',
                    'details': ['Limit sodium to 2,300mg daily', 'Increase potassium-rich foods', 'Choose lean proteins', 'Include plenty of fruits and vegetables'],
                    'priority': 'high'
                },
                {
                    'title': 'Omega-3 Rich Foods',
                    'description': 'Include foods high in omega-3 fatty acids for heart health.',
                    'details': ['Fatty fish (salmon, mackerel)', 'Walnuts', 'Flaxseeds', 'Chia seeds'],
                    'priority': 'medium'
                }
            ])
        
        if 'arthritis' in conditions or 'joint' in conditions:
            recommendations['diet'].extend([
                {
                    'title': 'Anti-Inflammatory Foods',
                    'description': 'Include foods that help reduce inflammation and joint pain.',
                    'details': ['Leafy greens', 'Berries', 'Turmeric', 'Ginger', 'Olive oil'],
                    'priority': 'medium'
                }
            ])
            
            recommendations['exercise'].extend([
                {
                    'title': 'Low-Impact Joint Exercises',
                    'description': 'Gentle exercises to maintain joint flexibility without strain.',
                    'details': ['Water aerobics', 'Tai Chi', 'Gentle yoga', 'Range of motion exercises'],
                    'priority': 'high'
                }
            ])
    
    # Analyze recent logs for personalized recommendations
    if recent_logs:
        avg_mood = sum([log.mood_rating for log in recent_logs if log.mood_rating]) / len([log for log in recent_logs if log.mood_rating]) if any(log.mood_rating for log in recent_logs) else 0
        avg_energy = sum([log.energy_level for log in recent_logs if log.energy_level]) / len([log for log in recent_logs if log.energy_level]) if any(log.energy_level for log in recent_logs) else 0
        avg_sleep = sum([log.sleep_quality for log in recent_logs if log.sleep_quality]) / len([log for log in recent_logs if log.sleep_quality]) if any(log.sleep_quality for log in recent_logs) else 0
        
        if avg_mood < 6:
            recommendations['wellness'].extend([
                {
                    'title': 'Mood-Boosting Activities',
                    'description': 'Activities that can help improve your overall mood and mental well-being.',
                    'details': ['Spend time in nature', 'Listen to uplifting music', 'Connect with friends/family', 'Practice gratitude journaling'],
                    'priority': 'high'
                },
                {
                    'title': 'Mood-Supporting Nutrients',
                    'description': 'Include foods that support mental health and mood stability.',
                    'details': ['Dark chocolate', 'Bananas', 'Spinach', 'Salmon', 'Greek yogurt'],
                    'priority': 'medium'
                }
            ])
        
        if avg_energy < 6:
            recommendations['wellness'].extend([
                {
                    'title': 'Energy-Boosting Strategies',
                    'description': 'Natural ways to increase your energy levels throughout the day.',
                    'details': ['Stay hydrated', 'Take short walks', 'Get morning sunlight', 'Avoid large heavy meals'],
                    'priority': 'high'
                }
            ])
            
            recommendations['diet'].extend([
                {
                    'title': 'Energy-Supporting Foods',
                    'description': 'Foods that provide sustained energy throughout the day.',
                    'details': ['Complex carbohydrates', 'Lean proteins', 'Iron-rich foods', 'B-vitamin rich foods'],
                    'priority': 'medium'
                }
            ])
        
        if avg_sleep < 6:
            recommendations['sleep'].extend([
                {
                    'title': 'Sleep Hygiene Practices',
                    'description': 'Establish healthy habits for better sleep quality.',
                    'details': ['Consistent bedtime routine', 'Avoid screens 1 hour before bed', 'Keep bedroom cool and dark', 'Limit caffeine after 2 PM'],
                    'priority': 'high'
                },
                {
                    'title': 'Sleep-Promoting Foods',
                    'description': 'Foods that can help improve sleep quality when consumed in the evening.',
                    'details': ['Chamomile tea', 'Tart cherries', 'Almonds', 'Turkey', 'Warm milk'],
                    'priority': 'medium'
                }
            ])
    
    # General age-appropriate recommendations
    if user.age and user.age >= 65:
        recommendations['diet'].extend([
            {
                'title': 'Calcium and Vitamin D',
                'description': 'Essential nutrients for bone health in older adults.',
                'details': ['Dairy products or fortified alternatives', 'Leafy greens', 'Canned fish with bones', 'Vitamin D supplements as recommended'],
                'priority': 'high'
            },
            {
                'title': 'Adequate Protein Intake',
                'description': 'Maintain muscle mass with sufficient protein throughout the day.',
                'details': ['Include protein at each meal', 'Aim for 1.0-1.2g per kg body weight', 'Choose varied protein sources', 'Consider protein-rich snacks'],
                'priority': 'medium'
            }
        ])
        
        recommendations['exercise'].extend([
            {
                'title': 'Balance and Fall Prevention',
                'description': 'Exercises to improve balance and reduce fall risk.',
                'details': ['Standing on one foot', 'Heel-to-toe walking', 'Tai Chi', 'Chair exercises'],
                'priority': 'high'
            },
            {
                'title': 'Strength Training for Seniors',
                'description': 'Safe resistance exercises to maintain muscle strength.',
                'details': ['Resistance bands', 'Light weights', 'Body weight exercises', '2-3 times per week'],
                'priority': 'medium'
            }
        ])
    
    # Medication reminders based on user medications
    if user.current_medications:
        recommendations['medication'].extend([
            {
                'title': 'Medication Schedule Organization',
                'description': 'Tips for managing multiple medications effectively.',
                'details': ['Use a pill organizer', 'Set daily alarms', 'Keep an updated medication list', 'Review with pharmacist regularly'],
                'priority': 'high'
            },
            {
                'title': 'Drug Interaction Awareness',
                'description': 'Stay informed about potential interactions with food and supplements.',
                'details': ['Consult pharmacist about food interactions', 'Inform all doctors about all medications', 'Avoid grapefruit with certain medications', 'Check before taking new supplements'],
                'priority': 'medium'
            }
        ])
    
    return recommendations
