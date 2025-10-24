"""
Test Application for CS Community Blueprint

This is a simple Flask application for testing the cs_community blueprint.
To run:
    python app.py

Then visit http://localhost:5000/community in your browser.

Default admin credentials:
    Username: admin
    Password: admin123
"""
from flask import Flask, redirect, url_for

# Create Flask app
app = Flask(__name__)
app.config['SECRET_KEY'] = 'test-secret-key-change-in-production'

# Import and register the blueprint
from cs_community import register_blueprint
register_blueprint(app)

# Root redirect to community blueprint
@app.route('/')
def index():
    return redirect(url_for('cs_community.index'))

if __name__ == '__main__':
    # Run the app
    # For PythonAnywhere, debug should be False
    # For local testing, debug=True is helpful
    app.run(debug=True, host='0.0.0.0', port=5000)
