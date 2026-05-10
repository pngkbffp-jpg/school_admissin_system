from flask import Flask, render_template, request, redirect, url_for, session, flash
from flask_sqlalchemy import SQLAlchemy
from sqlalchemy import func
from werkzeug.security import generate_password_hash, check_password_hash
from functools import wraps
from datetime import date, datetime, timedelta
import os

app = Flask(__name__)
app.config['SECRET_KEY'] = os.getenv('SECRET_KEY', 'change-this-secret-key')
app.config['SQLALCHEMY_DATABASE_URI'] = os.getenv(
    'DATABASE_URL',
    'sqlite:///education_system.db'
)
app.config['SQLALCHEMY_TRACK_MODIFICATIONS'] = False

db = SQLAlchemy(app)

# Models
class User(db.Model):
    id = db.Column(db.Integer, primary_key=True)
    username = db.Column(db.String(80), unique=True, nullable=False)
    password_hash = db.Column(db.String(200), nullable=False)
    full_name = db.Column(db.String(120), nullable=False)
    role = db.Column(db.String(50), nullable=False)

    def set_password(self, password):
        self.password_hash = generate_password_hash(password)

    def check_password(self, password):
        return check_password_hash(self.password_hash, password)

class Student(db.Model):
    id = db.Column(db.Integer, primary_key=True)
    name = db.Column(db.String(120), nullable=False)
    grade = db.Column(db.String(20), nullable=False)
    guardian = db.Column(db.String(120), nullable=False)
    notes = db.Column(db.String(250), nullable=True)

class Teacher(db.Model):
    id = db.Column(db.Integer, primary_key=True)
    name = db.Column(db.String(120), nullable=False)
    subject = db.Column(db.String(100), nullable=False)
    email = db.Column(db.String(120), nullable=False)
    phone = db.Column(db.String(50), nullable=True)

class Subject(db.Model):
    id = db.Column(db.Integer, primary_key=True)
    code = db.Column(db.String(20), unique=True, nullable=False)
    name = db.Column(db.String(120), nullable=False)
    description = db.Column(db.String(250), nullable=True)
    grade = db.Column(db.String(20), nullable=False)

class ClassRoom(db.Model):
    id = db.Column(db.Integer, primary_key=True)
    name = db.Column(db.String(120), nullable=False)
    grade = db.Column(db.String(20), nullable=False)
    form_teacher_id = db.Column(db.Integer, db.ForeignKey('teacher.id'), nullable=True)
    schedule = db.Column(db.String(250), nullable=True)
    notes = db.Column(db.String(250), nullable=True)

    form_teacher = db.relationship('Teacher', backref='class_rooms')

class AdmissionRequest(db.Model):
    id = db.Column(db.Integer, primary_key=True)
    student_name = db.Column(db.String(120), nullable=False)
    grade = db.Column(db.String(50), nullable=False)
    guardian = db.Column(db.String(120), nullable=False)
    contact = db.Column(db.String(120), nullable=False)
    submitted_date = db.Column(db.Date, default=date.today, nullable=False)
    status = db.Column(db.String(40), default='Pending', nullable=False)
    decision_notes = db.Column(db.String(300), nullable=True)

class StudentAttendance(db.Model):
    id = db.Column(db.Integer, primary_key=True)
    student_id = db.Column(db.Integer, db.ForeignKey('student.id'), nullable=False)
    date = db.Column(db.Date, nullable=False)
    status = db.Column(db.String(40), nullable=False)
    remarks = db.Column(db.String(250), nullable=True)

    student = db.relationship('Student', backref='attendances')

class FeePayment(db.Model):
    id = db.Column(db.Integer, primary_key=True)
    student_id = db.Column(db.Integer, db.ForeignKey('student.id'), nullable=False)
    term_id = db.Column(db.Integer, db.ForeignKey('term.id'), nullable=False)
    amount = db.Column(db.Float, nullable=False)
    due_date = db.Column(db.Date, nullable=False)
    payment_date = db.Column(db.Date, nullable=True)
    payment_method = db.Column(db.String(60), nullable=True)
    status = db.Column(db.String(40), nullable=False, default='Pending')

    student = db.relationship('Student', backref='fee_payments')
    term = db.relationship('Term', backref='fee_payments')

class DisciplineRecord(db.Model):
    id = db.Column(db.Integer, primary_key=True)
    student_id = db.Column(db.Integer, db.ForeignKey('student.id'), nullable=False)
    date = db.Column(db.Date, nullable=False)
    category = db.Column(db.String(80), nullable=False)
    action_taken = db.Column(db.String(200), nullable=False)
    remarks = db.Column(db.String(250), nullable=True)

    student = db.relationship('Student', backref='discipline_records')

class Term(db.Model):
    id = db.Column(db.Integer, primary_key=True)
    name = db.Column(db.String(120), nullable=False)
    start_date = db.Column(db.Date, nullable=False)
    end_date = db.Column(db.Date, nullable=False)
    status = db.Column(db.String(30), nullable=False)
    notes = db.Column(db.String(250), nullable=True)

class Enrollment(db.Model):
    id = db.Column(db.Integer, primary_key=True)
    student_id = db.Column(db.Integer, db.ForeignKey('student.id'), nullable=False)
    term_id = db.Column(db.Integer, db.ForeignKey('term.id'), nullable=False)
    enrollment_date = db.Column(db.Date, nullable=False)
    status = db.Column(db.String(30), nullable=False, default='Active')

    student = db.relationship('Student', backref='enrollments')
    term = db.relationship('Term', backref='enrollments')

class Event(db.Model):
    id = db.Column(db.Integer, primary_key=True)
    title = db.Column(db.String(150), nullable=False)
    description = db.Column(db.String(300), nullable=True)
    date = db.Column(db.Date, nullable=False)
    start_time = db.Column(db.String(10), nullable=True)
    end_time = db.Column(db.String(10), nullable=True)
    location = db.Column(db.String(150), nullable=True)
    event_type = db.Column(db.String(50), nullable=True)

class StudentScorecard(db.Model):
    id = db.Column(db.Integer, primary_key=True)
    student_id = db.Column(db.Integer, db.ForeignKey('student.id'), nullable=False)
    date = db.Column(db.Date, nullable=False)
    score = db.Column(db.Integer, nullable=False)
    status = db.Column(db.String(60), nullable=False)
    notes = db.Column(db.String(250), nullable=True)

    student = db.relationship('Student', backref='scorecards')

class TeacherScorecard(db.Model):
    id = db.Column(db.Integer, primary_key=True)
    teacher_id = db.Column(db.Integer, db.ForeignKey('teacher.id'), nullable=False)
    date = db.Column(db.Date, nullable=False)
    score = db.Column(db.Integer, nullable=False)
    status = db.Column(db.String(60), nullable=False)
    notes = db.Column(db.String(250), nullable=True)

    teacher = db.relationship('Teacher', backref='scorecards')

# Helpers
def login_required(view):
    @wraps(view)
    def wrapped_view(**kwargs):
        if 'user_id' not in session:
            return redirect(url_for('login'))
        return view(**kwargs)
    return wrapped_view

def admin_required(view):
    @wraps(view)
    def wrapped_view(**kwargs):
        if 'user_id' not in session:
            return redirect(url_for('login'))
        user = User.query.get(session['user_id'])
        if not user or user.role != 'SchoolHeadTeacher':
            flash('Access restricted to SchoolHead Teacher only.', 'danger')
            return redirect(url_for('dashboard'))
        return view(**kwargs)
    return wrapped_view


def teacher_required(view):
    @wraps(view)
    def wrapped_view(**kwargs):
        if 'user_id' not in session:
            return redirect(url_for('login'))
        user = User.query.get(session['user_id'])
        if not user or user.role != 'Teacher':
            flash('Access restricted to teachers only.', 'danger')
            return redirect(url_for('dashboard'))
        return view(**kwargs)
    return wrapped_view


def ensure_database():
    db.create_all()
    if User.query.count() == 0:
        seed_data()

def seed_data():
    admin = User(username='schoolhead', full_name='SchoolHead Teacher', role='SchoolHeadTeacher')
    admin.set_password('admin123')

    teacher1 = User(username='grace', full_name='Grace N.', role='Teacher')
    teacher1.set_password('teacher123')

    teacher2 = User(username='leo', full_name='Leo T.', role='Teacher')
    teacher2.set_password('teacher123')

    db.session.add_all([admin, teacher1, teacher2])
    db.session.commit()

    student1 = Student(name='Mary K.', grade='Year 9', guardian='Peter K.', notes='New admission')
    student2 = Student(name='James L.', grade='Year 10', guardian='Ana L.', notes='Needs assessment support')
    db.session.add_all([student1, student2])
    db.session.add_all([
        Teacher(name='Grace N.', subject='Mathematics', email='grace@example.com', phone='+675 7000 0000'),
        Teacher(name='Leo T.', subject='Science', email='leo@example.com', phone='+675 7000 0001'),
    ])
    term1 = Term(name='Term 1 - 2026', start_date=date(2026, 2, 1), end_date=date(2026, 5, 31), status='Active', notes='Term 1 PNG school year')
    term2 = Term(name='Term 2 - 2026', start_date=date(2026, 6, 15), end_date=date(2026, 9, 15), status='Upcoming', notes='Term 2 planned start')
    db.session.add_all([term1, term2])
    db.session.commit()
    enrollment1 = Enrollment(student_id=student1.id, term_id=term1.id, enrollment_date=date(2026, 2, 1), status='Active')
    enrollment2 = Enrollment(student_id=student2.id, term_id=term1.id, enrollment_date=date(2026, 2, 2), status='Active')
    subject1 = Subject(code='MAT09', name='Mathematics', description='Numeracy and problem solving', grade='Year 9')
    subject2 = Subject(code='SCI10', name='Science', description='Basic biology and chemistry', grade='Year 10')
    class1 = ClassRoom(name='9A', grade='Year 9', form_teacher=Teacher.query.first(), schedule='Mon: Math, Tue: English, Wed: Science', notes='Form class 9A')
    class2 = ClassRoom(name='10A', grade='Year 10', form_teacher=Teacher.query.filter_by(name='Leo T.').first(), schedule='Mon: Science, Tue: Math, Thu: Social Studies', notes='Form class 10A')
    admission1 = AdmissionRequest(student_name='Tim K.', grade='Year 9', guardian='Maria K.', contact='+675 7000 0010', submitted_date=date(2026, 1, 15), status='Pending', decision_notes='Requires medical records')
    attendance1 = StudentAttendance(student=student1, date=date(2026, 2, 3), status='Present', remarks='On time')
    attendance2 = StudentAttendance(student=student2, date=date(2026, 2, 3), status='Late', remarks='Arrived 15 mins late')
    fee1 = FeePayment(student=student1, term=term1, amount=420.00, due_date=date(2026, 2, 15), payment_date=date(2026, 2, 10), payment_method='Cash', status='Paid')
    fee2 = FeePayment(student=student2, term=term1, amount=420.00, due_date=date(2026, 2, 15), payment_method='Bank Transfer', status='Pending')
    discipline1 = DisciplineRecord(student=student2, date=date(2026, 2, 6), category='Late Arrival', action_taken='Parent call', remarks='Second late mark of the week')
    event1 = Event(title='Opening Assembly', description='School opening ceremony and term briefing.', date=date(2026, 2, 3), start_time='08:00', end_time='09:30', location='School Hall', event_type='Assembly')
    event2 = Event(title='Student Leadership Training', description='Training session for student leaders.', date=date(2026, 2, 10), start_time='13:00', end_time='15:00', location='Conference Room', event_type='Training')
    db.session.add_all([subject1, subject2, class1, class2, admission1, attendance1, attendance2, fee1, fee2, discipline1, event1, event2])
    score1 = StudentScorecard(student_id=student1.id, date=date(2026, 2, 5), score=90, status='On time', notes='Excellent punctuality this week.')
    score2 = StudentScorecard(student_id=student2.id, date=date(2026, 2, 5), score=75, status='Late', notes='Late on 2 occasions.')
    score3 = TeacherScorecard(teacher_id=1, date=date(2026, 2, 5), score=95, status='On time', notes='Teacher attendance is strong.')
    score4 = TeacherScorecard(teacher_id=2, date=date(2026, 2, 5), score=82, status='Slightly late', notes='Late arrival on one day.')
    db.session.add_all([enrollment1, enrollment2, score1, score2, score3, score4])
    db.session.commit()

# Routes
@app.route('/')
def home():
    return render_template('welcome.html')

@app.route('/login', methods=['GET', 'POST'])
def login():
    if 'user_id' in session:
        return redirect(url_for('dashboard'))
    if request.method == 'POST':
        username = request.form['username']
        password = request.form['password']
        user = User.query.filter_by(username=username).first()
        if user and user.check_password(password):
            session.clear()
            session['user_id'] = user.id
            session['user_role'] = user.role
            session['user_name'] = user.full_name
            return redirect(url_for('dashboard'))
        flash('Invalid username or password.', 'danger')
    return render_template('login.html')

@app.route('/logout')
@login_required
def logout():
    session.clear()
    flash('Logged out successfully.', 'success')
    return redirect(url_for('login'))

@app.route('/dashboard')
@login_required
def dashboard():
    user = User.query.get(session['user_id'])
    is_teacher = user.role == 'Teacher'
    teacher = None
    teacher_students = []
    teacher_scorecards = []
    student_ids = []

    if is_teacher:
        teacher = Teacher.query.filter_by(name=user.full_name).first()
        if teacher:
            teacher_students = Student.query.join(ClassRoom, Student.grade == ClassRoom.grade)\
                .filter(ClassRoom.form_teacher_id == teacher.id).order_by(Student.name).all()
            student_ids = [student.id for student in teacher_students]

        students = len(teacher_students)
        teachers = 1
        active_term = Term.query.filter_by(status='Active').order_by(Term.start_date).first()
        active_enrollments = Enrollment.query.filter(Enrollment.student_id.in_(student_ids)).count() if student_ids else 0
        grades = list({student.grade for student in teacher_students})
        pending_admissions = AdmissionRequest.query.filter(AdmissionRequest.status == 'Pending', AdmissionRequest.grade.in_(grades)).count() if grades else 0
        attendance_count = StudentAttendance.query.filter(StudentAttendance.student_id.in_(student_ids), StudentAttendance.date == date.today()).count() if student_ids else 0
        on_time_count = StudentAttendance.query.filter(StudentAttendance.student_id.in_(student_ids), StudentAttendance.date == date.today(), StudentAttendance.status == 'Present').count() if student_ids else 0
        attendance_rate = round((on_time_count / attendance_count * 100), 1) if attendance_count else 0
        fees_collected = db.session.query(func.coalesce(func.sum(FeePayment.amount), 0)).filter(FeePayment.student_id.in_(student_ids), FeePayment.status == 'Paid').scalar() or 0
        unpaid_fees = FeePayment.query.filter(FeePayment.student_id.in_(student_ids), FeePayment.status != 'Paid').count() if student_ids else 0
        discipline_incidents = DisciplineRecord.query.filter(DisciplineRecord.student_id.in_(student_ids), DisciplineRecord.date >= date.today() - timedelta(days=30)).count() if student_ids else 0
        avg_student_score = db.session.query(func.coalesce(func.avg(StudentScorecard.score), 0)).filter(StudentScorecard.student_id.in_(student_ids)).scalar() or 0
        avg_teacher_score = db.session.query(func.coalesce(func.avg(TeacherScorecard.score), 0)).filter(TeacherScorecard.teacher_id == teacher.id).scalar() or 0 if teacher else 0
        teacher_scorecards = TeacherScorecard.query.filter_by(teacher_id=teacher.id).order_by(TeacherScorecard.date.desc()).all() if teacher else []
    else:
        students = Student.query.count()
        teachers = Teacher.query.count()
        active_term = Term.query.filter_by(status='Active').order_by(Term.start_date).first()
        active_enrollments = Enrollment.query.count()
        pending_admissions = AdmissionRequest.query.filter_by(status='Pending').count()
        attendance_count = StudentAttendance.query.filter_by(date=date.today()).count()
        on_time_count = StudentAttendance.query.filter_by(date=date.today(), status='Present').count()
        attendance_rate = round((on_time_count / attendance_count * 100), 1) if attendance_count else 0
        fees_collected = db.session.query(func.sum(FeePayment.amount)).filter(FeePayment.status == 'Paid').scalar() or 0
        unpaid_fees = FeePayment.query.filter(FeePayment.status != 'Paid').count()
        discipline_incidents = DisciplineRecord.query.filter(DisciplineRecord.date >= date.today() - timedelta(days=30)).count()
        avg_student_score = db.session.query(func.avg(StudentScorecard.score)).scalar() or 0
        avg_teacher_score = db.session.query(func.avg(TeacherScorecard.score)).scalar() or 0

    # Events
    upcoming_events = Event.query.filter(Event.date >= date.today()).order_by(Event.date).limit(5).all()

    # Analytics data for charts
    # Attendance trend (last 7 days)
    attendance_trend = []
    attendance_dates = []
    for i in range(6, -1, -1):
        check_date = date.today() - timedelta(days=i)
        if is_teacher and student_ids:
            day_attendance = StudentAttendance.query.filter(StudentAttendance.student_id.in_(student_ids), StudentAttendance.date == check_date).count()
            day_present = StudentAttendance.query.filter(StudentAttendance.student_id.in_(student_ids), StudentAttendance.date == check_date, StudentAttendance.status == 'Present').count()
        else:
            day_attendance = StudentAttendance.query.filter_by(date=check_date).count()
            day_present = StudentAttendance.query.filter_by(date=check_date, status='Present').count()
        rate = round((day_present / day_attendance * 100), 1) if day_attendance else 0
        attendance_trend.append(rate)
        attendance_dates.append(check_date.strftime('%m/%d'))

    # Student enrollment by class using grade mapping
    if is_teacher and student_ids:
        class_enrollment = db.session.query(
            ClassRoom.name,
            func.count(Student.id).label('count')
        ).join(Student, Student.grade == ClassRoom.grade).filter(ClassRoom.form_teacher_id == teacher.id).group_by(ClassRoom.id, ClassRoom.name).all()
    else:
        class_enrollment = db.session.query(
            ClassRoom.name,
            func.count(Student.id).label('count')
        ).select_from(ClassRoom).outerjoin(
            Student,
            Student.grade == ClassRoom.grade
        ).group_by(ClassRoom.id, ClassRoom.name).all()

    class_labels = [cls[0] for cls in class_enrollment]
    class_counts = [cls[1] for cls in class_enrollment]

    # Fee collection status
    if is_teacher and student_ids:
        fee_status = db.session.query(
            FeePayment.status,
            func.count(FeePayment.id).label('count')
        ).filter(FeePayment.student_id.in_(student_ids)).group_by(FeePayment.status).all()
    else:
        fee_status = db.session.query(
            FeePayment.status,
            func.count(FeePayment.id).label('count')
        ).group_by(FeePayment.status).all()

    fee_labels = [status[0] for status in fee_status] if fee_status else ['No payments']
    fee_counts = [status[1] for status in fee_status] if fee_status else [0]

    # Discipline incidents by category
    if is_teacher and student_ids:
        discipline_types = db.session.query(
            DisciplineRecord.category,
            func.count(DisciplineRecord.id).label('count')
        ).filter(DisciplineRecord.student_id.in_(student_ids), DisciplineRecord.date >= date.today() - timedelta(days=30)).group_by(DisciplineRecord.category).all()
    else:
        discipline_types = db.session.query(
            DisciplineRecord.category,
            func.count(DisciplineRecord.id).label('count')
        ).filter(DisciplineRecord.date >= date.today() - timedelta(days=30)).group_by(DisciplineRecord.category).all()

    discipline_labels = [dt[0] for dt in discipline_types] if discipline_types else ['No incidents']
    discipline_counts = [dt[1] for dt in discipline_types] if discipline_types else [0]

    # Student performance distribution
    if is_teacher and student_ids:
        performance_ranges = db.session.query(
            func.floor(StudentScorecard.score / 10) * 10,
            func.count(StudentScorecard.id)
        ).filter(StudentScorecard.student_id.in_(student_ids)).group_by(func.floor(StudentScorecard.score / 10)).all()
    else:
        performance_ranges = db.session.query(
            func.floor(StudentScorecard.score / 10) * 10,
            func.count(StudentScorecard.id)
        ).group_by(func.floor(StudentScorecard.score / 10)).all()

    perf_labels = [f"{r[0]}-{r[0]+9}%" for r in performance_ranges] if performance_ranges else ['No data']
    perf_counts = [r[1] for r in performance_ranges] if performance_ranges else [0]

    # Real-time data (last 24 hours activity)
    recent_logins = 0
    if is_teacher:
        if grades:
            today_admissions = AdmissionRequest.query.filter(
                func.date(AdmissionRequest.submitted_date) == date.today(),
                AdmissionRequest.grade.in_(grades)
            ).count()
        else:
            today_admissions = 0
    else:
        today_admissions = AdmissionRequest.query.filter(
            func.date(AdmissionRequest.submitted_date) == date.today()
        ).count()

    return render_template(
        'dashboard.html',
        user=user,
        students=students,
        teachers=teachers,
        active_term=active_term,
        active_enrollments=active_enrollments,
        pending_admissions=pending_admissions,
        attendance_rate=attendance_rate,
        fees_collected=fees_collected,
        unpaid_fees=unpaid_fees,
        discipline_incidents=discipline_incidents,
        upcoming_events=upcoming_events,
        avg_student_score=round(avg_student_score, 1),
        avg_teacher_score=round(avg_teacher_score, 1),
        teacher=teacher,
        teacher_students=teacher_students,
        teacher_scorecards=teacher_scorecards,
        teacher_mode=is_teacher,
        # Analytics data
        attendance_trend=attendance_trend,
        attendance_dates=attendance_dates,
        class_labels=class_labels,
        class_counts=class_counts,
        fee_labels=fee_labels,
        fee_counts=fee_counts,
        discipline_labels=discipline_labels,
        discipline_counts=discipline_counts,
        perf_labels=perf_labels,
        perf_counts=perf_counts,
        recent_logins=recent_logins,
        today_admissions=today_admissions,
        today=date.today()
    )

@app.route('/teacher/students')
@teacher_required
def teacher_students():
    user = User.query.get(session['user_id'])
    teacher = Teacher.query.filter_by(name=user.full_name).first()
    if not teacher:
        flash('Teacher profile not found.', 'warning')
        return redirect(url_for('dashboard'))

    students = Student.query.join(ClassRoom, Student.grade == ClassRoom.grade)\
        .filter(ClassRoom.form_teacher_id == teacher.id).order_by(Student.name).all()
    return render_template('students.html', students=students)

@app.route('/teacher/scorecards')
@teacher_required
def my_teacher_scorecards():
    user = User.query.get(session['user_id'])
    teacher = Teacher.query.filter_by(name=user.full_name).first()
    cards = []
    if teacher:
        cards = TeacherScorecard.query.filter_by(teacher_id=teacher.id).order_by(TeacherScorecard.date.desc()).all()
    return render_template('teacher_scorecards.html', scorecards=cards, is_teacher=True)

@app.route('/students')
@admin_required
def students():
    all_students = Student.query.order_by(Student.name).all()
    return render_template('students.html', students=all_students)

@app.route('/teachers')
@admin_required
def teachers():
    all_teachers = Teacher.query.order_by(Teacher.name).all()
    return render_template('teachers.html', teachers=all_teachers)

@app.route('/admin/users')
@admin_required
def users():
    all_users = User.query.order_by(User.role, User.username).all()
    return render_template('users.html', users=all_users)

@app.route('/admin/users/add', methods=['GET', 'POST'])
@admin_required
def add_user():
    if request.method == 'POST':
        username = request.form['username'].strip()
        if User.query.filter_by(username=username).first():
            flash('Username already exists.', 'danger')
            return render_template('edit_user.html', action='Add', user=None)

        user = User(
            username=username,
            full_name=request.form['full_name'],
            role=request.form['role']
        )
        user.set_password(request.form['password'])
        db.session.add(user)
        db.session.commit()
        flash('User created successfully.', 'success')
        return redirect(url_for('users'))
    return render_template('edit_user.html', action='Add', user=None)

@app.route('/admin/users/edit/<int:user_id>', methods=['GET', 'POST'])
@admin_required
def edit_user(user_id):
    user = User.query.get_or_404(user_id)
    if request.method == 'POST':
        user.full_name = request.form['full_name']
        user.role = request.form['role']
        password = request.form.get('password')
        if password:
            user.set_password(password)
        db.session.commit()
        flash('User updated successfully.', 'success')
        return redirect(url_for('users'))
    return render_template('edit_user.html', action='Edit', user=user)

@app.route('/admin/users/delete/<int:user_id>', methods=['POST'])
@admin_required
def delete_user(user_id):
    user = User.query.get_or_404(user_id)
    if user.id == session['user_id']:
        flash('Cannot delete the signed-in user.', 'danger')
        return redirect(url_for('users'))
    db.session.delete(user)
    db.session.commit()
    flash('User removed.', 'success')
    return redirect(url_for('users'))

@app.route('/admin/reports')
@admin_required
def reports():
    grade_report = db.session.query(Student.grade, func.count(Student.id)).group_by(Student.grade).all()
    subject_report = db.session.query(Teacher.subject, func.count(Teacher.id)).group_by(Teacher.subject).all()
    term_report = db.session.query(Term.name, func.count(Enrollment.id)).join(Enrollment).group_by(Term.name).all()
    enrollment_by_grade = db.session.query(Student.grade, func.count(Enrollment.id)).join(Enrollment).group_by(Student.grade).all()
    return render_template('reports.html', grade_report=grade_report, subject_report=subject_report, term_report=term_report, enrollment_by_grade=enrollment_by_grade)

@app.route('/admin/subjects')
@admin_required
def subjects():
    all_subjects = Subject.query.order_by(Subject.grade, Subject.name).all()
    return render_template('subjects.html', subjects=all_subjects)

@app.route('/admin/subjects/add', methods=['GET', 'POST'])
@admin_required
def add_subject():
    if request.method == 'POST':
        subject = Subject(
            code=request.form['code'],
            name=request.form['name'],
            description=request.form.get('description'),
            grade=request.form['grade']
        )
        db.session.add(subject)
        db.session.commit()
        flash('Subject added successfully.', 'success')
        return redirect(url_for('subjects'))
    return render_template('edit_subject.html', action='Add', subject=None)

@app.route('/admin/subjects/edit/<int:subject_id>', methods=['GET', 'POST'])
@admin_required
def edit_subject(subject_id):
    subject = Subject.query.get_or_404(subject_id)
    if request.method == 'POST':
        subject.code = request.form['code']
        subject.name = request.form['name']
        subject.description = request.form.get('description')
        subject.grade = request.form['grade']
        db.session.commit()
        flash('Subject updated successfully.', 'success')
        return redirect(url_for('subjects'))
    return render_template('edit_subject.html', action='Edit', subject=subject)

@app.route('/admin/subjects/delete/<int:subject_id>', methods=['POST'])
@admin_required
def delete_subject(subject_id):
    subject = Subject.query.get_or_404(subject_id)
    db.session.delete(subject)
    db.session.commit()
    flash('Subject removed.', 'success')
    return redirect(url_for('subjects'))

@app.route('/admin/classes')
@admin_required
def classes():
    all_classes = ClassRoom.query.order_by(ClassRoom.grade, ClassRoom.name).all()
    return render_template('classes.html', classes=all_classes)

@app.route('/admin/classes/add', methods=['GET', 'POST'])
@admin_required
def add_class():
    teachers = Teacher.query.order_by(Teacher.name).all()
    if request.method == 'POST':
        class_room = ClassRoom(
            name=request.form['name'],
            grade=request.form['grade'],
            form_teacher_id=int(request.form['form_teacher_id']) if request.form['form_teacher_id'] else None,
            schedule=request.form.get('schedule'),
            notes=request.form.get('notes')
        )
        db.session.add(class_room)
        db.session.commit()
        flash('Class created successfully.', 'success')
        return redirect(url_for('classes'))
    return render_template('edit_class.html', action='Add', class_room=None, teachers=teachers)

@app.route('/admin/classes/edit/<int:class_id>', methods=['GET', 'POST'])
@admin_required
def edit_class(class_id):
    class_room = ClassRoom.query.get_or_404(class_id)
    teachers = Teacher.query.order_by(Teacher.name).all()
    if request.method == 'POST':
        class_room.name = request.form['name']
        class_room.grade = request.form['grade']
        class_room.form_teacher_id = int(request.form['form_teacher_id']) if request.form['form_teacher_id'] else None
        class_room.schedule = request.form.get('schedule')
        class_room.notes = request.form.get('notes')
        db.session.commit()
        flash('Class updated successfully.', 'success')
        return redirect(url_for('classes'))
    return render_template('edit_class.html', action='Edit', class_room=class_room, teachers=teachers)

@app.route('/admin/classes/delete/<int:class_id>', methods=['POST'])
@admin_required
def delete_class(class_id):
    class_room = ClassRoom.query.get_or_404(class_id)
    db.session.delete(class_room)
    db.session.commit()
    flash('Class removed.', 'success')
    return redirect(url_for('classes'))

@app.route('/admin/admissions')
@admin_required
def admissions():
    requests = AdmissionRequest.query.order_by(AdmissionRequest.submitted_date.desc()).all()
    return render_template('admissions.html', requests=requests)

@app.route('/admin/admissions/edit/<int:request_id>', methods=['GET', 'POST'])
@admin_required
def edit_admission(request_id):
    admission = AdmissionRequest.query.get_or_404(request_id)
    if request.method == 'POST':
        admission.status = request.form['status']
        admission.decision_notes = request.form.get('decision_notes')
        db.session.commit()
        flash('Admission request updated.', 'success')
        return redirect(url_for('admissions'))
    return render_template('edit_admission.html', action='Review', admission=admission)

@app.route('/admin/admissions/delete/<int:request_id>', methods=['POST'])
@admin_required
def delete_admission(request_id):
    admission = AdmissionRequest.query.get_or_404(request_id)
    db.session.delete(admission)
    db.session.commit()
    flash('Admission request removed.', 'success')
    return redirect(url_for('admissions'))

@app.route('/admin/attendance')
@admin_required
def attendance():
    records = StudentAttendance.query.order_by(StudentAttendance.date.desc()).all()
    students = Student.query.order_by(Student.name).all()
    return render_template('attendance.html', records=records, students=students)

@app.route('/admin/attendance/add', methods=['GET', 'POST'])
@admin_required
def add_attendance():
    students = Student.query.order_by(Student.name).all()
    if request.method == 'POST':
        attendance = StudentAttendance(
            student_id=int(request.form['student_id']),
            date=date.fromisoformat(request.form['date']),
            status=request.form['status'],
            remarks=request.form.get('remarks')
        )
        db.session.add(attendance)
        db.session.commit()
        flash('Attendance record saved.', 'success')
        return redirect(url_for('attendance'))
    return render_template('edit_attendance.html', action='Add', record=None, students=students)

@app.route('/admin/fees')
@admin_required
def fees():
    payments = FeePayment.query.order_by(FeePayment.due_date.desc()).all()
    students = Student.query.order_by(Student.name).all()
    terms = Term.query.order_by(Term.start_date).all()
    return render_template('fees.html', payments=payments, students=students, terms=terms)

@app.route('/admin/fees/add', methods=['GET', 'POST'])
@admin_required
def add_fee():
    students = Student.query.order_by(Student.name).all()
    terms = Term.query.order_by(Term.start_date).all()
    if request.method == 'POST':
        payment = FeePayment(
            student_id=int(request.form['student_id']),
            term_id=int(request.form['term_id']),
            amount=float(request.form['amount']),
            due_date=date.fromisoformat(request.form['due_date']),
            payment_date=date.fromisoformat(request.form['payment_date']) if request.form.get('payment_date') else None,
            payment_method=request.form.get('payment_method'),
            status=request.form['status']
        )
        db.session.add(payment)
        db.session.commit()
        flash('Payment record added.', 'success')
        return redirect(url_for('fees'))
    return render_template('edit_fee.html', action='Add', payment=None, students=students, terms=terms)

@app.route('/admin/fees/delete/<int:payment_id>', methods=['POST'])
@admin_required
def delete_fee(payment_id):
    payment = FeePayment.query.get_or_404(payment_id)
    db.session.delete(payment)
    db.session.commit()
    flash('Payment record removed.', 'success')
    return redirect(url_for('fees'))

@app.route('/admin/discipline')
@admin_required
def discipline():
    records = DisciplineRecord.query.order_by(DisciplineRecord.date.desc()).all()
    return render_template('discipline.html', records=records)

@app.route('/admin/discipline/add', methods=['GET', 'POST'])
@admin_required
def add_discipline():
    students = Student.query.order_by(Student.name).all()
    if request.method == 'POST':
        record = DisciplineRecord(
            student_id=int(request.form['student_id']),
            date=date.fromisoformat(request.form['date']),
            category=request.form['category'],
            action_taken=request.form['action_taken'],
            remarks=request.form.get('remarks')
        )
        db.session.add(record)
        db.session.commit()
        flash('Discipline record added.', 'success')
        return redirect(url_for('discipline'))
    return render_template('edit_discipline.html', action='Add', record=None, students=students)

@app.route('/admin/discipline/delete/<int:record_id>', methods=['POST'])
@admin_required
def delete_discipline(record_id):
    record = DisciplineRecord.query.get_or_404(record_id)
    db.session.delete(record)
    db.session.commit()
    flash('Discipline record removed.', 'success')
    return redirect(url_for('discipline'))

@app.route('/admission-request', methods=['GET', 'POST'])
def admission_request():
    if request.method == 'POST':
        admission = AdmissionRequest(
            student_name=request.form['student_name'],
            grade=request.form['grade'],
            guardian=request.form['guardian'],
            contact=request.form['contact'],
            submitted_date=date.today(),
            status='Pending'
        )
        db.session.add(admission)
        db.session.commit()
        flash('Admission request submitted successfully. We will contact you soon.', 'success')
        return redirect(url_for('admission_request'))
    return render_template('admission_request.html')

@app.route('/attendance/view', methods=['GET', 'POST'])
def attendance_view():
    attendance_records = None
    student_name = None
    if request.method == 'POST':
        student_name = request.form['student_name']
        student = Student.query.filter_by(name=student_name).first()
        if student:
            attendance_records = StudentAttendance.query.filter_by(student_id=student.id).order_by(StudentAttendance.date.desc()).all()
        else:
            flash('Student not found.', 'danger')
    return render_template('attendance_view.html', attendance_records=attendance_records, student_name=student_name)

@app.route('/attendance/compliance')
def attendance_compliance():
    today = date.today()
    today_attendance = StudentAttendance.query.filter_by(date=today).all()
    total_students = Student.query.count()
    present_count = sum(1 for a in today_attendance if a.status == 'Present')
    late_count = sum(1 for a in today_attendance if a.status == 'Late')
    absent_count = sum(1 for a in today_attendance if a.status == 'Absent')
    compliance_rate = round((present_count / total_students * 100), 1) if total_students else 0
    
    # Weekly compliance
    week_start = today - timedelta(days=today.weekday())
    weekly_attendance = StudentAttendance.query.filter(StudentAttendance.date >= week_start, StudentAttendance.date <= today).all()
    weekly_present = sum(1 for a in weekly_attendance if a.status == 'Present')
    weekly_total = len(weekly_attendance)
    weekly_rate = round((weekly_present / weekly_total * 100), 1) if weekly_total else 0
    
    return render_template('attendance_compliance.html', 
                         today_attendance=today_attendance,
                         present_count=present_count,
                         late_count=late_count,
                         absent_count=absent_count,
                         compliance_rate=compliance_rate,
                         weekly_rate=weekly_rate,
                         total_students=total_students)

@app.route('/admin/attendance/mark', methods=['GET', 'POST'])
@admin_required
def mark_attendance():
    students = Student.query.order_by(Student.name).all()
    if request.method == 'POST':
        attendance_date = date.fromisoformat(request.form['date'])
        for student in students:
            status = request.form.get(f'status_{student.id}', 'Absent')
            remarks = request.form.get(f'remarks_{student.id}', '')
            # Check if already exists
            existing = StudentAttendance.query.filter_by(student_id=student.id, date=attendance_date).first()
            if existing:
                existing.status = status
                existing.remarks = remarks
            else:
                attendance = StudentAttendance(
                    student_id=student.id,
                    date=attendance_date,
                    status=status,
                    remarks=remarks
                )
                db.session.add(attendance)
        db.session.commit()
        flash('Attendance marked successfully.', 'success')
        return redirect(url_for('attendance'))
    return render_template('mark_attendance.html', students=students, today=date.today().isoformat())

@app.route('/admin/events')
@admin_required
def events():
    all_events = Event.query.order_by(Event.date, Event.start_time).all()
    return render_template('events.html', events=all_events)

@app.route('/admin/events/add', methods=['GET', 'POST'])
@admin_required
def add_event():
    if request.method == 'POST':
        event = Event(
            title=request.form['title'],
            description=request.form.get('description'),
            date=date.fromisoformat(request.form['date']),
            start_time=request.form.get('start_time'),
            end_time=request.form.get('end_time'),
            location=request.form.get('location'),
            event_type=request.form.get('event_type')
        )
        db.session.add(event)
        db.session.commit()
        flash('Event created successfully.', 'success')
        return redirect(url_for('events'))
    return render_template('edit_event.html', action='Add', event=None)

@app.route('/admin/events/edit/<int:event_id>', methods=['GET', 'POST'])
@admin_required
def edit_event(event_id):
    event = Event.query.get_or_404(event_id)
    if request.method == 'POST':
        event.title = request.form['title']
        event.description = request.form.get('description')
        event.date = date.fromisoformat(request.form['date'])
        event.start_time = request.form.get('start_time')
        event.end_time = request.form.get('end_time')
        event.location = request.form.get('location')
        event.event_type = request.form.get('event_type')
        db.session.commit()
        flash('Event updated successfully.', 'success')
        return redirect(url_for('events'))
    return render_template('edit_event.html', action='Edit', event=event)

@app.route('/admin/events/delete/<int:event_id>', methods=['POST'])
@admin_required
def delete_event(event_id):
    event = Event.query.get_or_404(event_id)
    db.session.delete(event)
    db.session.commit()
    flash('Event removed.', 'success')
    return redirect(url_for('events'))

@app.route('/admin/scorecards/students')
@admin_required
def student_scorecards():
    cards = StudentScorecard.query.order_by(StudentScorecard.date.desc()).all()
    return render_template('student_scorecards.html', scorecards=cards)

@app.route('/admin/scorecards/students/add', methods=['GET', 'POST'])
@admin_required
def add_student_scorecard():
    students = Student.query.order_by(Student.name).all()
    if request.method == 'POST':
        card = StudentScorecard(
            student_id=int(request.form['student_id']),
            date=date.fromisoformat(request.form['date']),
            score=int(request.form['score']),
            status=request.form['status'],
            notes=request.form.get('notes')
        )
        db.session.add(card)
        db.session.commit()
        flash('Student scorecard added.', 'success')
        return redirect(url_for('student_scorecards'))
    return render_template('edit_student_scorecard.html', action='Add', scorecard=None, students=students)

@app.route('/admin/scorecards/teachers')
@admin_required
def teacher_scorecards():
    cards = TeacherScorecard.query.order_by(TeacherScorecard.date.desc()).all()
    return render_template('teacher_scorecards.html', scorecards=cards)

@app.route('/admin/scorecards/teachers/add', methods=['GET', 'POST'])
@admin_required
def add_teacher_scorecard():
    teachers = Teacher.query.order_by(Teacher.name).all()
    if request.method == 'POST':
        card = TeacherScorecard(
            teacher_id=int(request.form['teacher_id']),
            date=date.fromisoformat(request.form['date']),
            score=int(request.form['score']),
            status=request.form['status'],
            notes=request.form.get('notes')
        )
        db.session.add(card)
        db.session.commit()
        flash('Teacher scorecard added.', 'success')
        return redirect(url_for('teacher_scorecards'))
    return render_template('edit_teacher_scorecard.html', action='Add', scorecard=None, teachers=teachers)

@app.route('/admin/scorecards/students/delete/<int:scorecard_id>', methods=['POST'])
@admin_required
def delete_student_scorecard(scorecard_id):
    card = StudentScorecard.query.get_or_404(scorecard_id)
    db.session.delete(card)
    db.session.commit()
    flash('Student scorecard removed.', 'success')
    return redirect(url_for('student_scorecards'))

@app.route('/admin/scorecards/teachers/delete/<int:scorecard_id>', methods=['POST'])
@admin_required
def delete_teacher_scorecard(scorecard_id):
    card = TeacherScorecard.query.get_or_404(scorecard_id)
    db.session.delete(card)
    db.session.commit()
    flash('Teacher scorecard removed.', 'success')
    return redirect(url_for('teacher_scorecards'))

@app.route('/admin/terms')
@admin_required
def terms():
    all_terms = Term.query.order_by(Term.start_date).all()
    return render_template('terms.html', terms=all_terms)

@app.route('/admin/terms/add', methods=['GET', 'POST'])
@admin_required
def add_term():
    if request.method == 'POST':
        term = Term(
            name=request.form['name'],
            start_date=date.fromisoformat(request.form['start_date']),
            end_date=date.fromisoformat(request.form['end_date']),
            status=request.form['status'],
            notes=request.form.get('notes')
        )
        db.session.add(term)
        db.session.commit()
        flash('Term added successfully.', 'success')
        return redirect(url_for('terms'))
    return render_template('edit_term.html', action='Add', term=None)

@app.route('/admin/terms/edit/<int:term_id>', methods=['GET', 'POST'])
@admin_required
def edit_term(term_id):
    term = Term.query.get_or_404(term_id)
    if request.method == 'POST':
        term.name = request.form['name']
        term.start_date = date.fromisoformat(request.form['start_date'])
        term.end_date = date.fromisoformat(request.form['end_date'])
        term.status = request.form['status']
        term.notes = request.form.get('notes')
        db.session.commit()
        flash('Term updated successfully.', 'success')
        return redirect(url_for('terms'))
    return render_template('edit_term.html', action='Edit', term=term)

@app.route('/admin/terms/delete/<int:term_id>', methods=['POST'])
@admin_required
def delete_term(term_id):
    term = Term.query.get_or_404(term_id)
    Enrollment.query.filter_by(term_id=term.id).delete()
    db.session.delete(term)
    db.session.commit()
    flash('Term removed.', 'success')
    return redirect(url_for('terms'))

@app.route('/admin/enrollments')
@admin_required
def enrollments():
    all_enrollments = Enrollment.query.order_by(Enrollment.enrollment_date.desc()).all()
    return render_template('enrollments.html', enrollments=all_enrollments)

@app.route('/admin/enrollments/add', methods=['GET', 'POST'])
@admin_required
def add_enrollment():
    students = Student.query.order_by(Student.name).all()
    terms = Term.query.order_by(Term.start_date).all()
    if request.method == 'POST':
        enrollment = Enrollment(
            student_id=int(request.form['student_id']),
            term_id=int(request.form['term_id']),
            enrollment_date=date.fromisoformat(request.form['enrollment_date']),
            status=request.form['status']
        )
        db.session.add(enrollment)
        db.session.commit()
        flash('Student enrolled successfully.', 'success')
        return redirect(url_for('enrollments'))
    return render_template('edit_enrollment.html', action='Add', enrollment=None, students=students, terms=terms)

@app.route('/admin/enrollments/delete/<int:enrollment_id>', methods=['POST'])
@admin_required
def delete_enrollment(enrollment_id):
    enrollment = Enrollment.query.get_or_404(enrollment_id)
    db.session.delete(enrollment)
    db.session.commit()
    flash('Enrollment removed.', 'success')
    return redirect(url_for('enrollments'))

@app.route('/admin/students', methods=['GET'])
@admin_required
def admin_students_list():
    all_students = Student.query.order_by(Student.name).all()
    return render_template('students.html', students=all_students, admin_view=True)

@app.route('/admin/students/add', methods=['GET', 'POST'])
@admin_required
def add_student():
    if request.method == 'POST':
        student = Student(
            name=request.form['name'],
            grade=request.form['grade'],
            guardian=request.form['guardian'],
            notes=request.form.get('notes')
        )
        db.session.add(student)
        db.session.commit()
        flash('Student added successfully.', 'success')
        return redirect(url_for('admin_students_list'))
    return render_template('edit_student.html', action='Add', student=None)

@app.route('/admin/students/edit/<int:student_id>', methods=['GET', 'POST'])
@admin_required
def edit_student(student_id):
    student = Student.query.get_or_404(student_id)
    if request.method == 'POST':
        student.name = request.form['name']
        student.grade = request.form['grade']
        student.guardian = request.form['guardian']
        student.notes = request.form.get('notes')
        db.session.commit()
        flash('Student updated successfully.', 'success')
        return redirect(url_for('admin_students_list'))
    return render_template('edit_student.html', action='Edit', student=student)

@app.route('/admin/students/delete/<int:student_id>', methods=['POST'])
@admin_required
def delete_student(student_id):
    student = Student.query.get_or_404(student_id)
    db.session.delete(student)
    db.session.commit()
    flash('Student removed.', 'success')
    return redirect(url_for('admin_students_list'))

@app.route('/admin/teachers', methods=['GET'])
@admin_required
def admin_teachers_list():
    all_teachers = Teacher.query.order_by(Teacher.name).all()
    return render_template('teachers.html', teachers=all_teachers, admin_view=True)

@app.route('/admin/teachers/add', methods=['GET', 'POST'])
@admin_required
def add_teacher():
    if request.method == 'POST':
        teacher = Teacher(
            name=request.form['name'],
            subject=request.form['subject'],
            email=request.form['email'],
            phone=request.form.get('phone')
        )
        db.session.add(teacher)
        db.session.commit()
        flash('Teacher added successfully.', 'success')
        return redirect(url_for('admin_teachers_list'))
    return render_template('edit_teacher.html', action='Add', teacher=None)

@app.route('/admin/teachers/edit/<int:teacher_id>', methods=['GET', 'POST'])
@admin_required
def edit_teacher(teacher_id):
    teacher = Teacher.query.get_or_404(teacher_id)
    if request.method == 'POST':
        teacher.name = request.form['name']
        teacher.subject = request.form['subject']
        teacher.email = request.form['email']
        teacher.phone = request.form.get('phone')
        db.session.commit()
        flash('Teacher updated successfully.', 'success')
        return redirect(url_for('admin_teachers_list'))
    return render_template('edit_teacher.html', action='Edit', teacher=teacher)

@app.route('/admin/teachers/delete/<int:teacher_id>', methods=['POST'])
@admin_required
def delete_teacher(teacher_id):
    teacher = Teacher.query.get_or_404(teacher_id)
    db.session.delete(teacher)
    db.session.commit()
    flash('Teacher removed.', 'success')
    return redirect(url_for('admin_teachers_list'))

@app.errorhandler(404)
def not_found(error):
    return render_template('404.html'), 404

if __name__ == '__main__':
    with app.app_context():
        ensure_database()
    app.run(
        host='0.0.0.0',
        port=int(os.getenv('PORT', 5000)),
        debug=os.getenv('FLASK_DEBUG', '0') == '1'
    )
