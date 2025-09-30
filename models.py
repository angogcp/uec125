"""
Database models for UEC125 Learning Platform
Updated according to PRD specifications
"""

from datetime import datetime, timedelta
from flask_sqlalchemy import SQLAlchemy
from flask_login import UserMixin
from werkzeug.security import generate_password_hash, check_password_hash
import secrets
import json

# Initialize db here to avoid circular imports
db = SQLAlchemy()

class User(UserMixin, db.Model):
    """User model with enhanced features for grade progression and privacy"""
    __tablename__ = 'Users'
    
    id = db.Column(db.Integer, primary_key=True)
    username = db.Column(db.String(50), unique=True, nullable=False)
    email = db.Column(db.String(100), unique=True, nullable=False)
    password_hash = db.Column(db.String(255), nullable=False)
    salt = db.Column(db.String(32), nullable=False)
    full_name = db.Column(db.String(100), nullable=False)
    grade = db.Column(db.String(20), nullable=False)  # e.g., '初一上', '初二下'
    
    # Timestamps
    created_at = db.Column(db.DateTime, default=datetime.utcnow)
    updated_at = db.Column(db.DateTime, default=datetime.utcnow, onupdate=datetime.utcnow)
    last_login = db.Column(db.DateTime)
    
    # Account status
    is_active = db.Column(db.Boolean, default=True)
    email_verified = db.Column(db.Boolean, default=False)
    
    # Grade progression tracking (NEW)
    registration_year = db.Column(db.Integer, default=lambda: datetime.utcnow().year)
    grade_last_updated = db.Column(db.DateTime, default=datetime.utcnow)
    
    # Google OAuth integration (NEW)
    google_id = db.Column(db.String(100), unique=True)
    
    # Relationships
    settings = db.relationship('UserSettings', backref='user', uselist=False, cascade='all, delete-orphan')
    practice_records = db.relationship('PracticeRecord', backref='user', cascade='all, delete-orphan')
    study_sessions = db.relationship('StudySession', backref='user', cascade='all, delete-orphan')
    file_uploads = db.relationship('FileUpload', backref='user', cascade='all, delete-orphan')
    sessions = db.relationship('Session', backref='user', cascade='all, delete-orphan')
    
    def __init__(self, username, email, full_name, grade, password=None, google_id=None):
        self.username = username
        self.email = email
        self.full_name = full_name
        self.grade = grade
        self.salt = secrets.token_hex(16)
        self.google_id = google_id
        
        if password:
            self.set_password(password)
    
    def set_password(self, password):
        """Set password with salt"""
        self.password_hash = generate_password_hash(password + self.salt)
    
    def check_password(self, password):
        """Check password with salt"""
        return check_password_hash(self.password_hash, password + self.salt)
    
    def check_grade_progression(self):
        """Check if user's grade should be auto-upgraded"""
        current_date = datetime.utcnow()
        registration_date = self.created_at
        
        # Check if it's past September of current year
        if current_date.month >= 9:  # September onwards
            years_passed = current_date.year - registration_date.year
            if registration_date.month < 9:  # Registered before September
                years_passed += 1
        else:  # Before September
            years_passed = current_date.year - registration_date.year
        
        if years_passed > 0:
            return self.calculate_next_grade(years_passed)
        return None
    
    def calculate_next_grade(self, years_passed):
        """Calculate the next grade based on years passed"""
        grade_progression = [
            '初一上', '初一下', '初二上', '初二下', '初三上', '初三下',
            '高一上', '高一下', '高二上', '高二下', '高三上', '高三下'
        ]
        
        try:
            current_index = grade_progression.index(self.grade)
            new_index = min(current_index + years_passed, len(grade_progression) - 1)
            return grade_progression[new_index]
        except ValueError:
            return self.grade  # If current grade not in progression, keep as is
    
    def upgrade_grade(self, new_grade):
        """Upgrade user's grade"""
        self.grade = new_grade
        self.grade_last_updated = datetime.utcnow()
        db.session.commit()

class Session(db.Model):
    """Enhanced session management"""
    __tablename__ = 'Sessions'
    
    id = db.Column(db.Integer, primary_key=True)
    user_id = db.Column(db.Integer, db.ForeignKey('Users.id'), nullable=False)
    session_token = db.Column(db.String(255), unique=True, nullable=False)
    expires_at = db.Column(db.DateTime, nullable=False)
    created_at = db.Column(db.DateTime, default=datetime.utcnow)
    ip_address = db.Column(db.String(45))
    user_agent = db.Column(db.Text)
    
    def __init__(self, user_id, hours=168):  # Default 7 days
        self.user_id = user_id
        self.session_token = secrets.token_hex(32)
        self.expires_at = datetime.utcnow() + timedelta(hours=hours)

class UserSettings(db.Model):
    """Enhanced user preferences with privacy settings"""
    __tablename__ = 'UserSettings'
    
    id = db.Column(db.Integer, primary_key=True)
    user_id = db.Column(db.Integer, db.ForeignKey('Users.id'), nullable=False)
    
    # Basic preferences
    theme = db.Column(db.String(20), default='light')
    language = db.Column(db.String(10), default='zh')
    notifications_enabled = db.Column(db.Boolean, default=True)
    auto_save_progress = db.Column(db.Boolean, default=True)
    
    # Subject preferences
    preferred_subjects = db.Column(db.Text)  # JSON string
    study_goals = db.Column(db.Text)
    
    # Privacy settings (NEW)
    privacy_level = db.Column(db.String(20), default='open')  # open, summary, private
    parent_notifications = db.Column(db.Boolean, default=True)
    share_detailed_progress = db.Column(db.Boolean, default=True)
    
    # Timestamps
    created_at = db.Column(db.DateTime, default=datetime.utcnow)
    updated_at = db.Column(db.DateTime, default=datetime.utcnow, onupdate=datetime.utcnow)
    
    def get_preferred_subjects(self):
        """Get preferred subjects as list"""
        if self.preferred_subjects:
            return json.loads(self.preferred_subjects)
        return []
    
    def set_preferred_subjects(self, subjects):
        """Set preferred subjects from list"""
        self.preferred_subjects = json.dumps(subjects, ensure_ascii=False)

class Chapter(db.Model):
    """Chapter model - main filtering unit"""
    __tablename__ = 'Chapters'
    
    id = db.Column(db.Integer, primary_key=True)
    grade = db.Column(db.String(20), nullable=False)  # e.g., '初一', '初二'
    subject = db.Column(db.String(50), nullable=False)  # e.g., '数学', '科学'
    name = db.Column(db.String(200), nullable=False)
    created_at = db.Column(db.DateTime, default=datetime.utcnow)
    
    # Relationships
    sections = db.relationship('Section', backref='chapter', cascade='all, delete-orphan')

class Section(db.Model):
    """Section model - sub-categories (not used for filtering)"""
    __tablename__ = 'Sections'
    
    id = db.Column(db.Integer, primary_key=True)
    chapter_id = db.Column(db.Integer, db.ForeignKey('Chapters.id'), nullable=False)
    name = db.Column(db.String(200), nullable=False)
    created_at = db.Column(db.DateTime, default=datetime.utcnow)
    
    # Relationships
    questions = db.relationship('Question', backref='section', cascade='all, delete-orphan')

class Question(db.Model):
    """Question model with enhanced metadata"""
    __tablename__ = 'Questions'
    
    id = db.Column(db.Integer, primary_key=True)
    section_id = db.Column(db.Integer, db.ForeignKey('Sections.id'), nullable=False)
    question_type = db.Column(db.String(20), nullable=False)  # '选择题', '作答题'
    year = db.Column(db.String(4), nullable=False)
    question_text = db.Column(db.Text, nullable=False)
    options = db.Column(db.Text)  # JSON string for multiple choice
    answer = db.Column(db.Text)
    explanation = db.Column(db.Text)
    created_at = db.Column(db.DateTime, default=datetime.utcnow)
    
    # Relationships
    practice_records = db.relationship('PracticeRecord', backref='question', cascade='all, delete-orphan')
    file_uploads = db.relationship('FileUpload', backref='question')
    
    def get_options(self):
        """Get options as list for multiple choice questions"""
        if self.options:
            return json.loads(self.options)
        return []
    
    def get_chapter(self):
        """Get the chapter this question belongs to"""
        return self.section.chapter if self.section else None

class PracticeRecord(db.Model):
    """Enhanced practice records for detailed analytics"""
    __tablename__ = 'UserProgress'  # Keep existing table name for compatibility
    
    id = db.Column(db.Integer, primary_key=True)
    user_id = db.Column(db.Integer, db.ForeignKey('Users.id'), nullable=False)
    question_id = db.Column(db.Integer, db.ForeignKey('Questions.id'), nullable=False)
    
    # Answer data
    is_correct = db.Column(db.Boolean, nullable=False)
    answer_given = db.Column(db.Text)
    time_spent = db.Column(db.Integer)  # seconds
    
    # Metadata
    attempted_at = db.Column(db.DateTime, default=datetime.utcnow)
    session_id = db.Column(db.Integer, db.ForeignKey('StudySessions.id'))

class StudySession(db.Model):
    """Study session tracking"""
    __tablename__ = 'StudySessions'
    
    id = db.Column(db.Integer, primary_key=True)
    user_id = db.Column(db.Integer, db.ForeignKey('Users.id'), nullable=False)
    session_name = db.Column(db.String(100))
    
    # Filter settings (JSON)
    filters = db.Column(db.Text)  # Store filter conditions as JSON
    
    # Session statistics
    total_questions = db.Column(db.Integer, default=0)
    correct_answers = db.Column(db.Integer, default=0)
    total_time = db.Column(db.Integer, default=0)  # seconds
    
    # Timestamps
    started_at = db.Column(db.DateTime, default=datetime.utcnow)
    completed_at = db.Column(db.DateTime)
    
    # Relationships
    practice_records = db.relationship('PracticeRecord', backref='study_session')
    
    def get_filters(self):
        """Get filters as dictionary"""
        if self.filters:
            return json.loads(self.filters)
        return {}
    
    def set_filters(self, filter_dict):
        """Set filters from dictionary"""
        self.filters = json.dumps(filter_dict, ensure_ascii=False)
    
    @property
    def accuracy(self):
        """Calculate accuracy percentage"""
        if self.total_questions > 0:
            return round((self.correct_answers / self.total_questions) * 100, 1)
        return 0

class FileUpload(db.Model):
    """File upload tracking with OCR processing (NEW)"""
    __tablename__ = 'FileUploads'
    
    id = db.Column(db.Integer, primary_key=True)
    user_id = db.Column(db.Integer, db.ForeignKey('Users.id'), nullable=False)
    question_id = db.Column(db.Integer, db.ForeignKey('Questions.id'), nullable=True)
    
    # File metadata
    original_filename = db.Column(db.String(255), nullable=False)
    file_size = db.Column(db.Integer, nullable=False)
    file_type = db.Column(db.String(50), nullable=False)
    
    # OCR processing
    ocr_content = db.Column(db.Text)  # OCR converted Markdown content
    user_confirmed = db.Column(db.Boolean, default=False)
    
    # Processing status
    processing_status = db.Column(db.String(20), default='pending')  # pending, processing, completed, failed
    error_message = db.Column(db.Text)
    
    # Timestamps
    processed_at = db.Column(db.DateTime)
    created_at = db.Column(db.DateTime, default=datetime.utcnow)

# Student answer tracking (existing table, enhanced)
class StudentAnswer(db.Model):
    """Student answers for open-ended questions"""
    __tablename__ = 'student_answers'
    
    id = db.Column(db.Integer, primary_key=True)
    student_id = db.Column(db.String(50), nullable=False)  # For compatibility
    question_id = db.Column(db.Integer, db.ForeignKey('Questions.id'), nullable=False)
    answer_text = db.Column(db.Text)
    answer_image = db.Column(db.String(255))  # Path to uploaded image
    is_correct = db.Column(db.Boolean)
    timestamp = db.Column(db.DateTime, default=datetime.utcnow)
    
    # AI analysis results (NEW)
    ai_feedback = db.Column(db.Text)
    ai_score = db.Column(db.Float)  # 0-100 score from AI analysis