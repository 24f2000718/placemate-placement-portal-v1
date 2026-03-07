from flask import Flask
from dotenv import load_dotenv
from config import Config
from extensions import db

load_dotenv()

app = Flask(__name__)
app.config.from_object(Config)

db.init_app(app)


# Import Models 
from models import *

from routes import *  # import blueprint
app.register_blueprint(auth)         # register blueprint auth
app.register_blueprint(admin)        # register blueprint admin
app.register_blueprint(company)      # register blueprint company
app.register_blueprint(students)     # register blueprint students

# Create Tables + Insert Admin
with app.app_context():
    db.create_all()

    if not User.query.filter_by(username="admin").first():
        admin_user = User(username="admin", email="admin@gmail.com", role="admin")
        admin_user.set_password("admin123")
        db.session.add(admin_user)
        db.session.commit()
        print("Admin Created")

if __name__ == "__main__":
    app.run(debug=True)
