from flask import Flask
from flask_sqlalchemy import SQLAlchemy
from flask_socketio import SocketIO
import os
from dotenv import load_dotenv

load_dotenv()

def create_app():
    app = Flask(__name__)
    
    # Configuration
    app.config['SECRET_KEY'] = os.getenv('SECRET_KEY', 'elderly-care-monitoring-secret-key')
    app.config['SQLALCHEMY_DATABASE_URI'] = os.getenv('DATABASE_URL', 'sqlite:///data/elderly_care.db')
    app.config['SQLALCHEMY_TRACK_MODIFICATIONS'] = False
    
    # Initialize extensions
    from .models import db
    db.init_app(app)
    
    # Initialize SocketIO
    socketio = SocketIO(app, cors_allowed_origins="*")
    
    # Register blueprints
    from .auth import auth
    from .main import main
    
    app.register_blueprint(auth, url_prefix='/auth')
    app.register_blueprint(main)
    
    # Keep the original routes for compatibility
    try:
        from .routes import main_bp
        app.register_blueprint(main_bp, url_prefix='/api')
    except ImportError:
        pass
    
    return app, socketio






