"""
Authentication routes for CS Community
"""
from flask import render_template, request, redirect, url_for, flash, session
from werkzeug.security import check_password_hash
from functools import wraps
from . import bp
from .database import get_db


def login_required(f):
    """Decorator to require login"""
    @wraps(f)
    def decorated_function(*args, **kwargs):
        if 'user_id' not in session:
            flash('Please log in to access this page.', 'error')
            return redirect(url_for('cs_community.login'))
        return f(*args, **kwargs)
    return decorated_function


def admin_required(f):
    """Decorator to require admin privileges"""
    @wraps(f)
    def decorated_function(*args, **kwargs):
        if 'user_id' not in session:
            flash('Please log in to access this page.', 'error')
            return redirect(url_for('cs_community.login'))

        db = get_db()
        user = db.execute('SELECT * FROM users WHERE id = ?', (session['user_id'],)).fetchone()
        db.close()

        if not user or not user['is_admin']:
            flash('You do not have permission to access this page.', 'error')
            return redirect(url_for('cs_community.index'))
        return f(*args, **kwargs)
    return decorated_function


def blogger_required(f):
    """Decorator to require blogger or admin privileges"""
    @wraps(f)
    def decorated_function(*args, **kwargs):
        if 'user_id' not in session:
            flash('Please log in to access this page.', 'error')
            return redirect(url_for('cs_community.login'))

        db = get_db()
        user = db.execute('SELECT * FROM users WHERE id = ?', (session['user_id'],)).fetchone()
        db.close()

        if not user or (not user['is_blogger'] and not user['is_admin']):
            flash('You do not have permission to access this page.', 'error')
            return redirect(url_for('cs_community.index'))
        return f(*args, **kwargs)
    return decorated_function


def project_manager_required(f):
    """Decorator to require project manager or admin privileges"""
    @wraps(f)
    def decorated_function(*args, **kwargs):
        if 'user_id' not in session:
            flash('Please log in to access this page.', 'error')
            return redirect(url_for('cs_community.login'))

        db = get_db()
        user = db.execute('SELECT * FROM users WHERE id = ?', (session['user_id'],)).fetchone()
        db.close()

        if not user or (not user['is_project_manager'] and not user['is_admin']):
            flash('You do not have permission to access this page.', 'error')
            return redirect(url_for('cs_community.index'))
        return f(*args, **kwargs)
    return decorated_function


@bp.route('/login', methods=['GET', 'POST'])
def login():
    """Login page"""
    if request.method == 'POST':
        username = request.form.get('username')
        password = request.form.get('password')

        db = get_db()
        user = db.execute('SELECT * FROM users WHERE username = ?', (username,)).fetchone()
        db.close()

        if user and check_password_hash(user['password_hash'], password):
            session.clear()
            session['user_id'] = user['id']
            session['username'] = user['username']
            session['is_admin'] = user['is_admin']
            session['is_blogger'] = user['is_blogger']
            session['is_project_manager'] = user['is_project_manager']
            flash('Login successful!', 'success')
            return redirect(url_for('cs_community.admin_dashboard'))
        else:
            flash('Invalid username or password.', 'error')

    return render_template('cs_community/login.html')


@bp.route('/logout')
def logout():
    """Logout"""
    session.clear()
    flash('You have been logged out.', 'success')
    return redirect(url_for('cs_community.index'))
