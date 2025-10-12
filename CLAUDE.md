# CLAUDE.md

This file provides guidance to Claude Code (claude.ai/code) when working with code in this repository.

## Project Overview

This is the UEC125 Learning Platform - a Flask-based web application for UEC exam preparation. It's a bilingual (Chinese/English) educational platform with AI-assisted learning features, user authentication, progress tracking, and OCR capabilities for processing uploaded answers.

## Development Commands

### Starting the Application
```bash
# Primary method - using run.py (recommended)
python run.py

# Alternative methods
python app.py
flask run

# With custom port/host
FLASK_PORT=8080 FLASK_HOST=127.0.0.1 python run.py
```

The application runs on port 5100 by default and is configured for network access (0.0.0.0).

### Database Operations
```bash
# Initialize database with tables and demo data
python init_db.py

# Import real UEC questions (if available)
python import_real_uec_questions.py
```

### Testing
```bash
# Test server functionality
python test_server.py

# Test user creation
python test_user_creation.py

# Test login functionality
python test_login.py
```

## Architecture Overview

### Core Structure
- **MVC Pattern**: Routes (controllers), Models, Templates (views)
- **Blueprint Architecture**: Modular routing with separate blueprints for different features
- **Flask Extensions**: Uses SQLAlchemy (ORM), Flask-Login (auth), Flask-Bcrypt (passwords), Flask-Mail (email)

### Key Components

#### Application Factory (`app.py:create_app()`)
- Central Flask application configuration
- Extension initialization and blueprint registration
- Environment-based configuration loading
- Custom template filters for datetime formatting

#### Database Models (`models.py`)
- **User**: Authentication, grade progression, Google OAuth integration
- **Question**: UEC exam questions with metadata (year, subject, chapter, type)
- **PracticeRecord**: User practice sessions and answers
- **StudySession**: Learning sessions with timing data
- **FileUpload**: OCR processing for submitted answers

#### Route Blueprints
- **auth/**: User authentication, registration, Google OAuth
- **practice/**: Core practice functionality, question filtering, answer submission
- **dashboard/**: User statistics, progress tracking, analytics
- **api/**: RESTful API endpoints for frontend interactions
- **main/**: Landing pages and general navigation

#### Utility Modules (`utils/`)
- **validators.py**: Input validation and sanitization
- **security.py**: Security helpers and CSRF protection
- **google_auth.py**: Google OAuth integration
- **ai_helper.py**: Deepseek AI integration for smart tutoring
- **email.py**: Email notifications and verification
- **ocr_processor.py**: Image/PDF text extraction using Tesseract

### Database Configuration
- **Development**: SQLite (`db/uec125.db`)
- **Production**: PostgreSQL (recommended)
- **Demo Account**: username='demo', password='Demo123456'

### Key Features Implementation

#### Multi-dimensional Question Filtering
Questions can be filtered by:
- Academic year (2011-2020)
- Subject (Mathematics, Science)
- Chapter/Section
- Question type (Multiple choice, Short answer, Essay)
- Grade level (Junior High to Senior High)

#### Practice Modes
- **Sequential Practice**: Questions in order
- **Random Practice**: Shuffled question order
- **Timed Practice**: Sessions with time limits
- **Targeted Practice**: Focus on specific topics/weaknesses

#### OCR Processing
- Supports image uploads (JPG, PNG)
- PDF document processing
- Automatic text extraction using Tesseract OCR
- User confirmation workflow for processed text

#### AI Integration (Deepseek API)
- Smart tutoring and step-by-step solutions
- Personalized learning recommendations
- Weakness analysis based on practice patterns
- Similar question generation

### Environment Configuration
Required environment variables in `.env`:
```
SECRET_KEY=your-secret-key
DATABASE_URL=sqlite:///db/uec125.db
GOOGLE_CLIENT_ID=your-google-client-id
GOOGLE_CLIENT_SECRET=your-google-client-secret
DEEPSEEK_API_KEY=your-deepseek-api-key
MAIL_USERNAME=your-email@gmail.com
MAIL_PASSWORD=your-app-password
```

### Frontend Technology Stack
- **Bootstrap 5.3**: Responsive UI framework
- **MathJax 3.0**: Mathematical formula rendering
- **Chart.js**: Data visualization and analytics charts
- **Font Awesome 6.0**: Icon library
- **Mobile-first design**: Responsive across all devices

### File Structure Conventions
- **Static assets**: `static/` (CSS, JS, images)
- **Templates**: `templates/` with subdirectories by feature
- **Database**: `db/` directory for SQLite files
- **Uploads**: `temp_uploads/` for temporary file processing
- **Question images**: `images/` directory for exam question images

### Security Considerations
- Password hashing with Flask-Bcrypt
- CSRF protection via Flask-WTF
- File upload size limits (10MB default)
- Input sanitization and validation
- SQL injection prevention via SQLAlchemy ORM

### Grade Progression System
- Automatic grade advancement based on registration time
- Chinese academic system: '初一上' → '初一下' → '初二上' etc.
- Configurable via User model fields

## Development Notes

- The application uses a bilingual interface (Chinese primary, English secondary)
- All major features are implemented with responsive design for mobile devices
- The codebase follows Flask conventions and uses SQLAlchemy ORM for database operations
- Error handling includes user-friendly Chinese error messages
- Logging and debugging configurations are environment-aware