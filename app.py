from flask import Flask, render_template, request, redirect, url_for, jsonify, session
from flask_sqlalchemy import SQLAlchemy
from flask_mail import Mail, Message
import os
from dotenv import load_dotenv
from werkzeug.security import generate_password_hash, check_password_hash
from flask_socketio import SocketIO, emit, join_room
from models import db, User
load_dotenv()
app = Flask(__name__)
socketio = SocketIO(app)  
@app.route('/update_user', methods=['POST'])
def update_user():
    data = request.json
    user_id = data.get("id")
    if not user_id:
        return jsonify({"success": False, "message": "User ID missing!"})
    user = User.query.get(user_id)
    if not user:
        return jsonify({"success": False, "message": "User not found!"})
    user.username = data.get("username", user.username)
    user.place = data.get("place", user.place)
    user.bio = data.get("bio", user.bio)
    user.travel_date = data.get("travel_date", user.travel_date)
    try:
        db.session.commit()
        return jsonify({"success": True})
    except:
        db.session.rollback()
        return jsonify({"success": False, "message": "Database update failed!"})
app.secret_key = os.getenv("SECRET_KEY", "your_secret_key") 
app.config['SQLALCHEMY_DATABASE_URI'] = 'sqlite:///users.db'
app.config['SQLALCHEMY_TRACK_MODIFICATIONS'] = False
db = SQLAlchemy(app)
EMAIL_USER = os.getenv("EMAIL_USER")
EMAIL_PASS = os.getenv("EMAIL_PASS")
app.config["MAIL_SERVER"] = "smtp.gmail.com"
app.config["MAIL_PORT"] = 587
app.config["MAIL_USE_TLS"] = True
app.config["MAIL_USERNAME"] = EMAIL_USER
app.config["MAIL_PASSWORD"] = EMAIL_PASS
app.config["MAIL_DEFAULT_SENDER"] = EMAIL_USER
mail = Mail(app) 
class User(db.Model):
    id = db.Column(db.Integer, primary_key=True)
    username = db.Column(db.String(100), nullable=False)
    surname = db.Column(db.String(100), nullable=False)
    email = db.Column(db.String(100), unique=True, nullable=False)
    password = db.Column(db.String(255), nullable=False)  
    bio = db.Column(db.Text, nullable=True)
    place = db.Column(db.String(100), nullable=False)
    travel_date = db.Column(db.String(20), nullable=False)
def __repr__(self):
        return f"<User {self.username}>"
with app.app_context():
    db.create_all()
def send_chat_mail(receiver_email, message):
    try:
        msg = Message("New Chat Message!", recipients=[receiver_email])
        msg.body = f"You have received a new chat message:\n\n{message}"
        mail.send(msg)
        print(f"📩 Email sent to {receiver_email}")
    except Exception as e:
        print(f"⚠️ Error Sending Mail: {e}")
@app.route('/')
def welcome():
    return render_template('welcome.html')
@app.route('/register', methods=['GET', 'POST'])
def register():
    if request.method == 'POST':
        username = request.form['username']
        surname = request.form['surname']
        email = request.form['email']
        password = request.form['password']
        bio = request.form['bio']
        place = request.form['place']
        travel_date = request.form['travel_date']
        existing_user = User.query.filter_by(email=email).first()
        if existing_user:
            return "Email already exists! Please use a different email."
        hashed_password = generate_password_hash(password, method='pbkdf2:sha256')
        new_user = User(username=username, surname=surname, email=email,
                        password=hashed_password, bio=bio, place=place, travel_date=travel_date)
        db.session.add(new_user)
        db.session.commit()
        session['user_id'] = new_user.id
        session['username'] = new_user.username
        session['email'] = new_user.email
        return redirect(url_for('view'))
    return render_template('register.html')
@app.route('/login', methods=['GET', 'POST'])
def login():
    if request.method == 'POST':
        email = request.form.get('email')
        password = request.form.get('password')
        user = User.query.filter_by(email=email).first()
        if user and check_password_hash(user.password, password):
            session['user_id'] = user.id
            session['username'] = user.username
            session['email'] = user.email
            return redirect(url_for('view'))
        else:
            return "Invalid Credentials! Try Again."
    return render_template('login.html')
@app.route('/logout')
def logout():
    session.clear()
    return redirect(url_for('login'))
@app.route('/update_profile/<int:user_id>', methods=['POST'])
def update_profile(user_id):
    data = request.json
    user = User.query.get(user_id)
    if user:
        user.username = data.get("username", user.username)
        user.place = data.get("place", user.place)
        user.bio = data.get("bio", user.bio)
        db.session.commit()
        return jsonify({"success": True})
    return jsonify({"success": False})
@app.route('/view')
def view():
    if 'user_id' not in session:
        return redirect(url_for('login'))
    users = User.query.all()
    return render_template('view.html', users=users)
@app.route('/exit')
def exit_page():
    return render_template('exit.html')
@app.route('/map/<place>')
def map_view(place):
    return redirect(f"https://www.google.com/maps/search/?api=1&query={place}")
if __name__ == "__main__":
    socketio.run(app, debug=True)