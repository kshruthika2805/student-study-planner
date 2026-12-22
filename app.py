import os
from datetime import date, datetime
from functools import wraps
from flask import Flask, render_template, request, redirect, url_for, session, flash, jsonify
from flask_sqlalchemy import SQLAlchemy
from werkzeug.security import generate_password_hash, check_password_hash

app = Flask(__name__)
app.config['SECRET_KEY'] = os.getenv('SECRET_KEY', 'change-this-secret-key')
app.config['SQLALCHEMY_DATABASE_URI'] = os.getenv('DATABASE_URL', 'sqlite:///studymate.db')
app.config['SQLALCHEMY_TRACK_MODIFICATIONS'] = False
db = SQLAlchemy(app)

class User(db.Model):
    id = db.Column(db.Integer, primary_key=True)
    name = db.Column(db.String(100), nullable=False)
    email = db.Column(db.String(150), unique=True, nullable=False)
    password = db.Column(db.String(255), nullable=False)
    role = db.Column(db.String(20), default='student')

class Task(db.Model):
    id = db.Column(db.Integer, primary_key=True)
    user_id = db.Column(db.Integer, db.ForeignKey('user.id'), nullable=False)
    title = db.Column(db.String(180), nullable=False)
    subject = db.Column(db.String(100), default='General')
    due_date = db.Column(db.Date, nullable=True)
    completed = db.Column(db.Boolean, default=False)
    created_at = db.Column(db.DateTime, default=datetime.utcnow)

class Exam(db.Model):
    id = db.Column(db.Integer, primary_key=True)
    title = db.Column(db.String(180), nullable=False)
    exam_date = db.Column(db.Date, nullable=False)
    details = db.Column(db.Text, default='')

class StudySession(db.Model):
    id = db.Column(db.Integer, primary_key=True)
    user_id = db.Column(db.Integer, db.ForeignKey('user.id'), nullable=False)
    minutes = db.Column(db.Integer, nullable=False)
    studied_on = db.Column(db.Date, default=date.today)


def login_required(fn):
    @wraps(fn)
    def wrapped(*args, **kwargs):
        if not session.get('user_id'):
            return redirect(url_for('login'))
        return fn(*args, **kwargs)
    return wrapped

def admin_required(fn):
    @wraps(fn)
    def wrapped(*args, **kwargs):
        if session.get('role') != 'admin':
            flash('Admin access required.')
            return redirect(url_for('dashboard'))
        return fn(*args, **kwargs)
    return wrapped

@app.route('/')
def home():
    return redirect(url_for('dashboard') if session.get('user_id') else url_for('login'))

@app.route('/register', methods=['GET','POST'])
def register():
    if request.method == 'POST':
        name, email, password = request.form['name'].strip(), request.form['email'].strip().lower(), request.form['password']
        if User.query.filter_by(email=email).first():
            flash('Email already registered. Please sign in.'); return redirect(url_for('register'))
        user = User(name=name, email=email, password=generate_password_hash(password))
        db.session.add(user); db.session.commit()
        session.update(user_id=user.id, name=user.name, role=user.role)
        return redirect(url_for('dashboard'))
    return render_template('auth.html', mode='register')

@app.route('/login', methods=['GET','POST'])
def login():
    if request.method == 'POST':
        user = User.query.filter_by(email=request.form['email'].strip().lower()).first()
        if user and check_password_hash(user.password, request.form['password']):
            session.update(user_id=user.id, name=user.name, role=user.role)
            return redirect(url_for('dashboard'))
        flash('Invalid email or password.')
    return render_template('auth.html', mode='login')

@app.route('/logout')
def logout():
    session.clear(); return redirect(url_for('login'))

@app.route('/dashboard')
@login_required
def dashboard():
    uid = session['user_id']
    tasks = Task.query.filter_by(user_id=uid).order_by(Task.due_date.asc()).all()
    exams = Exam.query.filter(Exam.exam_date >= date.today()).order_by(Exam.exam_date.asc()).all()
    sessions = StudySession.query.filter_by(user_id=uid).all()
    total_minutes = sum(s.minutes for s in sessions)
    done = Task.query.filter_by(user_id=uid, completed=True).count()
    return render_template('dashboard.html', tasks=tasks, exams=exams, total_minutes=total_minutes, done=done)

@app.route('/tasks', methods=['POST'])
@login_required
def add_task():
    due = request.form.get('due_date')
    task = Task(user_id=session['user_id'], title=request.form['title'], subject=request.form.get('subject','General'), due_date=date.fromisoformat(due) if due else None)
    db.session.add(task); db.session.commit(); return redirect(url_for('dashboard'))

@app.route('/tasks/<int:task_id>/toggle', methods=['POST'])
@login_required
def toggle_task(task_id):
    task = Task.query.filter_by(id=task_id, user_id=session['user_id']).first_or_404()
    task.completed = not task.completed; db.session.commit(); return redirect(url_for('dashboard'))

@app.route('/study', methods=['POST'])
@login_required
def add_study():
    minutes = max(1, min(int(request.form.get('minutes', 25)), 1440))
    db.session.add(StudySession(user_id=session['user_id'], minutes=minutes)); db.session.commit()
    return redirect(url_for('dashboard'))

@app.route('/analytics')
@login_required
def analytics():
    uid = session['user_id']; today = date.today()
    rows = StudySession.query.filter_by(user_id=uid).all()
    weekly = sum(s.minutes for s in rows if (today-s.studied_on).days < 7)
    monthly = sum(s.minutes for s in rows if (today-s.studied_on).days < 30)
    return render_template('analytics.html', weekly=weekly, monthly=monthly, rows=rows)

@app.route('/admin')
@login_required
@admin_required
def admin():
    return render_template('admin.html', users=User.query.order_by(User.id.desc()).all(), exams=Exam.query.order_by(Exam.exam_date.asc()).all())

@app.route('/admin/exams', methods=['POST'])
@login_required
@admin_required
def add_exam():
    db.session.add(Exam(title=request.form['title'], exam_date=date.fromisoformat(request.form['exam_date']), details=request.form.get('details','')))
    db.session.commit(); return redirect(url_for('admin'))

@app.route('/api/exams')
@login_required
def exam_api():
    exams = Exam.query.filter(Exam.exam_date >= date.today()).order_by(Exam.exam_date.asc()).all()
    return jsonify([{'title':e.title,'date':e.exam_date.isoformat(),'details':e.details} for e in exams])

with app.app_context():
    db.create_all()
    # Set ADMIN_EMAIL and ADMIN_PASSWORD before first launch to create an admin account.
    admin_email = os.getenv('ADMIN_EMAIL'); admin_password = os.getenv('ADMIN_PASSWORD')
    if admin_email and admin_password and not User.query.filter_by(email=admin_email.lower()).first():
        db.session.add(User(name='Administrator', email=admin_email.lower(), password=generate_password_hash(admin_password), role='admin'))
        db.session.commit()

if __name__ == '__main__':
    app.run(host='0.0.0.0', port=int(os.getenv('PORT', 5000)), debug=True)
