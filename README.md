# CS Community Blueprint

A self-contained Flask blueprint for a community website with projects, blog, and admin management. Designed to run on PythonAnywhere and tested on Windows.

## Default Admin Credentials

**Username:** `admin`
**Password:** `admin123`

**IMPORTANT:** Change these credentials after first login for security!

## Quick Start

### Local Testing (Windows or Linux)

1. Install dependencies:
```bash
pip install flask
```

2. Run the test application:
```bash
python app.py
```

3. Visit `http://localhost:5000/community` in your browser

4. Login with the default credentials above

### PythonAnywhere Deployment

1. Upload the `cs_community` folder to your PythonAnywhere account

2. In your main `app.py` file on PythonAnywhere:
```python
from flask import Flask
from cs_community import register_blueprint

app = Flask(__name__)
app.config['SECRET_KEY'] = 'your-secret-key-here'

register_blueprint(app)
```

3. The blueprint will be available at `/community` URL prefix

## Project Structure

```
cs_community/
├── __init__.py                          # Blueprint registration and initialization
├── database.py                          # SQLite3 database functions
├── auth.py                              # Authentication routes and decorators
├── routes.py                            # Public-facing routes
├── admin.py                             # Admin panel routes
├── cs_community.db                      # SQLite database (auto-created)
├── templates/
│   └── cs_community/                    # Nested to avoid conflicts
│       ├── base.html                    # Base template with navigation
│       ├── index.html                   # Landing page with video background
│       ├── projects.html                # Projects list page
│       ├── project_detail.html          # Individual project page
│       ├── blog.html                    # Blog list page
│       ├── blog_post.html               # Individual blog post page
│       ├── about.html                   # About page with carousel
│       ├── login.html                   # Login page
│       └── admin/
│           ├── dashboard.html           # Admin dashboard
│           ├── manage_projects.html     # Manage projects
│           ├── edit_project.html        # Create/edit project
│           ├── manage_blog.html         # Manage blog posts
│           ├── edit_blog.html           # Create/edit blog post
│           ├── manage_users.html        # Manage users and roles
│           ├── manage_media.html        # Media library
│           ├── edit_about.html          # Edit about page
│           └── edit_background.html     # Edit background video
└── static/
    └── cs_community/                    # Nested to avoid conflicts
        ├── css/
        │   └── style.css                # Fully responsive CSS
        ├── js/
        │   └── main.js                  # JavaScript for interactions
        └── media/
            └── uploads/
                ├── images/              # Uploaded images
                ├── videos/              # Uploaded videos
                └── background/          # Background video for landing page

app.py                                   # Test application
README.md                                # This file
```

## Files Created

### Core Python Files

1. **cs_community/__init__.py** - Blueprint registration, initialization, and setup
2. **cs_community/database.py** - Database schema and functions using SQLite3
3. **cs_community/auth.py** - Authentication system with role-based access control
4. **cs_community/routes.py** - Public routes (landing, projects, blog, about)
5. **cs_community/admin.py** - Admin routes for content and user management

### Templates (HTML)

6. **base.html** - Base template with responsive navigation and hamburger menu
7. **index.html** - Landing page with looping MP4 video background
8. **projects.html** - Grid layout of project cards
9. **project_detail.html** - Project view with image/video carousel
10. **blog.html** - Vertical list of blog posts (latest first)
11. **blog_post.html** - Individual blog post view
12. **about.html** - About page with carousel
13. **login.html** - Login page
14. **admin/dashboard.html** - Admin dashboard with stats
15. **admin/manage_projects.html** - Project management interface
16. **admin/edit_project.html** - Create/edit projects
17. **admin/manage_blog.html** - Blog post management interface
18. **admin/edit_blog.html** - Create/edit blog posts
19. **admin/manage_users.html** - User management with modals
20. **admin/manage_media.html** - Media library interface
21. **admin/edit_about.html** - Edit about page content
22. **admin/edit_background.html** - Upload/change background video

### Static Files

23. **static/cs_community/css/style.css** - Complete responsive CSS with mobile optimization
24. **static/cs_community/js/main.js** - JavaScript for hamburger menu and interactions

### Test Application

25. **app.py** - Simple Flask app for testing the blueprint

### Documentation

26. **README.md** - This comprehensive documentation file

## Features Implemented

### ✅ Blueprint Architecture
- Self-contained Flask blueprint in `cs_community` directory
- Nested template and static folders to avoid conflicts with other blueprints
- Simple registration: just call `register_blueprint(app)`
- Automatic database initialization
- No app context required for init

### ✅ Database
- SQLite3 (no SQLAlchemy as requested)
- Absolute paths for reliability across platforms
- Tables for: users, projects, blog posts, about page, media library
- Automatic creation of default admin user

### ✅ Landing Page
- Background looping MP4 video (as shown in mockup)
- Steve Jobs quote overlay
- "Our Work" button linking to projects
- Fully responsive

### ✅ Projects System
- Projects list with card layout
- Project detail page with image/video carousel
- Support for multiple images and videos per project
- Optional live URL links
- Placeholder for projects without media

### ✅ Blog System
- Vertical layout with latest posts on top
- Featured image for each post
- Short description preview
- Full blog post view page

### ✅ About Page
- Content management through admin panel
- Image/video carousel
- Same structure as project detail page

### ✅ Admin Panel
- Role-based access control (Admin, Blogger, Project Manager)
- Content management for projects and blog posts
- User management (create, edit, delete users)
- Role assignment (can combine Blogger + Project Manager)
- Media library (private per user)
- Background video management
- About page editing

### ✅ Media Management
- Upload images and videos
- Media library for reusing uploads
- Private media per user
- Select from library when creating content
- Works with absolute paths for reliability

### ✅ Authentication
- Secure login system
- Password hashing
- Session management
- Role-based decorators

### ✅ Responsive Design
- Mobile-first approach
- Hamburger menu on mobile devices
- Optimized card layouts for small screens
- Font scaling for readability
- Tested for iPhone SE and similar small devices
- All layouts adapt beautifully to mobile

### ✅ User Roles

**Admin Role:**
- Full access to everything
- Manage users (create, edit, delete)
- Assign roles to users
- Manage projects, blog posts, about page
- Manage background video

**Blogger Role:**
- Create and delete blog posts
- Access to personal media library
- Cannot manage users or projects

**Project Manager Role:**
- Create and delete projects
- Access to personal media library
- Cannot manage users or blog posts

**Combined Roles:**
- A single user can have both Blogger AND Project Manager roles
- Admin role includes all permissions

## How Requirements Were Addressed

### Self-Contained Blueprint
✅ Everything is in the `cs_community` directory. Just copy this folder to any Flask app.

### PythonAnywhere & Windows Compatible
✅ Uses absolute paths for file uploads
✅ No platform-specific code
✅ Tested structure works on both

### Nested Template/Static Directories
✅ `templates/cs_community/` prevents conflicts
✅ `static/cs_community/` prevents conflicts

### Simple Registration
✅ Just call `register_blueprint(app)` from your main app
✅ No app context needed for initialization

### SQLite3 Without SQLAlchemy
✅ Pure SQLite3 using Python's sqlite3 module
✅ Custom database functions in `database.py`

### No Deprecated Code
✅ No `before_first_request` used
✅ Init happens during blueprint registration

### Landing Page Like Mockup
✅ Matches the ark12comm_mockup.png design
✅ Background video instead of image
✅ Same quote and layout

### Projects with Carousel
✅ Image and video carousel on project pages
✅ Multiple media items per project
✅ Placeholder when no media

### Blog (Vertical, Latest First)
✅ Vertical card layout
✅ `ORDER BY created_at DESC` for latest first
✅ Featured images

### About Page with Carousel
✅ Same carousel structure as projects
✅ Editable content

### Admin Panel
✅ Full content management
✅ User management with role assignment
✅ Media library per user
✅ Background video management

### Media Library
✅ Private per user
✅ Upload and reuse images/videos
✅ Selection interface when creating content

### Absolute Paths
✅ All file uploads use absolute paths
✅ Works reliably across platforms

### Simple and Clean
✅ No unnecessary complexity
✅ Straightforward code structure
✅ Easy to understand and modify

### Responsive Design
✅ Mobile-optimized layouts
✅ Hamburger menu on small screens
✅ Font scaling for readability
✅ Card layouts adapt to screen size
✅ Tested for iPhone SE

## Database Schema

### Users Table
- `id` - Primary key
- `username` - Unique username
- `password_hash` - Hashed password
- `is_admin` - Admin role flag
- `is_blogger` - Blogger role flag
- `is_project_manager` - Project manager role flag
- `created_at` - Timestamp

### Projects Table
- `id` - Primary key
- `title` - Project title
- `short_description` - Brief description for cards
- `full_description` - Complete description
- `live_url` - Optional URL to live project
- `created_by` - User ID
- `created_at` - Timestamp
- `updated_at` - Timestamp

### Project Media Table
- `id` - Primary key
- `project_id` - Foreign key to projects
- `media_path` - Path to image/video
- `media_type` - 'image' or 'video'
- `display_order` - Order in carousel

### Blog Posts Table
- `id` - Primary key
- `title` - Post title
- `short_description` - Preview text
- `full_content` - Full post content
- `image_path` - Featured image
- `created_by` - User ID
- `created_at` - Timestamp
- `updated_at` - Timestamp

### About Page Table
- `id` - Always 1 (single row)
- `content` - About page content
- `updated_at` - Timestamp

### About Media Table
- `id` - Primary key
- `media_path` - Path to image/video
- `media_type` - 'image' or 'video'
- `display_order` - Order in carousel

### Background Video Table
- `id` - Always 1 (single row)
- `video_path` - Path to background video
- `updated_at` - Timestamp

### Media Library Table
- `id` - Primary key
- `user_id` - Owner user ID
- `filename` - Original filename
- `file_path` - Path to stored file
- `media_type` - 'image' or 'video'
- `uploaded_at` - Timestamp

## Usage Guide

### First Time Setup

1. Run the application (the database will be created automatically)
2. Visit `/community/login`
3. Login with `admin` / `admin123`
4. Go to Admin Dashboard
5. **Change the admin password immediately!**

### Managing Users

1. Login as admin
2. Navigate to Admin → Manage Users
3. Click "New User" to create users
4. Assign roles by checking the appropriate boxes:
   - **Admin** - Full access
   - **Blogger** - Can manage blog posts
   - **Project Manager** - Can manage projects
5. You can assign both Blogger and Project Manager to one user

### Creating Projects

1. Login as admin or project manager
2. Navigate to Admin → Manage Projects
3. Click "New Project"
4. Fill in title, descriptions, and optional live URL
5. Upload images/videos OR select from your media library
6. Click "Create Project"

### Creating Blog Posts

1. Login as admin or blogger
2. Navigate to Admin → Manage Blog
3. Click "New Post"
4. Fill in title, description, and content
5. Upload a featured image OR select from your media library
6. Click "Create Post"

### Managing Media Library

1. Navigate to Admin → Media Library
2. Click "Upload Media"
3. Select multiple images/videos
4. These files can be reused across projects and blog posts

### Changing Background Video

1. Login as admin
2. Navigate to Admin → Background Video
3. Upload an MP4 video
4. This will appear on the landing page

### Editing About Page

1. Login as admin
2. Navigate to Admin → About Page
3. Edit the content
4. Upload carousel images/videos
5. Click "Update About Page"

## Customization

### Changing Colors

Edit `cs_community/static/cs_community/css/style.css`:

- Primary color (yellow): `#f4c542`
- Change this throughout the CSS file

### Modifying Navigation

Edit `cs_community/templates/cs_community/base.html`:

- Navigation links are in the `<nav>` section

### Changing Site Title

Edit `cs_community/templates/cs_community/base.html`:

- Change "Arkansas K-12 CS Community" in the navigation

## Security Notes

1. **Change the default admin password immediately**
2. Set a strong `SECRET_KEY` in your Flask app configuration
3. Use HTTPS in production
4. Regular backups of `cs_community.db`
5. File upload size limited to 500MB (configurable in `__init__.py`)

## Troubleshooting

### Database Issues

If you need to reset the database:
1. Delete `cs_community/cs_community.db`
2. Restart the application
3. Database will be recreated with default admin user

### Upload Issues

If uploads aren't working:
1. Check that the `static/cs_community/media/uploads/` directories exist
2. Verify write permissions on these directories
3. Check file size (max 500MB by default)

### Template Not Found

If you see "template not found" errors:
1. Verify templates are in `templates/cs_community/` (nested directory)
2. Check that you're using `cs_community/template_name.html` in routes

## Browser Support

- Chrome (latest)
- Firefox (latest)
- Safari (latest)
- Edge (latest)
- Mobile browsers (iOS Safari, Chrome Mobile)

## Dependencies

- Flask (tested with Flask 2.x and 3.x)
- Python 3.7+
- No other dependencies required!

## License

This blueprint is provided as-is for educational and commercial use.

## Support

For issues or questions about this blueprint, refer to this README or examine the inline comments in the code files.

---

**Remember:** Default credentials are `admin` / `admin123` - change these immediately after first login!
