from extensions import db
from datetime import datetime, timezone, date


class Students(db.Model):
    __tablename__ = 'students'
    s_id = db.Column(db.Integer, primary_key=True)
    uid = db.Column(db.Integer, db.ForeignKey('user.id'), nullable=False)
    full_name = db.Column(db.String(100), nullable=False)
    dept = db.Column(db.String(100), nullable=False)
    academic_year = db.Column(db.String(32), nullable=False)
    cgpa = db.Column(db.Float, nullable=True)
    skills = db.Column(db.String(512), nullable=True)
    contact_number = db.Column(db.String(15), nullable=True)
    resume = db.Column(db.String(512), nullable=False)

    applications = db.relationship('Application', backref='student', cascade="all, delete")

class Company(db.Model):
    __tablename__ = 'company'
    c_id = db.Column(db.Integer, primary_key=True)
    uid = db.Column(db.Integer, db.ForeignKey('user.id'), nullable=False)
    company_name = db.Column(db.String(100), nullable=False)
    hr_contact = db.Column(db.String(255), nullable=False)
    website = db.Column(db.String(255), nullable=False)
    approval_status = db.Column(db.Boolean, nullable=False, default=False)

    drives = db.relationship('Drive', backref='company', cascade="all, delete")

class Drive(db.Model):
    __tablename__ = 'drive'
    d_id = db.Column(db.Integer, primary_key=True)
    c_id = db.Column(db.Integer, db.ForeignKey('company.c_id'), nullable=False)
    drive_name = db.Column(db.String(100), nullable=False)
    job_role = db.Column(db.String(100), nullable=False)
    eligibility_criteria = db.Column(db.String(512), nullable=False)
    job_description = db.Column(db.String(512), nullable=False)
    skills_required = db.Column(db.String(512), nullable=False)
    salary = db.Column(db.String(32), nullable=False)
    location = db.Column(db.String(100), nullable=False)
    application_deadline = db.Column(db.Date, nullable=False)
    status = db.Column(db.String(32), nullable=False, default='pending')  # Pending / Aproved / Closed / Rejected

    applications = db.relationship('Application', backref='drive', cascade="all, delete")


class Application(db.Model):
    __tablename__ = 'application'
    a_id = db.Column(db.Integer, primary_key=True)
    s_id = db.Column(db.Integer, db.ForeignKey('students.s_id'), nullable=False)
    d_id = db.Column(db.Integer, db.ForeignKey('drive.d_id'), nullable=False)
    application_date = db.Column(db.Date, default=date.today, nullable=False)
    application_status = db.Column(db.String(32), nullable=False, default='Applied') # Applied / Shortlisted / Selected / Rejected
    remarks = db.Column(db.String(512), nullable=True)

    __table_args__ = (
        db.UniqueConstraint('s_id', 'd_id', name='unique_application'),
    )