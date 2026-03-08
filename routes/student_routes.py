from flask import Blueprint, render_template, request, redirect, url_for, flash, session
from datetime import datetime, timezone, date
from extensions import db
from models import User, Students, Company, Drive, Application

students = Blueprint('students', __name__, url_prefix='/students')

def student_required(func):
    def wrapper(*args, **kwargs):
        if 'user_id' not in session:
            flash('Please login', 'danger')
            return redirect(url_for('auth.login'))

        user = User.query.get(session['user_id'])

        if user.role != 'student':
            flash('Unauthorized access', 'danger')
            return redirect(url_for('auth.login'))

        return func(*args, **kwargs)
    wrapper.__name__ = func.__name__
    return wrapper

@students.route('/')
@student_required
def dashboard():
    user = User.query.get(session['user_id'])
    # get student record
    student = Students.query.filter_by(uid=user.id).first()

    # get approved and active drives
    drives = Drive.query.filter(Drive.status == 'approved', Drive.application_deadline >= date.today()).all()

    query = request.args.get('q', '').strip()

    if query:
        drives = Drive.query.join(Company).filter(
            Drive.status == 'approved',
            Drive.application_deadline >= date.today(),
            db.or_(
                Drive.job_role.ilike(f'%{query}%'),
                Company.company_name.ilike(f'%{query}%')
            )
        ).all()
    else:
        drives = Drive.query.filter(
            Drive.status == 'approved',
            Drive.application_deadline >= date.today()
        ).all()

    return render_template('student_dashboard.html', drives = drives, query = query, student = student, session=session)

@students.route('/profile', methods=['GET', 'POST'])
@student_required
def profile():

    user = User.query.get(session['user_id'])
    student = Students.query.filter_by(uid=user.id).first()

    if not student:
        flash('Student profile not found', 'danger')
        return redirect(url_for('students.dashboard'))

    if request.method == 'POST':

        student.full_name = request.form.get('full_name')
        student.dept = request.form.get('dept')
        student.academic_year = request.form.get('academic_year')

        cgpa = request.form.get('cgpa')
        student.cgpa = float(cgpa) if cgpa else None

        student.skills = request.form.get('skills')
        student.contact_number = request.form.get('contact_number')
        student.resume = request.form.get('resume')

        try:
            db.session.commit()
            flash('Profile updated successfully', 'success')
        except Exception:
            db.session.rollback()
            flash('Error updating profile', 'danger')

        return redirect(url_for('students.profile'))

    return render_template('student_profile.html', student=student)


@students.route('/drive/<int:drive_id>', methods=['GET', 'POST'])
@student_required
def drive_details(drive_id):

    user = User.query.get(session['user_id'])
    drive = Drive.query.get(drive_id)

    student = Students.query.filter_by(uid=user.id).first()

    if not drive:
        flash('Drive not found', 'danger')
        return redirect(url_for('students.dashboard'))
    
    existing_application = Application.query.filter_by(s_id=student.s_id, d_id=drive.d_id).first()
    applied = True if existing_application else False

    

    return render_template('student_drive_details.html', drive=drive, applied=applied, student=student, session=session)

@students.route('/apply/<int:drive_id>', methods=['POST'])
@student_required
def apply_drive(drive_id):
    user = User.query.get(session['user_id'])
    drive = Drive.query.get(drive_id)

    if not drive:
        flash('Drive not found', 'danger')
        return redirect(url_for('students.dashboard'))

    student = Students.query.filter_by(uid=user.id).first()

    # Check if already applied
    existing_application = Application.query.filter_by(s_id=student.s_id, d_id=drive.d_id).first()
    if existing_application:
        flash('You have already applied for this drive', 'warning')
        return redirect(url_for('students.drive_details', drive_id=drive_id))

    new_application = Application(s_id=student.s_id, d_id=drive.d_id)
    db.session.add(new_application)
    db.session.commit()

    flash('Application submitted successfully', 'success')
    return redirect(url_for('students.drive_details', drive_id=drive_id))

@students.route('/applied_drives')
@student_required
def applied_drives():

    user = User.query.get(session['user_id'])
    student = Students.query.filter_by(uid=user.id).first()

    applications = Application.query.filter_by(s_id=student.s_id).all()

    return render_template('student_applied_drives.html', student = student, applications=applications)


@students.route('/applied_drives/<int:a_id>')
@student_required
def application_details(a_id):

    user = User.query.get(session['user_id'])
    application = Application.query.get(a_id)
    student = Students.query.filter_by(uid=user.id).first()

    if not application:
        flash('Application not found', 'danger')
        return redirect(url_for('students.applied_drives'))

    if application.s_id != student.s_id:
        flash('Unauthorized access', 'danger')
        return redirect(url_for('students.applied_drives'))

    drive = Drive.query.get(application.d_id)

    return render_template('student_application_details.html', student = student, application=application, drive=drive)

