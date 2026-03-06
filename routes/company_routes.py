from flask import Blueprint, render_template, request, redirect, url_for, flash, session
from datetime import datetime, date
from extensions import db
from models import User, Students, Company, Drive, Application

company = Blueprint('company', __name__, url_prefix='/company')

def company_required(func):
    def wrapper(*args, **kwargs):
        if 'user_id' not in session:
            flash('Please login', 'danger')
            return redirect(url_for('auth.login'))

        user = User.query.get(session['user_id'])

        if user.role != 'company':
            flash('Unauthorized access', 'danger')
            return redirect(url_for('auth.login'))
        
        company = Company.query.filter_by(uid=user.id).first()

        if not company.approval_status:
            flash('Your company registration is pending approval', 'warning')
            return redirect(url_for('auth.home'))

        return func(*args, **kwargs)
    wrapper.__name__ = func.__name__
    return wrapper

@company.route('/')
@company_required
def dashboard():
    
    user = User.query.get(session['user_id'])
    company = Company.query.filter_by(uid=user.id).first()

    now = datetime.now()

    ongoing = Drive.query.filter(
        Drive.c_id == company.c_id,
        Drive.status == "approved",
        Drive.application_deadline >= now
    ).all()

    pending = Drive.query.filter(
        Drive.c_id == company.c_id,
        Drive.status == "pending"
    ).all()

    closed = Drive.query.filter(
        Drive.c_id == company.c_id,
        Drive.status.in_(["closed", "rejected"])
    ).all()

    return render_template(
        "company_dashboard.html",
        company=company,
        ongoing=ongoing,
        pending=pending,
        closed=closed
    )

@company.route('/add', methods=['GET','POST'])
@company_required
def add():

    user = User.query.get(session['user_id'])
    
    company = Company.query.filter_by(uid=user.id).first()
    

    if request.method == "POST":

        new_drive = Drive(
            drive_name=request.form.get("drive_name"),
            job_role=request.form.get("job_role"),
            eligibility_criteria=request.form.get("eligibility_criteria"),
            location=request.form.get("location"),
            skills_required=request.form.get("skills_required"),
            salary=request.form.get("salary"),
            application_deadline = date.fromisoformat(request.form.get("application_deadline")),
            job_description=request.form.get("job_description"),
            c_id=company.c_id,
            status="pending"  
        )

        if not new_drive.drive_name or not new_drive.job_role or not new_drive.eligibility_criteria or not new_drive.location or not new_drive.skills_required or not new_drive.salary or not new_drive.application_deadline or not new_drive.job_description:
            flash("All fields are required", "danger")
            return redirect(url_for('company.add'))

        db.session.add(new_drive)
        db.session.commit()

        flash("Job posting submitted for approval", "success")

        return redirect(url_for('company.dashboard'))
    
    return render_template("company_add_drive.html")

@company.route('/close/<int:d_id>', methods=['POST'])
@company_required
def close(d_id):

    user = User.query.get(session['user_id'])
    company = Company.query.filter_by(uid=user.id).first()
    drive = Drive.query.get_or_404(d_id)
    
    if drive.c_id != company.c_id:
        flash("Unauthorized", "danger")
        return redirect(url_for('company.dashboard'))

    

    drive.status = "closed"

    db.session.commit()

    flash("Job posting closed", "success")

    return redirect(url_for('company.dashboard'))

@company.route('/drive/<int:drive_id>')
@company_required
def drive_details(drive_id):
    user = User.query.get(session['user_id'])

    company = Company.query.filter_by(uid=user.id).first()

    drive = Drive.query.get_or_404(drive_id)

    if drive.c_id != company.c_id:
        flash("Unauthorized", "danger")
        return redirect(url_for('company.dashboard'))

    applications = Application.query.filter_by(d_id=drive_id).all()

    return render_template(
        "company_drive_details.html",
        drive=drive,
        applications=applications
    )

@company.route('/drive/<int:d_id>/edit', methods=['GET','POST'])
@company_required
def edit_drive(d_id):
    
    user = User.query.get(session['user_id'])
    drive = Drive.query.get_or_404(d_id)

    if drive.c_id != Company.query.filter_by(uid=user.id).first().c_id:
        flash("Unauthorized", "danger")
        return redirect(url_for('company.dashboard'))
    
    if request.method == "POST":
    
        drive.drive_name = request.form.get("drive_name")
        drive.job_role = request.form.get("role")
        drive.eligibility_criteria = request.form.get("eligibility")
        drive.location = request.form.get("location")
        drive.skills_required = request.form.get("skills")
        drive.salary = request.form.get("salary")
        drive.application_deadline = date.fromisoformat(request.form.get("application_deadline"))
        drive.job_description = request.form.get("description")

        try:
            db.session.commit()
            flash("Drive updated", "success")
        except Exception:
            db.session.rollback()
            flash("Error updating drive", "danger")
        return redirect(url_for('company.drive_details', drive_id=d_id))

    return render_template("company_edit_drive.html", drive=drive)

@company.route('/drive/<int:drive_id>/<int:a_id>', methods=['GET','POST'])
@company_required
def application_details(drive_id, a_id):

    application = Application.query.get_or_404(a_id)

    student = Students.query.get(application.s_id)

    if request.method == "POST":

        status = request.form.get("status")
        remark = request.form.get("remark")

        if status:
            application.application_status = status

        if remark:
            application.remarks = remark

        db.session.commit()

        flash("Application updated", "success")

        return redirect(url_for(
            'company.application_details',
            drive_id=drive_id,
            a_id=a_id
        ))

    return render_template(
        "company_student_details.html",
        student=student,
        application=application,
        drive_id=drive_id
    )



