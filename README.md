# Secure DevOps Pipeline with Monitoring and Threat Detection

## Phase 1: Django Authentication System ✅

### Overview
This phase implements a Django-based authentication system with:
- User registration with secure password hashing
- Login system with session management
- Failed login tracking for security monitoring
- Modern, responsive UI

### Architecture

**Django Framework**: High-level Python web framework providing:
- Built-in authentication system
- Session management
- CSRF protection
- Secure password storage (PBKDF2)
- SQL injection protection

**Project Structure**:
```
secure_pipeline/
├── manage.py                 # Django management script
├── requirements.txt          # Python dependencies
├── secure_pipeline/          # Main project settings
│   ├── __init__.py
│   ├── settings.py          # Project configuration
│   ├── urls.py              # Main URL routing
│   └── wsgi.py              # WSGI configuration
├── auth_app/                # Authentication application
│   ├── __init__.py
│   ├── models.py            # FailedLoginAttempt model
│   ├── views.py             # Login/Register views
│   ├── forms.py             # Registration form
│   ├── urls.py              # App URL routing
│   └── admin.py             # Admin configuration
└── templates/               # HTML templates
    ├── base.html            # Base template
    └── auth_app/
        ├── login.html
        ├── register.html
        └── dashboard.html
```

### Key Features

**1. User Registration**
- Creates Django User accounts
- Password validation (minimum 8 characters)
- Email field for user identification
- Automatic password hashing

**2. Login System**
- Django's built-in authentication
- Session-based authentication
- CSRF protection on all forms
- Failed login attempt tracking

**3. Failed Login Tracking**
- Records username, IP address, timestamp
- Captures user agent information
- Indexed for efficient querying
- Used in Phase 8 for threat detection

**4. Security Features**
- PBKDF2 password hashing
- Session management
- CSRF tokens
- SQL injection protection
- Clickjacking protection

### Prerequisites

1. **Python 3.8+** - Required to run Django
2. **pip** - Python package manager

### Installation Steps

#### 1. Install Python
- Download from: https://www.python.org/downloads/
- During installation, check "Add Python to PATH"
- Verify installation: `python --version`

#### 2. Install Dependencies
```bash
pip install -r requirements.txt
```

#### 3. Run Migrations
```bash
python manage.py makemigrations
python manage.py migrate
```

#### 4. Create Superuser (Optional)
```bash
python manage.py createsuperuser
```

#### 5. Run Development Server
```bash
python manage.py runserver
```

### Testing the Application

1. Open browser to: http://localhost:8000
2. Click "Register" to create a new account
3. Fill in username, email, and password
4. After registration, you'll be redirected to dashboard
5. Test login/logout functionality
6. Try failed login attempts to see tracking in action

### View Failed Login Attempts

1. Create superuser: `python manage.py createsuperuser`
2. Run server: `python manage.py runserver`
3. Go to: http://localhost:8000/admin
4. Login with superuser credentials
5. Navigate to "Auth App" → "Failed Login Attempts"

### Next Phases

- **Phase 2**: Integrate Redis for rate limiting
- **Phase 3**: Dockerize the application
- **Phase 4**: Kubernetes deployment
- **Phase 5**: CI/CD with Jenkins
- **Phase 6**: Security scanning with Trivy
- **Phase 7**: Monitoring with Prometheus + Grafana
- **Phase 8**: Threat detection system
- **Phase 9**: Cloud deployment on AWS

### Security Notes

⚠️ **Important for Production**:
- Change `SECRET_KEY` in settings.py
- Use environment variables for sensitive data
- Enable HTTPS
- Configure proper CORS settings
- Set `DEBUG = False`
- Use production database (PostgreSQL)
- Configure proper logging
- Implement rate limiting (Phase 2)
