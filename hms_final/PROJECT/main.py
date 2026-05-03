from flask import Flask, render_template, request, session, redirect, url_for, flash
from flask_sqlalchemy import SQLAlchemy
from flask_login import UserMixin
from werkzeug.security import generate_password_hash, check_password_hash
from flask_login import login_user, logout_user, login_manager, LoginManager
from flask_login import login_required, current_user
from flask_mail import Mail, Message
from dotenv import load_dotenv
import os
import json
from datetime import date

load_dotenv()

# MY db connection
local_server = True
app = Flask(__name__)
app.secret_key = 'hmsprojects'

# ============================================================
#   MAIL CONFIGURATION  (credentials loaded from .env)
# ============================================================
app.config['MAIL_SERVER']         = 'smtp.gmail.com'
app.config['MAIL_PORT']           = 587
app.config['MAIL_USE_TLS']        = True
app.config['MAIL_USERNAME']       = os.environ.get('MAIL_USERNAME')
app.config['MAIL_PASSWORD']       = os.environ.get('MAIL_PASSWORD')
app.config['MAIL_DEFAULT_SENDER'] = os.environ.get('MAIL_USERNAME')

mail = Mail(app)

# this is for getting unique user access
login_manager = LoginManager(app)
login_manager.login_view = 'login'


@login_manager.user_loader
def load_user(user_id):
    return User.query.get(int(user_id))


app.config['SQLALCHEMY_DATABASE_URI'] = os.environ.get('DATABASE_URL', 'mysql://root:@localhost/hmdbms_final')
db = SQLAlchemy(app)


# ============================================================
#   HELPER: Send booking confirmation email
# ============================================================
def send_booking_email(email, name, dept, date_val, time, slot, disease, number):
    try:
        msg = Message(
            subject="✅ Appointment Confirmed — HMS",
            recipients=[email]
        )
        msg.html = f"""
        <div style="font-family:Arial,sans-serif; max-width:600px; margin:auto;
                    border:1px solid #ddd; border-radius:8px; overflow:hidden;">

          <div style="background:#343a40; padding:20px; text-align:center;">
            <h2 style="color:white; margin:0;">🏥 Hospital Management System</h2>
          </div>

          <div style="padding:30px;">
            <h3 style="color:#28a745;">Appointment Confirmed!</h3>
            <p>Dear <strong>{name}</strong>,</p>
            <p>Your appointment has been successfully booked. Here are your details:</p>

            <table style="width:100%; border-collapse:collapse; margin:20px 0;">
              <tr style="background:#f8f9fa;">
                <td style="padding:10px; border:1px solid #ddd;"><strong>Name</strong></td>
                <td style="padding:10px; border:1px solid #ddd;">{name}</td>
              </tr>
              <tr>
                <td style="padding:10px; border:1px solid #ddd;"><strong>Department</strong></td>
                <td style="padding:10px; border:1px solid #ddd;">{dept}</td>
              </tr>
              <tr style="background:#f8f9fa;">
                <td style="padding:10px; border:1px solid #ddd;"><strong>Date</strong></td>
                <td style="padding:10px; border:1px solid #ddd;">{date_val}</td>
              </tr>
              <tr>
                <td style="padding:10px; border:1px solid #ddd;"><strong>Time</strong></td>
                <td style="padding:10px; border:1px solid #ddd;">{time}</td>
              </tr>
              <tr style="background:#f8f9fa;">
                <td style="padding:10px; border:1px solid #ddd;"><strong>Slot</strong></td>
                <td style="padding:10px; border:1px solid #ddd;">{slot}</td>
              </tr>
              <tr>
                <td style="padding:10px; border:1px solid #ddd;"><strong>Disease / Reason</strong></td>
                <td style="padding:10px; border:1px solid #ddd;">{disease}</td>
              </tr>
              <tr style="background:#f8f9fa;">
                <td style="padding:10px; border:1px solid #ddd;"><strong>Contact</strong></td>
                <td style="padding:10px; border:1px solid #ddd;">{number}</td>
              </tr>
            </table>

            <p style="color:#6c757d; font-size:14px;">
              Please arrive <strong>10 minutes</strong> before your scheduled time.<br>
              Carry a valid ID and any previous medical records.
            </p>

            <div style="background:#fff3cd; padding:15px; border-radius:5px;
                        border-left:4px solid #ffc107; margin-top:20px;">
              <strong>⚠️ Note:</strong> If you need to cancel or reschedule,
              please contact us at least 2 hours before your appointment.
            </div>
          </div>

          <div style="background:#f8f9fa; padding:15px; text-align:center;
                      color:#6c757d; font-size:12px;">
            This is an automated message from HMS. Please do not reply to this email.
          </div>

        </div>
        """
        mail.send(msg)
        return True
    except Exception as e:
        print(f"Email error: {e}")
        return False


# ============================================================
#   ORIGINAL MODELS
# ============================================================

class Test(db.Model):
    id = db.Column(db.Integer, primary_key=True)
    name = db.Column(db.String(100))
    email = db.Column(db.String(100))


class User(UserMixin, db.Model):
    id = db.Column(db.Integer, primary_key=True)
    username = db.Column(db.String(50))
    usertype = db.Column(db.String(50))
    email = db.Column(db.String(50), unique=True)
    password = db.Column(db.String(1000))


class Patients(db.Model):
    pid = db.Column(db.Integer, primary_key=True)
    email = db.Column(db.String(50))
    name = db.Column(db.String(50))
    gender = db.Column(db.String(50))
    slot = db.Column(db.String(50))
    disease = db.Column(db.String(50))
    time = db.Column(db.String(50), nullable=False)
    date = db.Column(db.String(50), nullable=False)
    dept = db.Column(db.String(50))
    number = db.Column(db.String(50))


class Doctors(db.Model):
    did = db.Column(db.Integer, primary_key=True)
    email = db.Column(db.String(50))
    doctorname = db.Column(db.String(50))
    dept = db.Column(db.String(50))


class Trigr(db.Model):
    tid = db.Column(db.Integer, primary_key=True)
    pid = db.Column(db.Integer)
    email = db.Column(db.String(50))
    name = db.Column(db.String(50))
    action = db.Column(db.String(50))
    timestamp = db.Column(db.String(50))


# ============================================================
#   NEW MODELS
# ============================================================

class Bed(db.Model):
    __tablename__ = 'bed'
    bed_id = db.Column(db.Integer, primary_key=True, autoincrement=True)
    ward_name = db.Column(db.String(100), nullable=False)
    room_no = db.Column(db.String(20), nullable=False)
    bed_type = db.Column(db.String(50), nullable=False)
    is_occupied = db.Column(db.Boolean, nullable=False, default=False)


class Admission(db.Model):
    __tablename__ = 'admission'
    admission_id = db.Column(db.Integer, primary_key=True, autoincrement=True)
    patient_id = db.Column(db.Integer, db.ForeignKey('patients.pid', ondelete='CASCADE'), nullable=False)
    bed_id = db.Column(db.Integer, db.ForeignKey('bed.bed_id'), nullable=False)
    admit_date = db.Column(db.Date, nullable=False)
    discharge_date = db.Column(db.Date, nullable=True)

    patient = db.relationship('Patients', backref='admissions')
    bed = db.relationship('Bed', backref='admissions')


class Medicine(db.Model):
    __tablename__ = 'medicine'
    med_id = db.Column(db.Integer, primary_key=True, autoincrement=True)
    name = db.Column(db.String(100), nullable=False)
    category = db.Column(db.String(100), nullable=False)
    quantity = db.Column(db.Integer, nullable=False, default=0)
    unit_price = db.Column(db.Numeric(10, 2), nullable=False)
    reorder_level = db.Column(db.Integer, nullable=False, default=10)


class Prescription(db.Model):
    __tablename__ = 'prescription'
    pres_id = db.Column(db.Integer, primary_key=True, autoincrement=True)
    patient_id = db.Column(db.Integer, db.ForeignKey('patients.pid', ondelete='CASCADE'), nullable=False)
    doctor_id = db.Column(db.Integer, db.ForeignKey('doctors.did'), nullable=False)
    med_id = db.Column(db.Integer, db.ForeignKey('medicine.med_id'), nullable=False)
    dosage = db.Column(db.String(100), nullable=False)
    duration = db.Column(db.String(50), nullable=False)

    patient = db.relationship('Patients', backref='prescriptions')
    doctor = db.relationship('Doctors', backref='prescriptions')
    medicine = db.relationship('Medicine', backref='prescriptions')


class LabTest(db.Model):
    __tablename__ = 'lab_test'
    test_id = db.Column(db.Integer, primary_key=True, autoincrement=True)
    test_name = db.Column(db.String(100), nullable=False)
    normal_range = db.Column(db.String(100), nullable=False)
    price = db.Column(db.Numeric(10, 2), nullable=False)


class LabReport(db.Model):
    __tablename__ = 'lab_report'
    report_id = db.Column(db.Integer, primary_key=True, autoincrement=True)
    patient_id = db.Column(db.Integer, db.ForeignKey('patients.pid', ondelete='CASCADE'), nullable=False)
    test_id = db.Column(db.Integer, db.ForeignKey('lab_test.test_id'), nullable=False)
    result = db.Column(db.Text, nullable=False)
    report_date = db.Column(db.Date, nullable=False)

    patient = db.relationship('Patients', backref='lab_reports')
    lab_test = db.relationship('LabTest', backref='lab_reports')


class Bill(db.Model):
    __tablename__ = 'bill'
    bill_id = db.Column(db.Integer, primary_key=True, autoincrement=True)
    patient_id = db.Column(db.Integer, db.ForeignKey('patients.pid', ondelete='CASCADE'), nullable=False)
    consult_fee = db.Column(db.Numeric(10, 2), nullable=False, default=0.00)
    bed_charge = db.Column(db.Numeric(10, 2), nullable=False, default=0.00)
    med_charge = db.Column(db.Numeric(10, 2), nullable=False, default=0.00)
    lab_charge = db.Column(db.Numeric(10, 2), nullable=False, default=0.00)

    patient = db.relationship('Patients', backref='bills')

    @property
    def total(self):
        return float(self.consult_fee or 0) + float(self.bed_charge or 0) + \
               float(self.med_charge or 0) + float(self.lab_charge or 0)


# ============================================================
#   ORIGINAL ROUTES
# ============================================================

@app.route('/')
def index():
    return render_template('index.html')


@app.route('/doctors', methods=['POST', 'GET'])
def doctors():
    if request.method == "POST":
        email = request.form.get('email')
        doctorname = request.form.get('doctorname')
        dept = request.form.get('dept')
        query = Doctors(email=email, doctorname=doctorname, dept=dept)
        db.session.add(query)
        db.session.commit()
        flash("Information is Stored", "primary")
    return render_template('doctor.html')


@app.route('/patients', methods=['POST', 'GET'])
@login_required
def patient():
    doct = Doctors.query.all()
    if request.method == "POST":
        email    = request.form.get('email')
        name     = request.form.get('name')
        gender   = request.form.get('gender')
        slot     = request.form.get('slot')
        disease  = request.form.get('disease')
        time     = request.form.get('time')
        date_val = request.form.get('date')
        dept     = request.form.get('dept')
        number   = request.form.get('number')

        if len(number) != 10:
            flash("Please give 10 digit number")
            return render_template('patient.html', doct=doct)

        query = Patients(email=email, name=name, gender=gender, slot=slot,
                         disease=disease, time=time, date=date_val, dept=dept, number=number)
        db.session.add(query)
        db.session.commit()


        sent = send_booking_email(email, name, dept, date_val, time, slot, disease, number)
        if sent:
            flash("Booking Confirmed! A confirmation email has been sent to you.", "info")
        else:
            flash("Booking Confirmed! (Email could not be sent, check mail config.)", "warning")

    return render_template('patient.html', doct=doct)


@app.route('/bookings')
@login_required
def bookings():
    em = current_user.email
    if current_user.usertype == "Doctor":
        query = Patients.query.all()
    else:
        query = Patients.query.filter_by(email=em)
    return render_template('booking.html', query=query)


@app.route("/edit/<string:pid>", methods=['POST', 'GET'])
@login_required
def edit(pid):
    if request.method == "POST":
        post = Patients.query.filter_by(pid=pid).first()
        post.email   = request.form.get('email')
        post.name    = request.form.get('name')
        post.gender  = request.form.get('gender')
        post.slot    = request.form.get('slot')
        post.disease = request.form.get('disease')
        post.time    = request.form.get('time')
        post.date    = request.form.get('date')
        post.dept    = request.form.get('dept')
        post.number  = request.form.get('number')
        db.session.commit()
        flash("Slot is Updated", "success")
        return redirect('/bookings')
    posts = Patients.query.filter_by(pid=pid).first()
    return render_template('edit.html', posts=posts)


@app.route("/delete/<string:pid>", methods=['POST', 'GET'])
@login_required
def delete(pid):
    query = Patients.query.filter_by(pid=pid).first()
    db.session.delete(query)
    db.session.commit()
    flash("Slot Deleted Successful", "danger")
    return redirect('/bookings')


@app.route('/signup', methods=['POST', 'GET'])
def signup():
    if request.method == "POST":
        username = request.form.get('username')
        usertype = request.form.get('usertype')
        email    = request.form.get('email')
        password = request.form.get('password')
        user = User.query.filter_by(email=email).first()
        if user:
            flash("Email Already Exist", "warning")
            return render_template('/signup.html')
        myquery = User(username=username, usertype=usertype, email=email, password=password)
        db.session.add(myquery)
        db.session.commit()
        flash("Signup Success Please Login", "success")
        return render_template('login.html')
    return render_template('signup.html')


@app.route('/login', methods=['POST', 'GET'])
def login():
    if request.method == "POST":
        email    = request.form.get('email')
        password = request.form.get('password')
        user = User.query.filter_by(email=email).first()
        if user and user.password == password:
            login_user(user)
            flash("Login Success", "primary")
            return redirect(url_for('index'))
        else:
            flash("Invalid credentials", "danger")
            return render_template('login.html')
    return render_template('login.html')


@app.route('/logout')
@login_required
def logout():
    logout_user()
    flash("Logout Successful", "warning")
    return redirect(url_for('login'))


@app.route('/test')
def test():
    try:
        Test.query.all()
        return 'My database is Connected'
    except:
        return 'My db is not Connected'


@app.route('/details')
@login_required
def details():
    posts = Trigr.query.all()
    return render_template('trigers.html', posts=posts)


@app.route('/search', methods=['POST', 'GET'])
@login_required
def search():
    if request.method == "POST":
        query = request.form.get('search')
        name = Doctors.query.filter_by(doctorname=query).first()
        if name:
            flash("Doctor is Available", "info")
        else:
            flash("Doctor is Not Available", "danger")
    return render_template('index.html')


# ============================================================
#   NEW ROUTES
# ============================================================

# ---------- BED ----------

@app.route('/beds')
@login_required
def beds():
    all_beds = Bed.query.all()
    return render_template('beds.html', beds=all_beds)


@app.route('/beds/add', methods=['POST', 'GET'])
@login_required
def add_bed():
    if request.method == "POST":
        bed = Bed(
            ward_name=request.form.get('ward_name'),
            room_no=request.form.get('room_no'),
            bed_type=request.form.get('bed_type'),
            is_occupied=False
        )
        db.session.add(bed)
        db.session.commit()
        flash("Bed added successfully", "success")
        return redirect(url_for('beds'))
    return render_template('add_bed.html')


# ---------- ADMISSION ----------

@app.route('/admissions')
@login_required
def admissions():
    all_admissions = Admission.query.all()
    return render_template('admissions.html', admissions=all_admissions, today=date.today())


@app.route('/admissions/add', methods=['POST', 'GET'])
@login_required
def add_admission():
    patients = Patients.query.all()
    available_beds = Bed.query.filter_by(is_occupied=False).all()
    if request.method == "POST":
        bed_id = int(request.form.get('bed_id'))
        admission = Admission(
            patient_id=int(request.form.get('patient_id')),
            bed_id=bed_id,
            admit_date=request.form.get('admit_date'),
            discharge_date=request.form.get('discharge_date') or None
        )
        bed = Bed.query.get(bed_id)
        if bed:
            bed.is_occupied = True
        db.session.add(admission)
        db.session.commit()
        flash("Patient admitted successfully", "success")
        return redirect(url_for('admissions'))
    return render_template('add_admission.html', patients=patients, beds=available_beds)


@app.route('/admissions/discharge/<int:admission_id>', methods=['POST'])
@login_required
def discharge(admission_id):
    admission = Admission.query.get_or_404(admission_id)
    admission.discharge_date = date.today()
    bed = Bed.query.get(admission.bed_id)
    if bed:
        bed.is_occupied = False
    db.session.commit()
    flash("Patient discharged successfully", "info")
    return redirect(url_for('admissions'))


# ---------- MEDICINE ----------

@app.route('/medicines')
@login_required
def medicines():
    all_meds = Medicine.query.all()
    return render_template('medicines.html', medicines=all_meds)


@app.route('/medicines/add', methods=['POST', 'GET'])
@login_required
def add_medicine():
    if request.method == "POST":
        med = Medicine(
            name=request.form.get('name'),
            category=request.form.get('category'),
            quantity=int(request.form.get('quantity')),
            unit_price=float(request.form.get('unit_price')),
            reorder_level=int(request.form.get('reorder_level'))
        )
        db.session.add(med)
        db.session.commit()
        flash("Medicine added successfully", "success")
        return redirect(url_for('medicines'))
    return render_template('add_medicine.html')

# ---------- PRESCRIPTION ----------
@app.route('/prescriptions')
@login_required
def prescriptions():
    prescriptions = Prescription.query.order_by(
        Prescription.patient_id, Prescription.pres_id
    ).all()
    return render_template('prescriptions.html', prescriptions=prescriptions)


@app.route('/prescriptions/add', methods=['POST', 'GET'])
@login_required
def add_prescription():
    patients       = Patients.query.all()
    doctors        = Doctors.query.all()
    medicines_list = Medicine.query.all()
    if request.method == "POST":
        patient_id = int(request.form.get('patient_id'))
        doctor_id  = int(request.form.get('doctor_id')) 
        med_ids   = request.form.getlist('med_id[]')
        dosages   = request.form.getlist('dosage[]')
        durations = request.form.getlist('duration[]')

        if not med_ids:
            flash("Please add at least one medicine.", "warning")
            return render_template('add_prescription.html',
                                   patients=patients, doctors=doctors, medicines=medicines_list)

        saved = 0
        for med_id, dosage, duration in zip(med_ids, dosages, durations):
            if not med_id:
                continue
            pres = Prescription(
                patient_id=patient_id,
                doctor_id=doctor_id,
                med_id=int(med_id),
                dosage=dosage.strip(),
                duration=duration.strip()
            )
            db.session.add(pres)
            saved += 1

        db.session.commit()
        flash(f"Prescription saved — {saved} medicine(s) added successfully.", "success")
        return redirect(url_for('prescriptions'))

    return render_template('add_prescription.html',
                           patients=patients, doctors=doctors, medicines=medicines_list)


# ---------- LAB TEST ----------

@app.route('/labtests')
@login_required
def lab_tests():
    tests = LabTest.query.all()
    return render_template('lab_tests.html', tests=tests)


@app.route('/labtests/add', methods=['POST', 'GET'])
@login_required
def add_lab_test():
    if request.method == "POST":
        lt = LabTest(
            test_name=request.form.get('test_name'),
            normal_range=request.form.get('normal_range'),
            price=float(request.form.get('price'))
        )
        db.session.add(lt)
        db.session.commit()
        flash("Lab test added successfully", "success")
        return redirect(url_for('lab_tests'))
    return render_template('add_lab_test.html')


# ---------- LAB REPORT ----------

@app.route('/labreports')
@login_required
def lab_reports():
    reports = LabReport.query.all()
    return render_template('lab_reports.html', reports=reports)


@app.route('/labreports/add', methods=['POST', 'GET'])
@login_required
def add_lab_report():
    patients = Patients.query.all()
    tests    = LabTest.query.all()
    if request.method == "POST":
        report = LabReport(
            patient_id=int(request.form.get('patient_id')),
            test_id=int(request.form.get('test_id')),
            result=request.form.get('result'),
            report_date=request.form.get('report_date')
        )
        db.session.add(report)
        db.session.commit()
        flash("Lab report saved successfully", "success")
        return redirect(url_for('lab_reports'))
    return render_template('add_lab_report.html', patients=patients, tests=tests)


# ---------- BILL ----------

@app.route('/bills')
@login_required
def bills():
    all_bills = Bill.query.all()
    return render_template('bills.html', bills=all_bills)


@app.route('/bills/add', methods=['POST', 'GET'])
@login_required
def add_bill():
    patients = Patients.query.all()
    if request.method == "POST":
        bill = Bill(
            patient_id=int(request.form.get('patient_id')),
            consult_fee=float(request.form.get('consult_fee') or 0),
            bed_charge=float(request.form.get('bed_charge') or 0),
            med_charge=float(request.form.get('med_charge') or 0),
            lab_charge=float(request.form.get('lab_charge') or 0)
        )
        db.session.add(bill)
        db.session.commit()
        flash(f"Bill generated. Total: ₹{bill.total:.2f}", "success")
        return redirect(url_for('bills'))
    return render_template('add_bill.html', patients=patients)


@app.route('/bills/view/<int:bill_id>')
@login_required
def view_bill(bill_id):
    bill = Bill.query.get_or_404(bill_id)
    return render_template('view_bill.html', bill=bill)


# ============================================================

if __name__ == '__main__':
    app.run(debug=True)