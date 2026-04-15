from sqlalchemy import or_, func
from sqlalchemy.exc import IntegrityError
from flask import flash, redirect, render_template, request, url_for, Blueprint
from flask_login import login_required
from . import db
from .forms import StudentForm
from .models import Student

students_bp = Blueprint("students", __name__)


@students_bp.route("/dashboard")
@login_required
def dashboard():
    total_students = Student.query.count()
    total_departments = db.session.query(func.count(func.distinct(Student.department))).scalar()
    recent_students = Student.query.order_by(Student.created_at.desc()).limit(5).all()

    return render_template(
        "dashboard.html",
        total_students=total_students,
        total_departments=total_departments,
        recent_students=recent_students
    )


@students_bp.route("/students")
@login_required
def list_students():
    page = request.args.get("page", 1, type=int)
    search = request.args.get("q", "").strip()

    query = Student.query

    if search:
        like = f"%{search}%"
        query = query.filter(
            or_(
                Student.student_id.ilike(like),
                Student.first_name.ilike(like),
                Student.last_name.ilike(like),
                Student.email.ilike(like),
                Student.department.ilike(like),
            )
        )

    students = query.order_by(Student.created_at.desc()).paginate(page=page, per_page=10, error_out=False)

    return render_template("students/list.html", students=students, search=search)


@students_bp.route("/students/<int:student_id>")
@login_required
def detail_student(student_id):
    student = Student.query.get_or_404(student_id)
    return render_template("students/detail.html", student=student)


@students_bp.route("/students/new", methods=["GET", "POST"])
@login_required
def add_student():
    form = StudentForm()

    if form.validate_on_submit():
        student = Student(
            student_id=form.student_id.data.strip(),
            first_name=form.first_name.data.strip(),
            last_name=form.last_name.data.strip(),
            email=form.email.data.strip() if form.email.data else None,
            phone=form.phone.data.strip() if form.phone.data else None,
            gender=form.gender.data,
            dob=form.dob.data,
            department=form.department.data.strip(),
            semester=form.semester.data,
            address=form.address.data.strip() if form.address.data else None,
        )

        db.session.add(student)

        try:
            db.session.commit()
            flash("Student added successfully.", "success")
            return redirect(url_for("students.list_students"))
        except IntegrityError:
            db.session.rollback()
            flash("Student ID or email already exists.", "danger")

    return render_template("students/form.html", form=form, title="Add Student")


@students_bp.route("/students/<int:student_id>/edit", methods=["GET", "POST"])
@login_required
def edit_student(student_id):
    student = Student.query.get_or_404(student_id)
    form = StudentForm(obj=student)

    if form.validate_on_submit():
        student.student_id = form.student_id.data.strip()
        student.first_name = form.first_name.data.strip()
        student.last_name = form.last_name.data.strip()
        student.email = form.email.data.strip() if form.email.data else None
        student.phone = form.phone.data.strip() if form.phone.data else None
        student.gender = form.gender.data
        student.dob = form.dob.data
        student.department = form.department.data.strip()
        student.semester = form.semester.data
        student.address = form.address.data.strip() if form.address.data else None

        try:
            db.session.commit()
            flash("Student updated successfully.", "success")
            return redirect(url_for("students.detail_student", student_id=student.id))
        except IntegrityError:
            db.session.rollback()
            flash("Student ID or email already exists.", "danger")

    return render_template("students/form.html", form=form, title="Edit Student")


@students_bp.route("/students/<int:student_id>/delete", methods=["POST"])
@login_required
def delete_student(student_id):
    student = Student.query.get_or_404(student_id)
    db.session.delete(student)
    db.session.commit()
    flash("Student deleted successfully.", "info")
    return redirect(url_for("students.list_students"))