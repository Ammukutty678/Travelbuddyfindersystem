from flask import Flask
from flask_sqlalchemy import SQLAlchemy

app = Flask(__name__)
app.config['SQLALCHEMY_DATABASE_URI'] = 'sqlite:///travel.db' 
app.config['SECRET_KEY'] = 'your_secret_key'

db = SQLAlchemy(app)  

class User(db.Model):
    id = db.Column(db.Integer, primary_key=True)
    username = db.Column(db.String(100), nullable=False)
    surname = db.Column(db.String(100), nullable=False)
    password = db.Column(db.String(100), nullable=False)
    email = db.Column(db.String(100), unique=True, nullable=False)
    bio = db.Column(db.String(200))
    place = db.Column(db.String(100))
    travel_date = db.Column(db.String(20))

def add_user(username, surname, password, email, bio, place, travel_date):
    with app.app_context():  
        existing_user = User.query.filter_by(email=email).first()
        if existing_user:
            print(f"User with email {email} already exists!")
        else:
            new_user = User(username=username, surname=surname, password=password, email=email, bio=bio, place=place, travel_date=travel_date)
            db.session.add(new_user)
            db.session.commit()
            print("User added successfully!")

if __name__ == "__main__":
    with app.app_context(): 
        db.create_all()  
        print("Database tables created successfully!")

        add_user("Suba", "Ganesan", "test123", "suba@example.com", "Explorer", "Thanjavur", "2025-06-15")

        users = User.query.all()
        for user in users:
            print(user.username, user.email)
