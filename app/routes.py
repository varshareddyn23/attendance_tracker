# app/routes.py

import os
import re
import pandas as pd
from datetime import datetime
from flask import request, render_template, redirect, flash, url_for, abort, Blueprint
from werkzeug.utils import secure_filename

from .models import db, Supervisor, Batch, Attendance
from .emailer import send_attendance_emails

views = Blueprint('views', __name__)

# ----------------------- Proxy Email Generator -----------------------

'''def generate_proxy_email(name):
    name = name.lower().strip()
    name = re.sub(r'[^a-z0-9]+', '.', name)
    return f"{name}@email.com"'''

# ----------------------- Upload CSV via Web Form -----------------------

@views.route('/upload', methods=['GET', 'POST'])
def upload_batches():
    uploaded_batches = []

    if request.method == 'POST':
        file = request.files['csv_file']
        if not file.filename.endswith('.csv'):
            flash("❌ Please upload a valid CSV file.")
            return redirect(request.url)

        os.makedirs('uploads', exist_ok=True)
        filepath = os.path.join('uploads', secure_filename(file.filename))
        file.save(filepath)

        df = pd.read_csv(filepath)

        required_cols = ['Batch No', 'Roll Numbers', 'Student Name', 'Name of the Guide']
        for col in required_cols:
            if col not in df.columns:
                flash(f"❌ Missing column: '{col}' in uploaded file.", 'error')
                return redirect(request.url)

        grouped = df.groupby('Batch No')

        for batch_no, group in grouped:
            roll_numbers = ', '.join(group['Roll Numbers'].astype(str).str.strip())
            student_names = ', '.join(group['Student Name'].astype(str).str.strip())
            supervisor_name = group['Name of the Guide'].iloc[0].strip()
            proxy_email = generate_proxy_email(supervisor_name)

            supervisor = Supervisor.query.filter_by(email=proxy_email).first()
            if not supervisor:
                supervisor = Supervisor(name=supervisor_name, email=proxy_email)
                db.session.add(supervisor)
                db.session.flush()

            batch = Batch.query.filter_by(batch_no=batch_no).first()
            if not batch:
                batch = Batch(batch_no=batch_no,
                              roll_numbers=roll_numbers,
                              student_names=student_names,
                              supervisor_id=supervisor.id)
                db.session.add(batch)

            # ✅ Store uploaded batch info to show on webpage
            uploaded_batches.append({
                'batch_no': batch_no,
                'students': student_names,
                'supervisor': supervisor_name,
                'email': proxy_email
            })

        db.session.commit()
        flash("✅ Batches uploaded and saved!")

    return render_template('upload.html', uploaded_batches=uploaded_batches)


# ----------------------- Manual CSV Processor -----------------------

@views.route('/process-manual')
def process_manual_csv():
    filepath = os.path.join('uploads', 'batches.csv')

    try:
        df = pd.read_csv(filepath)
        grouped = df.groupby('Batch No')

        for batch_no, group in grouped:
            roll_numbers = ', '.join(group['Roll Numbers'].astype(str).str.strip())
            student_names = ', '.join(group['Student Name'].astype(str).str.strip())
            supervisor_name = group['Name of the Guide'].iloc[0].strip()
            proxy_email = generate_proxy_email(supervisor_name)

            supervisor = Supervisor.query.filter_by(name=supervisor_name).first()
            if not supervisor:
                supervisor = Supervisor(name=supervisor_name, email=proxy_email)
                db.session.add(supervisor)
                db.session.flush()

            batch = Batch.query.filter_by(batch_no=batch_no).first()
            if not batch:
                batch = Batch(batch_no=batch_no,
                              roll_numbers=roll_numbers,
                              student_names=student_names,
                              supervisor_id=supervisor.id)
                db.session.add(batch)

        db.session.commit()
        return "✅ Manual CSV processed successfully!"

    except Exception as e:
        return f"❌ Error processing CSV: {str(e)}"

# ----------------------- Send Email Links -----------------------

@views.route('/send-links')
def send_links():
    send_attendance_emails()
    return "✅ Attendance links sent!"

# ----------------------- Mark Attendance Route -----------------------

@views.route('/mark/<token>', methods=['GET', 'POST'])
def mark_attendance(token):
    supervisor = Supervisor.query.filter_by(token=token).first()
    if not supervisor:
        return abort(404, description="Invalid or expired link.")

    current_week = datetime.now().strftime("%Y-W%U")
    batches = Batch.query.filter_by(supervisor_id=supervisor.id).all()

    if request.method == 'POST':
        submitted = False
        for batch in batches:
            existing = Attendance.query.filter_by(batch_id=batch.id, week=current_week).first()
            if existing:
                continue

            status = request.form.get(f"status_{batch.id}")
            comment = request.form.get(f"comment_{batch.id}")

            if status:
                att = Attendance(batch_id=batch.id, week=current_week, status=status, comments=comment)
                db.session.add(att)
                submitted = True

        if submitted:
            db.session.commit()
            return "✅ Attendance submitted successfully!"
        else:
            return "⚠️ Attendance already submitted for this week."

    return render_template('attdn_form.html', supervisor=supervisor, batches=batches)

# ----------------------- Home -----------------------

@views.route('/')
def home():
    return "<h2>Welcome to the Weekly Attendance Manager 👋</h2><p>Go to <a href='/upload'>Upload</a> to begin.</p>"

@views.route('/admin')
def view_attendance():
    all_records = Attendance.query.all()

    # Group data by week and batch for display
    data = []
    for record in all_records:
        batch = Batch.query.get(record.batch_id)
        supervisor = batch.supervisor
        data.append({
            'week': record.week,
            'batch_no': batch.batch_no,
            'students': batch.student_names,
            'rolls': batch.roll_numbers,
            'status': record.status,
            'comments': record.comments,
            'supervisor_name': supervisor.name,
            'supervisor_email': supervisor.email
        })

    return render_template('admin_dashboard.html', records=data)

@views.route('/trigger-email')
def trigger_email():
    from .emailer import send_attendance_emails
    send_attendance_emails()
    return "✅ Emails triggered!"

@views.route('/admin')
def admin_dashboard():
    batches = Batch.query.all()
    data = []

    for batch in batches:
        attendance = Attendance.query.filter_by(batch_id=batch.id).order_by(Attendance.week.desc()).all()
        data.append({
            "batch_no": batch.batch_no,
            "students": batch.student_names,
            "supervisor": batch.supervisor.name,
            "email": batch.supervisor.email,
            "records": attendance
        })

    return render_template('admin.html', data=data)
