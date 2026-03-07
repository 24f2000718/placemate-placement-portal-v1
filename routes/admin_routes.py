from flask import Blueprint, render_template, request, redirect, url_for, flash, session
from datetime import datetime, timezone
from extensions import db
from models import User, Students, Company, Drive, Application

admin = Blueprint('admin', __name__, url_prefix='/admin')

def admin_required(func):
    def wrapper(*args, **kwargs):
        if 'user_id' not in session:
            flash('Please login', 'danger')
            return redirect(url_for('auth.login'))

        user = User.query.get(session['user_id'])

        if user.role != 'admin':
            flash('Unauthorized access', 'danger')
            return redirect(url_for('auth.login'))

        return func(*args, **kwargs)
    wrapper.__name__ = func.__name__
    return wrapper

@admin.route('/')
@admin_required
def dashboard():

    pending_companies = Company.query.filter_by(approval_status=False).all()

    pending_drives = Drive.query.filter_by(status='pending').all()

    total_students = Students.query.count()
    total_companies = Company.query.count()
    total_drives = Drive.query.count()
    total_applications = Application.query.count()

    return render_template(
        "admin_dashboard.html",
        pending_companies=pending_companies,
        pending_drives=pending_drives,
        total_students=total_students,
        total_companies=total_companies,
        total_drives=total_drives,
        total_applications=total_applications
    )

@admin.route('/company/<int:c_id>/<action>', methods=['POST'])
@admin_required
def company_action(c_id, action):

    company = Company.query.get_or_404(c_id)

    if action == "accept":
        company.approval_status = True
        flash(f"Company '{company.company_name}' approved", "success")
        db.session.commit()  # commit here to save approval status


    elif action == "reject":
        user = User.query.get(company.uid)  # get user first
        db.session.delete(company)          # delete company
        db.session.delete(user)             # delete user
        flash(f"Company '{company.company_name}' rejected and removed", "success")
        db.session.commit()

    return redirect(url_for('admin.dashboard'))


@admin.route('/drive/<int:d_id>')
@admin_required
def drive_details(d_id):

    drive = Drive.query.get_or_404(d_id)

    return render_template(
        "admin_drive_details.html",
        drive=drive
    )

@admin.route('/drive/<int:d_id>/<action>', methods=['POST'])
@admin_required
def drive_action(d_id, action):

    drive = Drive.query.get_or_404(d_id)

    if action == "accept":
        drive.status = "approved"

    elif action == "reject":
        drive.status = "rejected"

    db.session.commit()

    flash("Drive status updated", "success")

    return redirect(url_for("admin.drive_details", d_id=d_id))

@admin.route('/drives')
@admin_required
def drives():

    drives = Drive.query.all()

    return render_template(
        "admin_drives.html",
        drives=drives
    )

@admin.route('/applications')
@admin_required
def applications():

    applications = Application.query.all()

    return render_template(
        "admin_applications.html",
        applications=applications
    )

@admin.route('/companies')
@admin_required
def companies():
    
    query = request.args.get('q', '').strip()

    if query:
        companies = Company.query.filter(
            db.or_(
                Company.company_name.ilike(f'%{query}%'),
                db.cast(Company.c_id, db.String).ilike(f'%{query}%')
            )
        ).all()
    else:
        companies = Company.query.all()

    return render_template(
        "admin_companies.html",
        companies=companies,
        query=query
    )


@admin.route('/company/<int:c_id>/block')
@admin_required
def block_company(c_id):

    company = Company.query.get_or_404(c_id)

    user = User.query.get(company.uid)

    user.is_active = False

    db.session.commit()

    flash("Company blocked", "success")

    return redirect(url_for('admin.companies'))

@admin.route('/company/<int:c_id>/unblock')
@admin_required
def unblock_company(c_id):

    company = Company.query.get_or_404(c_id)

    user = User.query.get(company.uid)

    user.is_active = True

    db.session.commit()

    flash("Company unblocked", "success")

    return redirect(url_for('admin.companies'))





@admin.route('/company_drives/<int:c_id>')
@admin_required
def company_drives(c_id):

    company = Company.query.get_or_404(c_id)

    drives = Drive.query.filter_by(c_id=c_id).all()

    return render_template(
        "admin_company_drives.html",
        company=company,
        drives=drives
    )



@admin.route('/students')
@admin_required
def students():
    query = request.args.get('q', '').strip()

    if query:
        students = Students.query.filter(
            db.or_(
                Students.full_name.ilike(f'%{query}%'),
                db.cast(Students.s_id, db.String).ilike(f'%{query}%')
            )
        ).all()
    else:
        students = Students.query.all()

    return render_template(
        "admin_students.html",
        students=students,
        query=query
    )

@admin.route('/block_student/<int:s_id>')
@admin_required
def block_student(s_id):

    student = Students.query.get_or_404(s_id)

    user = User.query.get(student.uid)

    user.is_active = False

    db.session.commit()

    flash("Student blocked", "success")

    return redirect(url_for('admin.students'))

@admin.route('/unblock_student/<int:s_id>')
@admin_required
def unblock_student(s_id):

    student = Students.query.get_or_404(s_id)

    user = User.query.get(student.uid)

    user.is_active = True

    db.session.commit()

    flash("Student unblocked", "success")

    return redirect(url_for('admin.students'))

@admin.route('/student/<int:s_id>')
@admin_required
def student_details(s_id):

    student = Students.query.get_or_404(s_id)

    applications = Application.query.filter_by(s_id=student.s_id).all()


    return render_template(
        "admin_student_details.html",
        student=student,
        applications=applications
    )

@admin.route('/student/<int:s_id>/edit', methods=['GET','POST'])
@admin_required
def student_edit(s_id):

    student = Students.query.get_or_404(s_id)

    if request.method == 'POST':
        student.academic_year = request.form['academic_year']
        student.cgpa = float(request.form['cgpa'])

        db.session.commit()
        flash("Student details updated", "success")

        return redirect(url_for('admin.student_details', s_id=s_id))

    return render_template(
        "admin_student_edit.html",
        student=student
    )


@admin.route('/student/<int:s_id>/application/<int:a_id>')
@admin_required
def application_details(s_id, a_id):

    student = Students.query.get_or_404(s_id)
    application = Application.query.get_or_404(a_id)
    drive = Drive.query.get(application.d_id)

    if application.s_id != s_id:
        flash("Invalid application", "danger")
        return redirect(url_for('admin.student_details', s_id=s_id))
    return render_template(
        "admin_student_drive_details.html",
        application=application,
        student=student,
        drive=drive
    )
