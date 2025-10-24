"""
Admin routes for CS Community
"""
from flask import render_template, request, redirect, url_for, flash, session, current_app
from werkzeug.security import generate_password_hash
from werkzeug.utils import secure_filename
from . import bp
from .database import get_db
from .auth import login_required, admin_required, blogger_required, project_manager_required
import os
import uuid
import sqlite3


ALLOWED_IMAGE_EXTENSIONS = {'png', 'jpg', 'jpeg', 'gif', 'webp'}
ALLOWED_VIDEO_EXTENSIONS = {'mp4', 'webm', 'mov', 'avi'}


def allowed_file(filename, file_type='image'):
    """Check if file extension is allowed"""
    if '.' not in filename:
        return False
    ext = filename.rsplit('.', 1)[1].lower()
    if file_type == 'image':
        return ext in ALLOWED_IMAGE_EXTENSIONS
    elif file_type == 'video':
        return ext in ALLOWED_VIDEO_EXTENSIONS
    else:
        return ext in ALLOWED_IMAGE_EXTENSIONS or ext in ALLOWED_VIDEO_EXTENSIONS


def save_upload(file, file_type='image'):
    """Save uploaded file and return the path"""
    if file and allowed_file(file.filename, file_type):
        filename = secure_filename(file.filename)
        # Add UUID to prevent name collisions
        name, ext = os.path.splitext(filename)
        filename = f"{name}_{uuid.uuid4().hex[:8]}{ext}"

        # Determine subfolder
        subfolder = 'images' if file_type == 'image' else 'videos'
        upload_path = os.path.join(
            os.path.dirname(os.path.abspath(__file__)),
            'static', 'cs_community', 'media', 'uploads', subfolder
        )
        os.makedirs(upload_path, exist_ok=True)

        filepath = os.path.join(upload_path, filename)
        file.save(filepath)

        # Return relative path for storage in database
        return f'cs_community/media/uploads/{subfolder}/{filename}'
    return None


@bp.route('/admin')
@login_required
def admin_dashboard():
    """Admin dashboard"""
    db = get_db()
    user = db.execute('SELECT * FROM users WHERE id = ?', (session['user_id'],)).fetchone()

    # Get counts
    project_count = db.execute('SELECT COUNT(*) as count FROM projects').fetchone()['count']
    blog_count = db.execute('SELECT COUNT(*) as count FROM blog_posts').fetchone()['count']
    user_count = db.execute('SELECT COUNT(*) as count FROM users').fetchone()['count']
    db.close()

    return render_template('cs_community/admin/dashboard.html',
                         user=user,
                         project_count=project_count,
                         blog_count=blog_count,
                         user_count=user_count)


# ============= PROJECT MANAGEMENT =============

@bp.route('/admin/projects')
@project_manager_required
def admin_projects():
    """Manage projects"""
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

    return render_template('cs_community/admin/manage_projects.html', projects=projects)


@bp.route('/admin/project/new', methods=['GET', 'POST'])
@project_manager_required
def admin_new_project():
    """Create new project"""
    if request.method == 'POST':
        title = request.form.get('title')
        short_desc = request.form.get('short_description')
        full_desc = request.form.get('full_description')
        live_url = request.form.get('live_url')

        if not title or not short_desc or not full_desc:
            flash('Title, short description, and full description are required.', 'error')
            return redirect(url_for('cs_community.admin_new_project'))

        db = get_db()
        cursor = db.cursor()
        cursor.execute('''
            INSERT INTO projects (title, short_description, full_description, live_url, created_by)
            VALUES (?, ?, ?, ?, ?)
        ''', (title, short_desc, full_desc, live_url, session['user_id']))

        project_id = cursor.lastrowid

        # Handle media uploads
        if 'media_files' in request.files:
            files = request.files.getlist('media_files')
            for i, file in enumerate(files):
                if file and file.filename:
                    # Determine file type
                    ext = file.filename.rsplit('.', 1)[1].lower()
                    file_type = 'video' if ext in ALLOWED_VIDEO_EXTENSIONS else 'image'
                    media_path = save_upload(file, file_type)

                    if media_path:
                        cursor.execute('''
                            INSERT INTO project_media (project_id, media_path, media_type, display_order)
                            VALUES (?, ?, ?, ?)
                        ''', (project_id, media_path, file_type, i))

        # Handle media library selections
        media_ids = request.form.getlist('media_library')
        if media_ids:
            for i, media_id in enumerate(media_ids):
                media = db.execute('SELECT * FROM media_library WHERE id = ? AND user_id = ?',
                                 (media_id, session['user_id'])).fetchone()
                if media:
                    cursor.execute('''
                        INSERT INTO project_media (project_id, media_path, media_type, display_order)
                        VALUES (?, ?, ?, ?)
                    ''', (project_id, media['file_path'], media['media_type'], i + len(files)))

        db.commit()
        db.close()

        flash('Project created successfully!', 'success')
        return redirect(url_for('cs_community.admin_projects'))

    # Get user's media library
    db = get_db()
    media_library = db.execute('''
        SELECT * FROM media_library WHERE user_id = ? ORDER BY uploaded_at DESC
    ''', (session['user_id'],)).fetchall()
    db.close()

    return render_template('cs_community/admin/edit_project.html', project=None, media_library=media_library)


@bp.route('/admin/project/<int:project_id>/edit', methods=['GET', 'POST'])
@project_manager_required
def admin_edit_project(project_id):
    """Edit project"""
    db = get_db()
    project = db.execute('SELECT * FROM projects WHERE id = ?', (project_id,)).fetchone()

    if not project:
        db.close()
        flash('Project not found.', 'error')
        return redirect(url_for('cs_community.admin_projects'))

    if request.method == 'POST':
        title = request.form.get('title')
        short_desc = request.form.get('short_description')
        full_desc = request.form.get('full_description')
        live_url = request.form.get('live_url')

        if not title or not short_desc or not full_desc:
            flash('Title, short description, and full description are required.', 'error')
            return redirect(url_for('cs_community.admin_edit_project', project_id=project_id))

        cursor = db.cursor()
        cursor.execute('''
            UPDATE projects
            SET title = ?, short_description = ?, full_description = ?, live_url = ?,
                updated_at = CURRENT_TIMESTAMP
            WHERE id = ?
        ''', (title, short_desc, full_desc, live_url, project_id))

        # Handle new media uploads
        if 'media_files' in request.files:
            files = request.files.getlist('media_files')
            # Get current max display order
            max_order = db.execute('''
                SELECT COALESCE(MAX(display_order), -1) as max_order
                FROM project_media WHERE project_id = ?
            ''', (project_id,)).fetchone()['max_order']

            for i, file in enumerate(files):
                if file and file.filename:
                    ext = file.filename.rsplit('.', 1)[1].lower()
                    file_type = 'video' if ext in ALLOWED_VIDEO_EXTENSIONS else 'image'
                    media_path = save_upload(file, file_type)

                    if media_path:
                        cursor.execute('''
                            INSERT INTO project_media (project_id, media_path, media_type, display_order)
                            VALUES (?, ?, ?, ?)
                        ''', (project_id, media_path, file_type, max_order + 1 + i))

        db.commit()
        db.close()

        flash('Project updated successfully!', 'success')
        return redirect(url_for('cs_community.admin_projects'))

    media = db.execute('''
        SELECT * FROM project_media WHERE project_id = ? ORDER BY display_order
    ''', (project_id,)).fetchall()

    media_library = db.execute('''
        SELECT * FROM media_library WHERE user_id = ? ORDER BY uploaded_at DESC
    ''', (session['user_id'],)).fetchall()

    db.close()

    return render_template('cs_community/admin/edit_project.html',
                         project=project,
                         media=media,
                         media_library=media_library)


@bp.route('/admin/project/<int:project_id>/delete', methods=['POST'])
@project_manager_required
def admin_delete_project(project_id):
    """Delete project"""
    db = get_db()
    db.execute('DELETE FROM projects WHERE id = ?', (project_id,))
    db.commit()
    db.close()

    flash('Project deleted successfully!', 'success')
    return redirect(url_for('cs_community.admin_projects'))


@bp.route('/admin/project/media/<int:media_id>/delete', methods=['POST'])
@project_manager_required
def admin_delete_project_media(media_id):
    """Delete project media"""
    db = get_db()
    media = db.execute('SELECT * FROM project_media WHERE id = ?', (media_id,)).fetchone()

    if media:
        # Delete file from filesystem
        file_path = os.path.join(
            os.path.dirname(os.path.abspath(__file__)),
            'static', media['media_path']
        )
        if os.path.exists(file_path):
            os.remove(file_path)

        # Delete from database
        db.execute('DELETE FROM project_media WHERE id = ?', (media_id,))
        db.commit()

    db.close()
    return redirect(request.referrer or url_for('cs_community.admin_projects'))


# ============= BLOG MANAGEMENT =============

@bp.route('/admin/blog')
@blogger_required
def admin_blog():
    """Manage blog posts"""
    db = get_db()
    posts = db.execute('SELECT * FROM blog_posts ORDER BY created_at DESC').fetchall()
    db.close()

    return render_template('cs_community/admin/manage_blog.html', posts=posts)


@bp.route('/admin/blog/new', methods=['GET', 'POST'])
@blogger_required
def admin_new_blog():
    """Create new blog post"""
    if request.method == 'POST':
        title = request.form.get('title')
        short_desc = request.form.get('short_description')
        full_content = request.form.get('full_content')

        if not title or not short_desc or not full_content:
            flash('Title, short description, and full content are required.', 'error')
            return redirect(url_for('cs_community.admin_new_blog'))

        # Handle image upload
        image_path = None
        if 'image' in request.files:
            file = request.files['image']
            if file and file.filename:
                image_path = save_upload(file, 'image')

        # Handle media library selection
        if not image_path:
            media_id = request.form.get('media_library_image')
            if media_id:
                db = get_db()
                media = db.execute('SELECT * FROM media_library WHERE id = ? AND user_id = ?',
                                 (media_id, session['user_id'])).fetchone()
                if media:
                    image_path = media['file_path']
                db.close()

        db = get_db()
        db.execute('''
            INSERT INTO blog_posts (title, short_description, full_content, image_path, created_by)
            VALUES (?, ?, ?, ?, ?)
        ''', (title, short_desc, full_content, image_path, session['user_id']))
        db.commit()
        db.close()

        flash('Blog post created successfully!', 'success')
        return redirect(url_for('cs_community.admin_blog'))

    # Get user's media library
    db = get_db()
    media_library = db.execute('''
        SELECT * FROM media_library WHERE user_id = ? AND media_type = "image" ORDER BY uploaded_at DESC
    ''', (session['user_id'],)).fetchall()
    db.close()

    return render_template('cs_community/admin/edit_blog.html', post=None, media_library=media_library)


@bp.route('/admin/blog/<int:post_id>/edit', methods=['GET', 'POST'])
@blogger_required
def admin_edit_blog(post_id):
    """Edit blog post"""
    db = get_db()
    post = db.execute('SELECT * FROM blog_posts WHERE id = ?', (post_id,)).fetchone()

    if not post:
        db.close()
        flash('Blog post not found.', 'error')
        return redirect(url_for('cs_community.admin_blog'))

    if request.method == 'POST':
        title = request.form.get('title')
        short_desc = request.form.get('short_description')
        full_content = request.form.get('full_content')

        if not title or not short_desc or not full_content:
            flash('Title, short description, and full content are required.', 'error')
            return redirect(url_for('cs_community.admin_edit_blog', post_id=post_id))

        # Handle image upload
        image_path = post['image_path']
        if 'image' in request.files:
            file = request.files['image']
            if file and file.filename:
                new_path = save_upload(file, 'image')
                if new_path:
                    image_path = new_path

        db.execute('''
            UPDATE blog_posts
            SET title = ?, short_description = ?, full_content = ?, image_path = ?,
                updated_at = CURRENT_TIMESTAMP
            WHERE id = ?
        ''', (title, short_desc, full_content, image_path, post_id))
        db.commit()
        db.close()

        flash('Blog post updated successfully!', 'success')
        return redirect(url_for('cs_community.admin_blog'))

    media_library = db.execute('''
        SELECT * FROM media_library WHERE user_id = ? AND media_type = "image" ORDER BY uploaded_at DESC
    ''', (session['user_id'],)).fetchall()
    db.close()

    return render_template('cs_community/admin/edit_blog.html', post=post, media_library=media_library)


@bp.route('/admin/blog/<int:post_id>/delete', methods=['POST'])
@blogger_required
def admin_delete_blog(post_id):
    """Delete blog post"""
    db = get_db()
    db.execute('DELETE FROM blog_posts WHERE id = ?', (post_id,))
    db.commit()
    db.close()

    flash('Blog post deleted successfully!', 'success')
    return redirect(url_for('cs_community.admin_blog'))


# ============= USER MANAGEMENT =============

@bp.route('/admin/users')
@admin_required
def admin_users():
    """Manage users"""
    db = get_db()
    users = db.execute('SELECT * FROM users ORDER BY created_at DESC').fetchall()
    db.close()

    return render_template('cs_community/admin/manage_users.html', users=users)


@bp.route('/admin/user/new', methods=['POST'])
@admin_required
def admin_new_user():
    """Create new user"""
    username = request.form.get('username')
    password = request.form.get('password')
    is_admin = 1 if request.form.get('is_admin') else 0
    is_blogger = 1 if request.form.get('is_blogger') else 0
    is_project_manager = 1 if request.form.get('is_project_manager') else 0

    if not username or not password:
        flash('Username and password are required.', 'error')
        return redirect(url_for('cs_community.admin_users'))

    db = get_db()
    try:
        db.execute('''
            INSERT INTO users (username, password_hash, is_admin, is_blogger, is_project_manager)
            VALUES (?, ?, ?, ?, ?)
        ''', (username, generate_password_hash(password), is_admin, is_blogger, is_project_manager))
        db.commit()
        flash('User created successfully!', 'success')
    except sqlite3.IntegrityError:
        flash('Username already exists.', 'error')
    finally:
        db.close()

    return redirect(url_for('cs_community.admin_users'))


@bp.route('/admin/user/<int:user_id>/edit', methods=['POST'])
@admin_required
def admin_edit_user(user_id):
    """Edit user"""
    username = request.form.get('username')
    password = request.form.get('password')
    is_admin = 1 if request.form.get('is_admin') else 0
    is_blogger = 1 if request.form.get('is_blogger') else 0
    is_project_manager = 1 if request.form.get('is_project_manager') else 0

    if not username:
        flash('Username is required.', 'error')
        return redirect(url_for('cs_community.admin_users'))

    db = get_db()

    if password:
        db.execute('''
            UPDATE users
            SET username = ?, password_hash = ?, is_admin = ?, is_blogger = ?, is_project_manager = ?
            WHERE id = ?
        ''', (username, generate_password_hash(password), is_admin, is_blogger, is_project_manager, user_id))
    else:
        db.execute('''
            UPDATE users
            SET username = ?, is_admin = ?, is_blogger = ?, is_project_manager = ?
            WHERE id = ?
        ''', (username, is_admin, is_blogger, is_project_manager, user_id))

    db.commit()
    db.close()

    flash('User updated successfully!', 'success')
    return redirect(url_for('cs_community.admin_users'))


@bp.route('/admin/user/<int:user_id>/delete', methods=['POST'])
@admin_required
def admin_delete_user(user_id):
    """Delete user"""
    if user_id == session['user_id']:
        flash('You cannot delete your own account.', 'error')
        return redirect(url_for('cs_community.admin_users'))

    db = get_db()
    db.execute('DELETE FROM users WHERE id = ?', (user_id,))
    db.commit()
    db.close()

    flash('User deleted successfully!', 'success')
    return redirect(url_for('cs_community.admin_users'))


# ============= MEDIA LIBRARY =============

@bp.route('/admin/media')
@login_required
def admin_media():
    """Manage media library"""
    db = get_db()
    media = db.execute('''
        SELECT * FROM media_library WHERE user_id = ? ORDER BY uploaded_at DESC
    ''', (session['user_id'],)).fetchall()
    db.close()

    return render_template('cs_community/admin/manage_media.html', media=media)


@bp.route('/admin/media/upload', methods=['POST'])
@login_required
def admin_upload_media():
    """Upload media to library"""
    if 'files' not in request.files:
        flash('No files selected.', 'error')
        return redirect(url_for('cs_community.admin_media'))

    files = request.files.getlist('files')
    db = get_db()
    cursor = db.cursor()

    for file in files:
        if file and file.filename:
            # Determine file type
            ext = file.filename.rsplit('.', 1)[1].lower()
            file_type = 'video' if ext in ALLOWED_VIDEO_EXTENSIONS else 'image'
            media_path = save_upload(file, file_type)

            if media_path:
                cursor.execute('''
                    INSERT INTO media_library (user_id, filename, file_path, media_type)
                    VALUES (?, ?, ?, ?)
                ''', (session['user_id'], file.filename, media_path, file_type))

    db.commit()
    db.close()

    flash('Media uploaded successfully!', 'success')
    return redirect(url_for('cs_community.admin_media'))


@bp.route('/admin/media/<int:media_id>/delete', methods=['POST'])
@login_required
def admin_delete_media(media_id):
    """Delete media from library"""
    db = get_db()
    media = db.execute('''
        SELECT * FROM media_library WHERE id = ? AND user_id = ?
    ''', (media_id, session['user_id'])).fetchone()

    if media:
        # Delete file from filesystem
        file_path = os.path.join(
            os.path.dirname(os.path.abspath(__file__)),
            'static', media['file_path']
        )
        if os.path.exists(file_path):
            os.remove(file_path)

        # Delete from database
        db.execute('DELETE FROM media_library WHERE id = ?', (media_id,))
        db.commit()

    db.close()

    flash('Media deleted successfully!', 'success')
    return redirect(url_for('cs_community.admin_media'))


# ============= ABOUT PAGE MANAGEMENT =============

@bp.route('/admin/about', methods=['GET', 'POST'])
@admin_required
def admin_about():
    """Manage about page"""
    db = get_db()

    if request.method == 'POST':
        content = request.form.get('content')

        if not content:
            flash('Content is required.', 'error')
            return redirect(url_for('cs_community.admin_about'))

        db.execute('''
            UPDATE about_page SET content = ?, updated_at = CURRENT_TIMESTAMP WHERE id = 1
        ''')

        # Handle new media uploads
        if 'media_files' in request.files:
            files = request.files.getlist('media_files')
            # Get current max display order
            max_order = db.execute('''
                SELECT COALESCE(MAX(display_order), -1) as max_order FROM about_media
            ''').fetchone()['max_order']

            cursor = db.cursor()
            for i, file in enumerate(files):
                if file and file.filename:
                    ext = file.filename.rsplit('.', 1)[1].lower()
                    file_type = 'video' if ext in ALLOWED_VIDEO_EXTENSIONS else 'image'
                    media_path = save_upload(file, file_type)

                    if media_path:
                        cursor.execute('''
                            INSERT INTO about_media (media_path, media_type, display_order)
                            VALUES (?, ?, ?)
                        ''', (media_path, file_type, max_order + 1 + i))

        db.commit()
        db.close()

        flash('About page updated successfully!', 'success')
        return redirect(url_for('cs_community.admin_about'))

    about = db.execute('SELECT * FROM about_page WHERE id = 1').fetchone()
    media = db.execute('SELECT * FROM about_media ORDER BY display_order').fetchall()
    db.close()

    return render_template('cs_community/admin/edit_about.html', about=about, media=media)


@bp.route('/admin/about/media/<int:media_id>/delete', methods=['POST'])
@admin_required
def admin_delete_about_media(media_id):
    """Delete about page media"""
    db = get_db()
    media = db.execute('SELECT * FROM about_media WHERE id = ?', (media_id,)).fetchone()

    if media:
        # Delete file from filesystem
        file_path = os.path.join(
            os.path.dirname(os.path.abspath(__file__)),
            'static', media['media_path']
        )
        if os.path.exists(file_path):
            os.remove(file_path)

        # Delete from database
        db.execute('DELETE FROM about_media WHERE id = ?', (media_id,))
        db.commit()

    db.close()
    return redirect(url_for('cs_community.admin_about'))


# ============= BACKGROUND VIDEO MANAGEMENT =============

@bp.route('/admin/background', methods=['GET', 'POST'])
@admin_required
def admin_background():
    """Manage background video"""
    db = get_db()

    if request.method == 'POST':
        if 'video' in request.files:
            file = request.files['video']
            if file and file.filename:
                # Save to background folder
                filename = secure_filename(file.filename)
                name, ext = os.path.splitext(filename)
                filename = f"background_{uuid.uuid4().hex[:8]}{ext}"

                upload_path = os.path.join(
                    os.path.dirname(os.path.abspath(__file__)),
                    'static', 'cs_community', 'media', 'uploads', 'background'
                )
                os.makedirs(upload_path, exist_ok=True)

                filepath = os.path.join(upload_path, filename)
                file.save(filepath)

                video_path = f'cs_community/media/uploads/background/{filename}'

                # Update or insert background video
                existing = db.execute('SELECT * FROM background_video WHERE id = 1').fetchone()
                if existing:
                    db.execute('''
                        UPDATE background_video
                        SET video_path = ?, updated_at = CURRENT_TIMESTAMP
                        WHERE id = 1
                    ''', (video_path,))
                else:
                    db.execute('''
                        INSERT INTO background_video (id, video_path) VALUES (1, ?)
                    ''', (video_path,))

                db.commit()
                flash('Background video updated successfully!', 'success')

        return redirect(url_for('cs_community.admin_background'))

    bg_video = db.execute('SELECT * FROM background_video WHERE id = 1').fetchone()
    db.close()

    return render_template('cs_community/admin/edit_background.html', bg_video=bg_video)
