from flask import Blueprint, render_template, request, redirect, url_for, flash, session
from extensions import db
from models import User, Students, Company

auth = Blueprint('auth', __name__)

@auth.route('/')
def home():
    return render_template('landing.html') # Landing page 

#------------------ Login and Loout Route ------------------

@auth.route('/login', methods=['GET', 'POST'])
def login():


    #POST request for login
    if request.method == 'POST':

        username = request.form['username']
        password = request.form['password']

        if not username or not password: # Check if both fields are filled
            flash('Please enter both username and password.', 'danger')
            return redirect(url_for('auth.login'))
        
        user = User.query.filter_by(username=username).first()

        if not user or not user.check_password(password): # Check if user and password are correct
            flash('Invalid username or password.', 'danger')
            return redirect(url_for('auth.login'))
        
        if not user.is_active: # Check if account is active, (not blocked by admin)
            flash('Your account is Blocked. Please contact support.', 'danger')
            return redirect(url_for('auth.login'))
        

        session['user_id'] = user.id
        session['user_role'] = user.role

        # Admin login
        if user.role == 'admin':
            flash('Admin login successful.', 'success')
            return redirect(url_for('auth.admin_dashboard'))
        
        # Student login
        elif user.role == 'student':
            flash('Student login successful.', 'success')
            return redirect(url_for('auth.student_dashboard'))
        
        # Company login
        elif user.role == 'company':
            
            company = Company.query.filter_by(uid=user.id).first()

            if company and company.approval_status: # Check if company is approved by admin
                flash("Company logged in successfully", "success")
                return redirect(url_for("auth.company_dashboard"))

            flash("Your registration is pending admin approval", "warning")
            return redirect(url_for("auth.home"))

    return render_template('login.html') # GET request → show login page

@auth.route('/logout')
def logout():
    session.clear()
    flash('You have been logged out.', 'success')
    return redirect(url_for('auth.home'))


#------------------ Registration Route ------------------

# Student registration route, Get + Post
@auth.route('/student_register', methods=['GET', 'POST'])
def student_register():

    if request.method == 'POST':
        username = request.form.get('username')
        full_name = request.form.get('full_name')
        email = request.form.get('email')
        dept = request.form.get('dept')
        academic_year = request.form.get('academic_year')
        resume = request.form.get('resume')
        password = request.form.get('password')

        if not username or not full_name or not email or not dept or not academic_year or not resume or not password:
            flash('All fields are required', category='danger')
            return redirect(url_for('auth.student_register'))

        if User.query.filter_by(username=username).first():
            flash('Username already exists', category='danger')
            return redirect(url_for('auth.student_register'))

        if User.query.filter_by(email=email).first():
            flash('Email already exists', category='danger')
            return redirect(url_for('auth.student_register'))

        new_user = User(username=username, email=email, role='student')
        new_user.set_password(password)
        db.session.add(new_user)
        db.session.commit()
        
        new_student = Students(uid=new_user.id, full_name=full_name, dept=dept, academic_year=academic_year, resume=resume)
        db.session.add(new_student)
        db.session.commit()

        flash('Student registered successfully, You can Login', category='success')
        return redirect(url_for('auth.login'))

    return render_template('register_student.html')

# Company registration route, Get + Post
@auth.route('/company_register', methods=['GET', 'POST'])
def company_register():

    if request.method == 'POST':
        username = request.form.get('username')
        company_name = request.form.get('company_name')
        email = request.form.get('email')
        hr_contact = request.form.get('hr_contact')
        website = request.form.get('website')
        password = request.form.get('password')

        if not username or not company_name or not email or not hr_contact or not website or not password:
            flash('All fields are required', category='danger')
            return redirect(url_for('auth.company_register'))

        if User.query.filter_by(username=username).first():
            flash('Username already exists', category='danger')
            return redirect(url_for('auth.company_register'))

        if User.query.filter_by(email=email).first():
            flash('Email already exists', category='danger')
            return redirect(url_for('auth.company_register'))

        new_user = User(username=username, email=email, role='company')
        new_user.set_password(password)
        db.session.add(new_user)
        db.session.commit()

        new_company = Company(uid=new_user.id, company_name=company_name, hr_contact=hr_contact, website=website)
        db.session.add(new_company)
        db.session.commit()

        flash('Company registered successfully, wait for admin approval', category='success')
        return redirect(url_for('auth.home'))

    return render_template('register_company.html')


# admin dashboard
@auth.route('/admin')
def admin_dashboard():
    if 'user_id' not in session:
        flash('Please login to access this page', category='danger')
        return redirect(url_for('auth.login'))
    
    user = User.query.get(session['user_id'])

    if user.role != 'admin':
        flash('Unauthorized access', category='danger')
        return redirect(url_for('auth.login'))
    
    pending_companies = Company.query.filter_by(approval_status=False).all()
    
    return render_template('admin_dashboard.html', session=session, pending_companies=pending_companies)

@auth.route('/admin/company/<int:c_id>/<action>', methods=['POST'])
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

    return redirect(url_for('auth.admin_dashboard'))

# student dashboard
@auth.route('/student')
def student_dashboard():
    if 'user_id' not in session:
        flash('Please login to access this page', category='danger')
        return redirect(url_for('auth.login'))
    
    user = User.query.get(session['user_id'])

    if user.role != 'student':
        flash('Unauthorized access', category='danger')
        return redirect(url_for('auth.login'))
    
    student = Students.query.filter_by(uid=user.id).first()

    return render_template('student_dashboard.html', session=session, student=student)

# company dashboard
@auth.route('/company')
def company_dashboard():
    if 'user_id' not in session:

        flash('Please login to access this page', category='danger')
        return redirect(url_for('auth.login'))
    
    user = User.query.get(session['user_id'])

    if user.role != 'company':
        flash('Unauthorized access', category='danger')
        return redirect(url_for('auth.login'))
    company = Company.query.filter_by(uid=user.id).first()

    return render_template('company_dashboard.html', session=session, company=company)

