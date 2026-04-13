from flask_sqlalchemy import SQLAlchemy
from datetime import datetime
from werkzeug.security import generate_password_hash, check_password_hash
import json

db = SQLAlchemy()

class User(db.Model):
    id = db.Column(db.Integer, primary_key=True)
    email = db.Column(db.String(120), unique=True, nullable=False)
    password_hash = db.Column(db.String(255), nullable=False)
    name = db.Column(db.String(100), nullable=False)
    phone = db.Column(db.String(20), nullable=True)
    age = db.Column(db.Integer, nullable=True)
    gender = db.Column(db.String(10), nullable=True)
    address = db.Column(db.Text, nullable=True)
    medical_conditions = db.Column(db.Text, nullable=True)
    medications = db.Column(db.Text, nullable=True)
    allergies = db.Column(db.Text, nullable=True)
    doctor_name = db.Column(db.String(100), nullable=True)
    doctor_phone = db.Column(db.String(20), nullable=True)
    insurance_info = db.Column(db.Text, nullable=True)
    emergency_contact_name = db.Column(db.String(100), nullable=True)
    emergency_contact_phone = db.Column(db.String(20), nullable=True)
    profile_completed = db.Column(db.Boolean, default=False)
    is_active = db.Column(db.Boolean, default=True)
    last_login = db.Column(db.DateTime, nullable=True)
    created_at = db.Column(db.DateTime, default=datetime.utcnow)
    
    def set_password(self, password):
        self.password_hash = generate_password_hash(password)
    
    def check_password(self, password):
        return check_password_hash(self.password_hash, password)
    
    def __repr__(self):
        return f'<User {self.name} - {self.email}>'

class Reminder(db.Model):
    id = db.Column(db.Integer, primary_key=True)
    user_id = db.Column(db.Integer, db.ForeignKey('user.id'), nullable=False)
    title = db.Column(db.String(200), nullable=False)
    description = db.Column(db.Text, nullable=True)
    reminder_type = db.Column(db.String(50), nullable=False)  # medication, task, appointment
    time_scheduled = db.Column(db.Time, nullable=False)
    frequency = db.Column(db.String(20), nullable=False)  # daily, weekly, monthly
    is_active = db.Column(db.Boolean, default=True)
    voice_enabled = db.Column(db.Boolean, default=True)
    created_at = db.Column(db.DateTime, default=datetime.utcnow)
    
    user = db.relationship('User', backref=db.backref('reminders', lazy=True))
    
    def __repr__(self):
        return f'<Reminder {self.title}>'

class HealthMetric(db.Model):
    id = db.Column(db.Integer, primary_key=True)
    user_id = db.Column(db.Integer, db.ForeignKey('user.id'), nullable=False)
    metric_type = db.Column(db.String(50), nullable=False)  # heart_rate, steps, sleep, weight
    value = db.Column(db.Float, nullable=False)
    unit = db.Column(db.String(20), nullable=False)
    recorded_at = db.Column(db.DateTime, default=datetime.utcnow)
    source = db.Column(db.String(50), nullable=True)  # manual, sensor, wearable
    
    user = db.relationship('User', backref=db.backref('health_metrics', lazy=True))
    
    def __repr__(self):
        return f'<HealthMetric {self.metric_type}: {self.value}>'

class EmergencyContact(db.Model):
    id = db.Column(db.Integer, primary_key=True)
    user_id = db.Column(db.Integer, db.ForeignKey('user.id'), nullable=False)
    name = db.Column(db.String(100), nullable=False)
    phone = db.Column(db.String(20), nullable=False)
    relationship = db.Column(db.String(50), nullable=True)  # family, doctor, neighbor
    priority = db.Column(db.Integer, default=1)  # 1=highest priority
    is_active = db.Column(db.Boolean, default=True)
    
    user = db.relationship('User', backref=db.backref('emergency_contacts', lazy=True))
    
    def __repr__(self):
        return f'<EmergencyContact {self.name}>'

class ActivityLog(db.Model):
    id = db.Column(db.Integer, primary_key=True)
    user_id = db.Column(db.Integer, db.ForeignKey('user.id'), nullable=False)
    activity_type = db.Column(db.String(50), nullable=False)  # movement, voice_interaction, emergency
    description = db.Column(db.Text, nullable=True)
    confidence_score = db.Column(db.Float, nullable=True)
    location = db.Column(db.String(100), nullable=True)
    timestamp = db.Column(db.DateTime, default=datetime.utcnow)
    
    user = db.relationship('User', backref=db.backref('activity_logs', lazy=True))
    
    def __repr__(self):
        return f'<ActivityLog {self.activity_type}>'

class EmergencyAlert(db.Model):
    id = db.Column(db.Integer, primary_key=True)
    user_id = db.Column(db.Integer, db.ForeignKey('user.id'), nullable=False)
    alert_type = db.Column(db.String(50), nullable=False)  # fall, panic, health_anomaly
    severity = db.Column(db.String(20), nullable=False)  # low, medium, high, critical
    status = db.Column(db.String(20), default='active')  # active, resolved, false_alarm
    description = db.Column(db.Text, nullable=True)
    triggered_at = db.Column(db.DateTime, default=datetime.utcnow)
    resolved_at = db.Column(db.DateTime, nullable=True)
    contacts_notified = db.Column(db.Text, nullable=True)  # JSON list of contacted people
    
    user = db.relationship('User', backref=db.backref('emergency_alerts', lazy=True))
    
    def get_contacts_notified(self):
        return json.loads(self.contacts_notified) if self.contacts_notified else []
    
    def set_contacts_notified(self, contacts_list):
        self.contacts_notified = json.dumps(contacts_list)
    
    def __repr__(self):
        return f'<EmergencyAlert {self.alert_type}>'

class VoiceInteraction(db.Model):
    id = db.Column(db.Integer, primary_key=True)
    user_id = db.Column(db.Integer, db.ForeignKey('user.id'), nullable=False)
    interaction_type = db.Column(db.String(50), nullable=False)  # command, response, conversation
    user_input = db.Column(db.Text, nullable=True)
    ai_response = db.Column(db.Text, nullable=True)
    confidence_score = db.Column(db.Float, nullable=True)
    timestamp = db.Column(db.DateTime, default=datetime.utcnow)
    
    user = db.relationship('User', backref=db.backref('voice_interactions', lazy=True))
    
    def __repr__(self):
        return f'<VoiceInteraction {self.interaction_type}>'

class WellnessReport(db.Model):
    id = db.Column(db.Integer, primary_key=True)
    user_id = db.Column(db.Integer, db.ForeignKey('user.id'), nullable=False)
    date = db.Column(db.Date, nullable=False)
    overall_score = db.Column(db.Float, nullable=False)  # 0-100
    activity_score = db.Column(db.Float, nullable=False)
    sleep_score = db.Column(db.Float, nullable=False)
    medication_compliance = db.Column(db.Float, nullable=False)
    social_interaction_score = db.Column(db.Float, nullable=False)
    notes = db.Column(db.Text, nullable=True)
    created_at = db.Column(db.DateTime, default=datetime.utcnow)
    
    user = db.relationship('User', backref=db.backref('wellness_reports', lazy=True))
    
    def __repr__(self):
        return f'<WellnessReport {self.date}>'

class CognitiveGame(db.Model):
    id = db.Column(db.Integer, primary_key=True)
    name = db.Column(db.String(100), nullable=False)
    description = db.Column(db.Text, nullable=True)
    category = db.Column(db.String(50), nullable=False)  # memory, attention, logic
    difficulty_levels = db.Column(db.Integer, default=5)
    is_active = db.Column(db.Boolean, default=True)
    
    def __repr__(self):
        return f'<CognitiveGame {self.name}>'

class GameSession(db.Model):
    id = db.Column(db.Integer, primary_key=True)
    user_id = db.Column(db.Integer, db.ForeignKey('user.id'), nullable=False)
    game_id = db.Column(db.Integer, db.ForeignKey('cognitive_game.id'), nullable=False)
    difficulty_level = db.Column(db.Integer, nullable=False)
    score = db.Column(db.Float, nullable=False)
    duration_seconds = db.Column(db.Integer, nullable=False)
    completed = db.Column(db.Boolean, default=False)
    played_at = db.Column(db.DateTime, default=datetime.utcnow)
    
    user = db.relationship('User', backref=db.backref('game_sessions', lazy=True))
    game = db.relationship('CognitiveGame', backref=db.backref('sessions', lazy=True))
    
    def __repr__(self):
        return f'<GameSession {self.game.name}: {self.score}>'

class DailyLog(db.Model):
    id = db.Column(db.Integer, primary_key=True)
    user_id = db.Column(db.Integer, db.ForeignKey('user.id'), nullable=False)
    date = db.Column(db.Date, nullable=False)
    mood_rating = db.Column(db.Integer, nullable=True)  # 1-10 scale
    energy_level = db.Column(db.Integer, nullable=True)  # 1-10 scale
    pain_level = db.Column(db.Integer, nullable=True)  # 1-10 scale
    sleep_quality = db.Column(db.Integer, nullable=True)  # 1-10 scale
    appetite = db.Column(db.String(50), nullable=True)  # poor, fair, good, excellent
    symptoms = db.Column(db.Text, nullable=True)
    activities = db.Column(db.Text, nullable=True)
    medication_taken = db.Column(db.Boolean, default=False)
    exercise_done = db.Column(db.Boolean, default=False)
    social_interaction = db.Column(db.Boolean, default=False)
    notes = db.Column(db.Text, nullable=True)
    created_at = db.Column(db.DateTime, default=datetime.utcnow)
    
    user = db.relationship('User', backref=db.backref('daily_logs', lazy=True))
    
    def __repr__(self):
        return f'<DailyLog {self.date} - Mood: {self.mood_rating}>'

class UserSession(db.Model):
    id = db.Column(db.String(255), primary_key=True)
    user_id = db.Column(db.Integer, db.ForeignKey('user.id'), nullable=False)
    created_at = db.Column(db.DateTime, default=datetime.utcnow)
    expires_at = db.Column(db.DateTime, nullable=False)
    is_active = db.Column(db.Boolean, default=True)
    
    user = db.relationship('User', backref=db.backref('sessions', lazy=True))
    
    def __repr__(self):
        return f'<UserSession {self.id}>'
