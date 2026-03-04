from extensions import db
from werkzeug.security import generate_password_hash, check_password_hash


class User(db.Model):
    __tablename__ = 'user'
    id = db.Column(db.Integer, primary_key=True)
    username = db.Column(db.String(32), unique=True, nullable=False)
    email = db.Column(db.String(255), unique=True, nullable=False)
    is_active = db.Column(db.Boolean, nullable=False, default=True)
    role = db.Column(db.String(32), nullable=False)
    passhash = db.Column(db.String(512), nullable=False)

     # relationships
    student = db.relationship('Students', backref='user', uselist=False)
    company = db.relationship('Company', backref='user', uselist=False)

    # seting password
    def set_password(self, password):
        self.passhash = generate_password_hash(password)

    # verifying password
    def check_password(self, password):
        return check_password_hash(self.passhash, password)
