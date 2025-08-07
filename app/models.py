from flask_sqlalchemy import SQLAlchemy
import uuid

db = SQLAlchemy()

class Supervisor(db.Model):
    id = db.Column(db.Integer, primary_key=True)
    name = db.Column(db.String(120), nullable=False)
    email = db.Column(db.String(120), unique=True, nullable=False)
    token = db.Column(db.String(100), unique=True, nullable=False, default=lambda: str(uuid.uuid4()))

    batches = db.relationship('Batch', backref='supervisor', lazy=True)

class Batch(db.Model):
    id = db.Column(db.Integer, primary_key=True)
    batch_no = db.Column(db.String(50), unique=True, nullable=False)
    roll_numbers = db.Column(db.Text, nullable=False)
    student_names = db.Column(db.Text, nullable=False)

    supervisor_id = db.Column(db.Integer, db.ForeignKey('supervisor.id'), nullable=False)
    attendances = db.relationship('Attendance', backref='batch', lazy=True)

class Attendance(db.Model):
    id = db.Column(db.Integer, primary_key=True)
    batch_id = db.Column(db.Integer, db.ForeignKey('batch.id'), nullable=False)
    week = db.Column(db.String(10), nullable=False)
    status = db.Column(db.String(10), nullable=False)  # 'Present' or 'Absent'
    comments = db.Column(db.Text)




