# PlaceMate

**MAD-1 Project for Jan-2026 Term**

PlaceMate is a role-based placement portal designed to streamline the campus recruitment process. It connects students, companies, and administrators on a single platform — allowing companies to post drives, students to apply, and admins to oversee and manage the entire placement lifecycle.

---

## Features

- **Role-Based Authentication:** Separate login and registration flows for Admin, Company, and Student roles with secure password hashing and session handling.
- **Admin Dashboard:** Centralized control panel with platform-wide stats — total students, companies, drives, and applications.
- **Company Management:** Admin can approve or reject company registrations, block/unblock companies, and view all their drives.
- **Drive Approval:** Admin reviews and approves or rejects placement drives submitted by companies.
- **Student Management:** Admin can view student profiles, edit academic details, block/unblock students, and track their applications.
- **Search Functionality:** Admin can search students and companies by name or ID.
- **Company Drive Management:** Companies can create, edit, close, and track placement drives with full application lifecycle control.
- **Application Tracking:** Companies can view applicants per drive and update each application's status (Applied → Shortlisted → Interview → Accepted/Rejected) with remarks.
- **Student Drive Browser:** Students can view all active, approved drives and apply directly from the platform.
- **Application History:** Students can track all their applications and view detailed status and company remarks.
- **Profile Management:** Students can update their profile including department, year, CGPA, skills, contact, and resume (Google Drive URL).
- **Responsive UI:** Built with Bootstrap for a clean, mobile-friendly interface.

---

## Project Structure

```
placemate-placement-portal-v1/
│── instance/
│   └── placemate.db          # SQLite database (auto-created on first run)
│── models/
│   ├── __init__.py           # Model exports
│   ├── users.py              # User model (Auth + roles)
│   └── pmmodels.py           # Students, Company, Drive, Application models
│── routes/
│   ├── __init__.py           # Blueprint exports
│   ├── auth_routes.py        # Login, logout, registration
│   ├── admin_routes.py       # Admin dashboard and management
│   ├── company_routes.py     # Company dashboard and drive management
│   └── student_routes.py     # Student dashboard and applications
│── static/
│   ├── assets/
│   │   └── PM.png            # Logo
│   └── style.css             # Custom stylesheet
│── templates/                # Jinja2 HTML templates (27 templates)
│── app.py                    # Flask application entry point
│── config.py                 # Configuration settings
│── extensions.py             # SQLAlchemy instance
│── requirements.txt          # Python dependencies
│── .gitignore
│── README.md
```

---

## Tech Stack

| Layer | Technology |
|---|---|
| Backend | Python, Flask |
| Database | SQLite (via SQLAlchemy ORM) |
| Frontend | Jinja2, Bootstrap |
| Auth | Werkzeug password hashing, Flask session |

---

## Roles

### Admin
- Pre-seeded on first run (`username: admin`, `password: admin123`)
- Approves/rejects company registrations and placement drives
- Manages students and companies (block/unblock, edit, view)
- Views all drives and applications platform-wide
- Search by name or ID

### Company
- Registers and waits for admin approval before accessing the dashboard
- Creates and manages placement drives (pending admin approval)
- Views applicants per drive and updates application status with remarks
- Can edit or close active drives

### Student
- Registers and can immediately log in
- Browses all active, approved drives
- Applies to drives (duplicate prevention enforced)
- Tracks application status and remarks per drive

---

## Setup & Installation

### Prerequisites
- Python 3.10+
- pip

### Steps

```bash
# 1. Clone the repository
git clone https://github.com/24f2000718/placemate-placement-portal-v1.git
cd placemate-placement-portal-v1

# 2. Create and activate virtual environment
python -m venv venv
source venv/bin/activate        # Windows: venv\Scripts\activate

# 3. Install dependencies
pip install -r requirements.txt

# 4. Run the application
python app.py
```

The app will be available at `http://127.0.0.1:5000`.

On first run, the SQLite database is created automatically and an admin account is seeded.

---

## Default Admin Credentials

| Field | Value |
|---|---|
| Username | `admin` |
| Password | `admin123` |

---

## Database Schema

| Table | Description |
|---|---|
| `user` | Stores credentials and role for all users |
| `students` | Student profile linked to user |
| `company` | Company profile linked to user |
| `drive` | Placement drives created by companies |
| `application` | Student applications to drives (unique per student-drive pair) |

---

## License

This project is developed for educational purposes as part of the IIT Madras BS Degree programme and follows an open-source license.

---

## Author

** Nitin Faldoliya **  
IIT Madras BS Degree — Modern Application Development I (Jan 2026)

---

Built with 💙 using Flask & Bootstrap — **PlaceMate**