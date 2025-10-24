"""
Database management for CS Community Blueprint
Uses SQLite3 without SQLAlchemy
"""
import sqlite3
import os
from datetime import datetime
from werkzeug.security import generate_password_hash


def get_db_path():
    """Get the absolute path to the database file"""
    return os.path.join(os.path.dirname(os.path.abspath(__file__)), 'cs_community.db')


def get_db():
    """Get database connection"""
    db = sqlite3.connect(get_db_path())
    db.row_factory = sqlite3.Row
    return db


def init_db():
    """Initialize the database with schema"""
    db = get_db()
    cursor = db.cursor()

    # Users table
    cursor.execute('''
        CREATE TABLE IF NOT EXISTS users (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            username TEXT UNIQUE NOT NULL,
            password_hash TEXT NOT NULL,
            is_admin INTEGER DEFAULT 0,
            is_blogger INTEGER DEFAULT 0,
            is_project_manager INTEGER DEFAULT 0,
            created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP
        )
    ''')

    # Projects table
    cursor.execute('''
        CREATE TABLE IF NOT EXISTS projects (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            title TEXT NOT NULL,
            short_description TEXT NOT NULL,
            full_description TEXT NOT NULL,
            live_url TEXT,
            created_by INTEGER,
            created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
            updated_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
            FOREIGN KEY (created_by) REFERENCES users (id)
        )
    ''')

    # Project media table
    cursor.execute('''
        CREATE TABLE IF NOT EXISTS project_media (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            project_id INTEGER NOT NULL,
            media_path TEXT NOT NULL,
            media_type TEXT NOT NULL,
            display_order INTEGER DEFAULT 0,
            FOREIGN KEY (project_id) REFERENCES projects (id) ON DELETE CASCADE
        )
    ''')

    # Blog posts table
    cursor.execute('''
        CREATE TABLE IF NOT EXISTS blog_posts (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            title TEXT NOT NULL,
            short_description TEXT NOT NULL,
            full_content TEXT NOT NULL,
            image_path TEXT,
            created_by INTEGER,
            created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
            updated_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
            FOREIGN KEY (created_by) REFERENCES users (id)
        )
    ''')

    # About page table
    cursor.execute('''
        CREATE TABLE IF NOT EXISTS about_page (
            id INTEGER PRIMARY KEY,
            content TEXT NOT NULL,
            updated_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP
        )
    ''')

    # About page media table
    cursor.execute('''
        CREATE TABLE IF NOT EXISTS about_media (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            media_path TEXT NOT NULL,
            media_type TEXT NOT NULL,
            display_order INTEGER DEFAULT 0
        )
    ''')

    # Background video table
    cursor.execute('''
        CREATE TABLE IF NOT EXISTS background_video (
            id INTEGER PRIMARY KEY,
            video_path TEXT NOT NULL,
            updated_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP
        )
    ''')

    # Media library table
    cursor.execute('''
        CREATE TABLE IF NOT EXISTS media_library (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            user_id INTEGER NOT NULL,
            filename TEXT NOT NULL,
            file_path TEXT NOT NULL,
            media_type TEXT NOT NULL,
            uploaded_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
            FOREIGN KEY (user_id) REFERENCES users (id) ON DELETE CASCADE
        )
    ''')

    # Create default admin user if no users exist
    cursor.execute('SELECT COUNT(*) FROM users')
    if cursor.fetchone()[0] == 0:
        cursor.execute('''
            INSERT INTO users (username, password_hash, is_admin, is_blogger, is_project_manager)
            VALUES (?, ?, 1, 1, 1)
        ''', ('admin', generate_password_hash('admin123')))

    # Create default about page if none exists
    cursor.execute('SELECT COUNT(*) FROM about_page')
    if cursor.fetchone()[0] == 0:
        cursor.execute('''
            INSERT INTO about_page (id, content) VALUES (1, ?)
        ''', ('Welcome to our community! Edit this content in the admin panel.',))

    db.commit()
    db.close()


def query_db(query, args=(), one=False):
    """Execute a query and return results"""
    db = get_db()
    cur = db.execute(query, args)
    rv = cur.fetchall()
    db.commit()
    db.close()
    return (rv[0] if rv else None) if one else rv


def execute_db(query, args=()):
    """Execute a query that doesn't return results"""
    db = get_db()
    cur = db.execute(query, args)
    db.commit()
    last_id = cur.lastrowid
    db.close()
    return last_id
