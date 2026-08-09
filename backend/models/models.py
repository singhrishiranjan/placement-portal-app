from flask_sqlalchemy import SQLAlchemy
from datetime import datetime, timezone

db = SQLAlchemy()

class User(db.Model):
    __tablename__ = 'user'
    id = db.Column(db.Integer, primary_key=True)
    username = db.Column(db.String(80), unique=True, nullable=False)
    email = db.Column(db.String(120), unique=True, nullable=True)
    password_hash = db.Column(db.String(256), nullable=False)
    role = db.Column(db.String(20), nullable=False) # 'admin', 'company', 'student'
    is_active = db.Column(db.Boolean, default=True)
    
    student_profile = db.relationship('StudentProfile', backref='user', uselist=False, cascade="all, delete-orphan")
    company_profile = db.relationship('CompanyProfile', backref='user', uselist=False, cascade="all, delete-orphan")

class StudentProfile(db.Model):
    __tablename__ = 'student_profile'
    id = db.Column(db.Integer, primary_key=True)
    user_id = db.Column(db.Integer, db.ForeignKey('user.id'), nullable=False)
    enrollment_no = db.Column(db.String(30), unique=True, nullable=False)
    full_name = db.Column(db.String(100), nullable=False)
    department = db.Column(db.String(100))
    cgpa = db.Column(db.Float)
    graduation_year = db.Column(db.Integer)
    resume_file_path = db.Column(db.String(255), nullable=True)
    resume_text_content = db.Column(db.Text, nullable=True)  # Store normalized text content of the resume
    created_at = db.Column(db.DateTime, default=lambda: datetime.now(timezone.utc))

    # States: 'pending', 'verified', 'revision_requested', 'blacklisted'
    status = db.Column(db.String(20), default='pending')
    admin_remarks = db.Column(db.Text, nullable=True)
    
    applications = db.relationship('Application', backref='student', cascade="all, delete-orphan")

class CompanyProfile(db.Model):
    __tablename__ = 'company_profile'
    id = db.Column(db.Integer, primary_key=True)
    user_id = db.Column(db.Integer, db.ForeignKey('user.id'), nullable=False)
    
    company_name = db.Column(db.String(150), nullable=False)
    hr_contact = db.Column(db.String(100))
    website = db.Column(db.String(150))
    
    # States: 'pending', 'approved', 'revision_requested', 'blacklisted'
    status = db.Column(db.String(20), default='pending')
    admin_remarks = db.Column(db.Text, nullable=True)

    drives = db.relationship('PlacementDrive', backref='company', cascade="all, delete-orphan")
    created_at = db.Column(db.DateTime, default=lambda: datetime.now(timezone.utc))

class PlacementDrive(db.Model):
    __tablename__ = 'placement_drive'
    id = db.Column(db.Integer, primary_key=True)
    company_id = db.Column(db.Integer, db.ForeignKey('company_profile.id'), nullable=False)
    created_at = db.Column(db.DateTime, default=lambda: datetime.now(timezone.utc))
    job_title = db.Column(db.String(150), nullable=False)
    job_description = db.Column(db.Text, nullable=False)
    eligibility_criteria = db.Column(db.String(255)) 
    application_deadline = db.Column(db.DateTime, nullable=False)
    status = db.Column(db.String(20), default='pending') #pending, revision_requested, ongoing, completed, cancelled
    admin_remarks = db.Column(db.Text, nullable=True)

    applications = db.relationship('Application', backref='drive', cascade="all, delete-orphan")

class Application(db.Model):
    __tablename__ = 'application'
    id = db.Column(db.Integer, primary_key=True)
    student_id = db.Column(db.Integer, db.ForeignKey('student_profile.id'), nullable=False)
    drive_id = db.Column(db.Integer, db.ForeignKey('placement_drive.id'), nullable=False)
    status = db.Column(db.String(50), default='applied') #applied, shortlisted, rejected, selected, waiting
    applied_on = db.Column(db.DateTime, default=lambda: datetime.now(timezone.utc))
    selected_at = db.Column(db.DateTime, nullable=True)

class ApplicationHistory(db.Model):
    __tablename__ = 'application_history'
    id = db.Column(db.Integer, primary_key=True)
    student_id = db.Column(db.Integer, db.ForeignKey('student_profile.id'), nullable=False)
    application_id = db.Column(db.Integer, db.ForeignKey('application.id'), nullable=False)
    previous_status = db.Column(db.String(50))
    new_status = db.Column(db.String(50), nullable=False)
    changed_at = db.Column(db.DateTime, default=lambda: datetime.now(timezone.utc), nullable=False)
    application = db.relationship('Application', backref=db.backref('history', lazy=True))
    student = db.relationship('StudentProfile', backref=db.backref('application_histories', lazy=True))