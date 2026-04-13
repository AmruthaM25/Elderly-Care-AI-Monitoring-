#!/usr/bin/env python3
"""
Elderly Care AI Monitoring System
Main entry point for the Flask application
"""

import os
from app import create_app
from app.models import db

# Create Flask app
app, socketio = create_app()

@app.before_first_request
def create_tables():
    """Create database tables if they don't exist"""
    db.create_all()

if __name__ == '__main__':
    # Create data directory if it doesn't exist
    if not os.path.exists('data'):
        os.makedirs('data')
    
    # Create database tables
    with app.app_context():
        db.create_all()
        print("Database tables created successfully!")
    
    # Run the application
    print("Starting Elderly Care AI Monitoring System...")
    print("Access the application at: http://localhost:5000")
    
    # Run with SocketIO for real-time features
    socketio.run(
        app,
        debug=True,
        host='0.0.0.0',
        port=5000,
        use_reloader=True
    )
