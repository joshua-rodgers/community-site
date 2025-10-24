"""
CS Community Blueprint
A self-contained Flask blueprint for community site
"""
from flask import Blueprint
import os

# Create blueprint
bp = Blueprint(
    'cs_community',
    __name__,
    template_folder='templates',
    static_folder='static',
    url_prefix='/community'
)

# Import routes after blueprint creation to avoid circular imports
from . import routes
from . import auth
from . import admin


def register_blueprint(app):
    """
    Register the blueprint with the Flask app
    This is the main function to call from the parent application
    """
    # Ensure upload directories exist
    upload_dir = os.path.join(os.path.dirname(os.path.abspath(__file__)), 'static', 'cs_community', 'media', 'uploads')
    os.makedirs(os.path.join(upload_dir, 'images'), exist_ok=True)
    os.makedirs(os.path.join(upload_dir, 'videos'), exist_ok=True)
    os.makedirs(os.path.join(upload_dir, 'background'), exist_ok=True)

    # Initialize database
    from .database import init_db
    init_db()

    # Register blueprint
    app.register_blueprint(bp)

    # Set secret key if not already set
    if not app.config.get('SECRET_KEY'):
        app.config['SECRET_KEY'] = 'dev-secret-key-change-in-production'

    # Configure upload folder
    app.config['CS_COMMUNITY_UPLOAD_FOLDER'] = upload_dir
    app.config['MAX_CONTENT_LENGTH'] = 500 * 1024 * 1024  # 500MB max file size
