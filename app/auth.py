from flask import Blueprint, render_template, request, redirect, url_for, flash, session, jsonify
from werkzeug.security import generate_password_hash
from app import db
from app.models import User, UserSession
import secrets
from datetime import datetime, timedelta
import os

auth = Blueprint('auth', __name__)

@auth.route('/login', methods=['GET', 'POST'])
def login():
    if request.method == 'POST':
        email = request.form.get('email')
        password = request.form.get('password')
        
        if not email or not password:
            flash('Please provide both email and password', 'error')
            return render_template('auth/login.html')
        
        user = User.query.filter_by(email=email).first()
        
        if user and user.check_password(password):
            # Create user session
            session_id = secrets.token_urlsafe(32)
            expires_at = datetime.utcnow() + timedelta(days=30)
            
            user_session = UserSession(
                id=session_id,
                user_id=user.id,
                expires_at=expires_at
            )
            
            db.session.add(user_session)
            user.last_login = datetime.utcnow()
            user.is_active = True
            db.session.commit()
            
            session['user_id'] = user.id
            session['session_id'] = session_id
            
            flash('Login successful!', 'success')
            
            # Redirect to profile completion if profile is incomplete
            if not user.profile_completed:
                return redirect(url_for('main.profile_setup'))
            
            return redirect(url_for('main.dashboard'))
        else:
            flash('Invalid email or password', 'error')
    
    return render_template('auth/login.html')

@auth.route('/register', methods=['GET', 'POST'])
def register():
    if request.method == 'POST':
        email = request.form.get('email')
        password = request.form.get('password')
        confirm_password = request.form.get('confirm_password')
        name = request.form.get('name')
        
        # Validation
        if not all([email, password, confirm_password, name]):
            flash('Please fill in all required fields', 'error')
            return render_template('auth/register.html')
        
        if password != confirm_password:
            flash('Passwords do not match', 'error')
            return render_template('auth/register.html')
        
        if len(password) < 6:
            flash('Password must be at least 6 characters long', 'error')
            return render_template('auth/register.html')
        
        # Check if user already exists
        existing_user = User.query.filter_by(email=email).first()
        if existing_user:
            flash('Email address already registered', 'error')
            return render_template('auth/register.html')
        
        # Create new user
        user = User(
            email=email,
            name=name
        )
        user.set_password(password)
        
        try:
            db.session.add(user)
            db.session.commit()
            
            # Create user session
            session_id = secrets.token_urlsafe(32)
            expires_at = datetime.utcnow() + timedelta(days=30)
            
            user_session = UserSession(
                id=session_id,
                user_id=user.id,
                expires_at=expires_at
            )
            
            db.session.add(user_session)
            db.session.commit()
            
            session['user_id'] = user.id
            session['session_id'] = session_id
            
            flash('Registration successful! Please complete your profile.', 'success')
            return redirect(url_for('main.profile_setup'))
            
        except Exception as e:
            db.session.rollback()
            flash('Registration failed. Please try again.', 'error')
            return render_template('auth/register.html')
    
    return render_template('auth/register.html')

@auth.route('/logout')
def logout():
    user_id = session.get('user_id')
    session_id = session.get('session_id')
    
    if user_id and session_id:
        # Deactivate user session
        user_session = UserSession.query.filter_by(id=session_id, user_id=user_id).first()
        if user_session:
            user_session.is_active = False
            db.session.commit()
    
    session.clear()
    flash('You have been logged out successfully', 'info')
    return redirect(url_for('auth.login'))

def login_required(f):
    """Decorator to require login for certain routes"""
    from functools import wraps
    
    @wraps(f)
    def decorated_function(*args, **kwargs):
        user_id = session.get('user_id')
        session_id = session.get('session_id')
        
        if not user_id or not session_id:
            flash('Please log in to access this page', 'error')
            return redirect(url_for('auth.login'))
        
        # Check if session is valid
        user_session = UserSession.query.filter_by(
            id=session_id, 
            user_id=user_id, 
            is_active=True
        ).first()
        
        if not user_session or user_session.expires_at < datetime.utcnow():
            session.clear()
            flash('Your session has expired. Please log in again.', 'error')
            return redirect(url_for('auth.login'))
        
        # Make user available in the route
        request.current_user = User.query.get(user_id)
        
        return f(*args, **kwargs)
    
    return decorated_function

@auth.route('/check_session')
def check_session():
    """API endpoint to check if user session is valid"""
    user_id = session.get('user_id')
    session_id = session.get('session_id')
    
    if not user_id or not session_id:
        return jsonify({'valid': False})
    
    user_session = UserSession.query.filter_by(
        id=session_id,
        user_id=user_id,
        is_active=True
    ).first()
    
    if not user_session or user_session.expires_at < datetime.utcnow():
        return jsonify({'valid': False})
    
    return jsonify({'valid': True})
