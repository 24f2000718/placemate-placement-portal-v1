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

    flash("Company status updated", "success")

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