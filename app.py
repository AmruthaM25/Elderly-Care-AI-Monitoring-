#!/usr/bin/env python3
"""
Agentic AI for Elderly Care Monitoring
Main Application Entry Point
"""

import os
import sys
from flask import Flask
from flask_socketio import SocketIO

# Add the current directory to Python path
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))

from app import create_app
from app.models import db, User, Reminder, EmergencyContact, HealthMetric, ActivityLog, EmergencyAlert, WellnessReport, CognitiveGame, GameSession, VoiceInteraction

def create_application():
    """Create and configure the Flask application"""
    app, socketio = create_app()
    
    # Create database tables
    with app.app_context():
        # Ensure data directory exists
        os.makedirs('data', exist_ok=True)
        
        # Create all database tables
        db.create_all()
        
        # Initialize cognitive games if they don't exist
        initialize_cognitive_games()
        
        print("Database initialized successfully!")
        print("🏠 Agentic AI for Elderly Care Monitoring System Ready!")
        print("="*60)
        print("🌟 Features Available:")
        print("  • AI Voice Assistant with natural conversation")
        print("  • Smart medication & task reminders")
        print("  • Emergency detection & alert system")
        print("  • Health monitoring & predictive analytics")
        print("  • Family connectivity & wellness reports")
        print("  • Cognitive wellness games")
        print("  • Beautiful blue-themed 3D interface")
        print("="*60)
    
    return app, socketio

def initialize_cognitive_games():
    """Initialize cognitive games in the database"""
    try:
        # Check if games already exist
        if CognitiveGame.query.first():
            return
        
        games = [
            CognitiveGame(
                name="Memory Match",
                description="Match pairs of cards to test memory",
                category="memory",
                difficulty_levels=5
            ),
            CognitiveGame(
                name="Number Sequence",
                description="Remember and repeat number sequences",
                category="memory",
                difficulty_levels=4
            ),
            CognitiveGame(
                name="Pattern Recognition",
                description="Identify patterns in sequences",
                category="attention",
                difficulty_levels=5
            ),
            CognitiveGame(
                name="Word Association",
                description="Find connections between words",
                category="logic",
                difficulty_levels=3
            ),
            CognitiveGame(
                name="Color Stroop",
                description="Name colors while ignoring word meanings",
                category="attention",
                difficulty_levels=4
            )
        ]
        
        for game in games:
            db.session.add(game)
        
        db.session.commit()
        print("Cognitive games initialized!")
        
    except Exception as e:
        print(f"Error initializing cognitive games: {e}")
        db.session.rollback()

if __name__ == '__main__':
    try:
        app, socketio = create_application()
        
        print("🚀 Starting Agentic AI Elderly Care Monitoring System...")
        print("📱 Open your browser and navigate to: http://localhost:5000")
        print("🎯 System Status: ACTIVE")
        print("🔊 Voice Assistant: READY")
        print("🚨 Emergency System: STANDBY")
        print("📊 Health Monitor: ONLINE")
        print()
        print("💡 Quick Start Tips:")
        print("  - Click the microphone icon to start voice interaction")
        print("  - Use the 'Add Reminder' button to set medication alerts")
        print("  - Configure emergency contacts in Settings")
        print("  - Try the 'Simulate Health Data' button for demo")
        print()
        print("⚡ Press Ctrl+C to stop the server")
        print("="*60)
        
        # Run the application
        socketio.run(app, 
                    host='0.0.0.0', 
                    port=5000, 
                    debug=True, 
                    allow_unsafe_werkzeug=True)
        
    except KeyboardInterrupt:
        print("\n🛑 Server stopped by user")
        print("👋 Thank you for using the Elderly Care Monitoring System!")
        sys.exit(0)
    except Exception as e:
        print(f"❌ Error starting application: {e}")
        print("🔧 Please check your configuration and try again")
        sys.exit(1)



'
