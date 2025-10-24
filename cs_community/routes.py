"""
Main routes for CS Community
"""
from flask import render_template, abort
from . import bp
from .database import get_db
import os


@bp.route('/')
def index():
    """Landing page with video background"""
    db = get_db()
    bg_video = db.execute('SELECT * FROM background_video WHERE id = 1').fetchone()
    db.close()

    video_path = None
    if bg_video:
        video_path = bg_video['video_path']

    return render_template('cs_community/index.html', background_video=video_path)


@bp.route('/projects')
def projects():
    """Projects list page"""
    db = get_db()
    projects = db.execute('''
        SELECT p.*,
               (SELECT media_path FROM project_media
                WHERE project_id = p.id
                ORDER BY display_order LIMIT 1) as thumbnail
        FROM projects p
        ORDER BY p.created_at DESC
    ''').fetchall()
    db.close()

    return render_template('cs_community/projects.html', projects=projects)


@bp.route('/project/<int:project_id>')
def project_detail(project_id):
    """Project detail page"""
    db = get_db()
    project = db.execute('SELECT * FROM projects WHERE id = ?', (project_id,)).fetchone()

    if not project:
        db.close()
        abort(404)

    media = db.execute('''
        SELECT * FROM project_media
        WHERE project_id = ?
        ORDER BY display_order
    ''', (project_id,)).fetchall()
    db.close()

    return render_template('cs_community/project_detail.html', project=project, media=media)


@bp.route('/blog')
def blog():
    """Blog list page"""
    db = get_db()
    posts = db.execute('''
        SELECT * FROM blog_posts
        ORDER BY created_at DESC
    ''').fetchall()
    db.close()

    return render_template('cs_community/blog.html', posts=posts)


@bp.route('/blog/<int:post_id>')
def blog_post(post_id):
    """Blog post detail page"""
    db = get_db()
    post = db.execute('SELECT * FROM blog_posts WHERE id = ?', (post_id,)).fetchone()
    db.close()

    if not post:
        abort(404)

    return render_template('cs_community/blog_post.html', post=post)


@bp.route('/about')
def about():
    """About page"""
    db = get_db()
    about = db.execute('SELECT * FROM about_page WHERE id = 1').fetchone()
    media = db.execute('SELECT * FROM about_media ORDER BY display_order').fetchall()
    db.close()

    return render_template('cs_community/about.html', about=about, media=media)
