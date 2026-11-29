import os
import csv
import io
import json
import secrets
from functools import wraps
from datetime import datetime, timezone

from flask import (
    Flask, render_template, request, redirect, url_for,
    session, flash, jsonify, make_response, send_file
)
from werkzeug.security import check_password_hash, generate_password_hash
from reportlab.lib import colors
from reportlab.lib.pagesizes import A4, landscape
from reportlab.lib.styles import getSampleStyleSheet
from reportlab.lib.units import mm
from reportlab.platypus import SimpleDocTemplate, Paragraph, Spacer, Table, TableStyle

from database import StudentStore


BASE_DIR = os.path.dirname(os.path.abspath(__file__))
app = Flask(__name__)
app.config.update(
    SECRET_KEY=os.environ.get("SECRET_KEY"),
    SESSION_COOKIE_HTTPONLY=True,
    SESSION_COOKIE_SAMESITE="Lax",
    SESSION_COOKIE_SECURE=os.environ.get("COOKIE_SECURE", "false").lower() == "true",
    MAX_CONTENT_LENGTH=2 * 1024 * 1024,
    PERMANENT_SESSION_LIFETIME=1800,
)
if not app.config["SECRET_KEY"]:
    raise RuntimeError("SECRET_KEY is not configured. Set a strong SECRET_KEY environment variable.")

store = StudentStore(os.environ.get("ZODB_FILE", os.path.join(BASE_DIR, "data.fs")))
ADMIN_USERNAME = os.environ.get("ADMIN_USERNAME", "admin")
ADMIN_PASSWORD_HASH = os.environ.get("ADMIN_PASSWORD_HASH", "")


def is_admin():
    return session.get("role") == "admin"


def is_student():
    return session.get("role") == "student"


def admin_required(fn):
    @wraps(fn)
    def wrapper(*args, **kwargs):
        if not is_admin():
            return redirect(url_for("login"))
        return fn(*args, **kwargs)
    return wrapper


def student_required(fn):
    @wraps(fn)
    def wrapper(*args, **kwargs):
        if not is_student():
            return redirect(url_for("student_login"))
        return fn(*args, **kwargs)
    return wrapper


def csrf_token():
    if "_csrf" not in session:
        session["_csrf"] = secrets.token_urlsafe(32)
    return session["_csrf"]


@app.context_processor
def inject_globals():
    return {"csrf_token": csrf_token, "current_year": datetime.now().year}


@app.after_request
def security_headers(response):
    response.headers["X-Content-Type-Options"] = "nosniff"
    response.headers["X-Frame-Options"] = "DENY"
    response.headers["Referrer-Policy"] = "strict-origin-when-cross-origin"
    response.headers["Cache-Control"] = "no-store"
    return response


@app.before_request
def protect_posts():
    if request.method == "POST":
        submitted = request.form.get("_csrf") or request.headers.get("X-CSRF-Token")
        expected = session.get("_csrf")
        if not submitted or not expected or not secrets.compare_digest(submitted, expected):
            return "Invalid or expired form token. Refresh the page.", 400


def dashboard_data():
    students = store.all_students()
    programme_counts = {}
    year_counts = {}
    for student in students:
        programme = (student.get("programme") or "Not specified").strip()
        year = (student.get("year_of_study") or "Not specified").strip()
        programme_counts[programme] = programme_counts.get(programme, 0) + 1
        year_counts[year] = year_counts.get(year, 0) + 1

    recent = sorted(
        students,
        key=lambda item: item.get("created_at", ""),
        reverse=True
    )[:5]
    return {
        "students": students,
        "total": len(students),
        "total_programmes": len(programme_counts),
        "programme_labels": list(programme_counts.keys()),
        "programme_values": list(programme_counts.values()),
        "year_labels": list(year_counts.keys()),
        "year_values": list(year_counts.values()),
        "recent_students": recent,
        "programmes": sorted(programme_counts.keys(), key=str.casefold),
        "years": sorted(
            {str(s.get("year_of_study")).strip() for s in students if s.get("year_of_study")},
            key=lambda x: (not x.isdigit(), int(x) if x.isdigit() else x.casefold())
        ),
    }


@app.get("/")
def home():
    if is_admin():
        return redirect(url_for("index"))
    if is_student():
        return redirect(url_for("student_dashboard"))
    return redirect(url_for("student_login"))


@app.route("/login", methods=["GET", "POST"])
def login():
    if is_student():
        return redirect(url_for("student_dashboard"))
    if is_admin():
        return redirect(url_for("index"))
    if request.method == "POST":
        username = request.form.get("username", "").strip()
        password = request.form.get("password", "")
        if not ADMIN_PASSWORD_HASH:
            flash("Admin password is not configured.", "error")
        elif secrets.compare_digest(username, ADMIN_USERNAME) and check_password_hash(ADMIN_PASSWORD_HASH, password):
            session.clear()
            session.permanent = True
            session["role"] = "admin"
            session["admin"] = True
            session["_csrf"] = secrets.token_urlsafe(32)
            return redirect(url_for("index"))
        else:
            flash("Incorrect username or password.", "error")
    return render_template("login.html")


@app.get("/admin")
@admin_required
def index():
    return render_template("index.html", **dashboard_data())


@app.post("/logout")
@admin_required
def logout():
    session.clear()
    return redirect(url_for("login"))


@app.route("/student/register", methods=["GET", "POST"])
def student_register():
    if is_student():
        return redirect(url_for("student_dashboard"))
    if is_admin():
        return redirect(url_for("index"))
    if request.method == "POST":
        student_no = request.form.get("student_no", "").strip()
        email = request.form.get("email", "").strip().lower()
        password = request.form.get("password", "")
        confirm_password = request.form.get("confirm_password", "")
        if not student_no or not email or not password:
            flash("All fields are required.", "error")
        elif len(password) < 12:
            flash("Password must contain at least 12 characters.", "error")
        elif password != confirm_password:
            flash("Passwords do not match.", "error")
        elif len(email) > 120 or "@" not in email:
            flash("Enter a valid email address.", "error")
        else:
            try:
                store.register_student_account(student_no, email, generate_password_hash(password))
                flash("Registration successful. You can now log in.", "success")
                return redirect(url_for("student_login"))
            except ValueError as exc:
                flash(str(exc), "error")
    return render_template("student_register.html")


@app.route("/student/login", methods=["GET", "POST"])
def student_login():
    if is_student():
        return redirect(url_for("student_dashboard"))
    if is_admin():
        return redirect(url_for("index"))
    if request.method == "POST":
        login_value = request.form.get("login_value", "").strip()
        password = request.form.get("password", "")
        account = store.get_user_by_login(login_value)
        if account and check_password_hash(account["password_hash"], password):
            session.clear()
            session.permanent = True
            session["role"] = "student"
            session["student_no"] = account["student_no"]
            session["_csrf"] = secrets.token_urlsafe(32)
            return redirect(url_for("student_dashboard"))
        flash("Incorrect Student Number, email or password.", "error")
    return render_template("student_login.html")


@app.get("/student/dashboard")
@student_required
def student_dashboard():
    student = store.get_student_by_number(session.get("student_no", ""))
    if not student:
        session.clear()
        flash("Student record was not found. Contact the administrator.", "error")
        return redirect(url_for("student_login"))
    return render_template("student_dashboard.html", student=student)


@app.post("/student/logout")
@student_required
def student_logout():
    session.clear()
    return redirect(url_for("student_login"))


def validate_student(form):
    data = {
        key: form.get(key, "").strip()
        for key in ("student_no", "full_name", "email", "phone", "programme", "year_of_study")
    }
    if any(not data[key] for key in ("student_no", "full_name", "programme")):
        return None, "Student number, full name and programme are required."
    if len(data["student_no"]) > 30 or len(data["full_name"]) > 100 or len(data["programme"]) > 100:
        return None, "One or more fields are too long."
    if data["email"] and ("@" not in data["email"] or len(data["email"]) > 120):
        return None, "Enter a valid email address."
    if data["year_of_study"] and data["year_of_study"] not in {"1", "2", "3", "4", "5", "6"}:
        return None, "Year of study must be between 1 and 6."
    return data, None


@app.route("/students/new", methods=["GET", "POST"])
@admin_required
def new_student():
    if request.method == "POST":
        data, error = validate_student(request.form)
        if error:
            flash(error, "error")
        else:
            try:
                store.add_student(data)
                flash("Student added successfully.", "success")
                return redirect(url_for("index"))
            except ValueError as exc:
                flash(str(exc), "error")
    return render_template("student_form.html", student=None, page_title="Add student")


@app.route("/students/<student_id>/edit", methods=["GET", "POST"])
@admin_required
def edit_student(student_id):
    student = store.get_student(student_id)
    if not student:
        return "Student not found", 404
    if request.method == "POST":
        data, error = validate_student(request.form)
        if error:
            flash(error, "error")
        else:
            try:
                store.update_student(student_id, data)
                flash("Student details updated.", "success")
                return redirect(url_for("index"))
            except ValueError as exc:
                flash(str(exc), "error")
    return render_template("student_form.html", student=student, page_title="Edit student")


@app.post("/students/<student_id>/delete")
@admin_required
def delete_student(student_id):
    store.delete_student(student_id)
    flash("Student record deleted.", "success")
    return redirect(url_for("index"))


@app.get("/api/students")
@admin_required
def api_students():
    return jsonify(store.all_students())


@app.get("/health")
def health():
    return jsonify({"status": "ok", "service": "Student Mobile Database"})


@app.get("/students/export.csv")
@admin_required
def export_csv():
    output = io.StringIO()
    fields = ["student_no", "full_name", "email", "phone", "programme", "year_of_study"]
    writer = csv.DictWriter(output, fieldnames=fields)
    writer.writeheader()
    for student in store.all_students():
        writer.writerow({key: student.get(key, "") for key in fields})
    response = make_response("\\ufeff" + output.getvalue())
    response.headers["Content-Type"] = "text/csv; charset=utf-8"
    response.headers["Content-Disposition"] = "attachment; filename=students.csv"
    return response


@app.get("/admin/reports/students.pdf")
@admin_required
def students_pdf_report():
    programme_filter = request.args.get("programme", "").strip()
    year_filter = request.args.get("year", "").strip()
    students = store.all_students()
    if programme_filter:
        students = [s for s in students if (s.get("programme") or "").casefold() == programme_filter.casefold()]
    if year_filter:
        students = [s for s in students if str(s.get("year_of_study") or "") == year_filter]

    buffer = io.BytesIO()
    doc = SimpleDocTemplate(
        buffer, pagesize=landscape(A4),
        rightMargin=12 * mm, leftMargin=12 * mm,
        topMargin=14 * mm, bottomMargin=14 * mm
    )
    styles = getSampleStyleSheet()
    story = [
        Paragraph("STUDENT DATABASE REPORT", styles["Title"]),
        Spacer(1, 5 * mm),
        Paragraph("Generated: " + datetime.now().strftime("%d %B %Y, %H:%M"), styles["Normal"]),
        Paragraph("Programme filter: " + (programme_filter or "All programmes"), styles["Normal"]),
        Paragraph("Year filter: " + (year_filter or "All years"), styles["Normal"]),
        Paragraph("Total records: " + str(len(students)), styles["Normal"]),
        Spacer(1, 5 * mm),
    ]
    rows = [["No.", "Student Number", "Full Name", "Email", "Phone", "Programme", "Year"]]
    for index, student in enumerate(students, start=1):
        rows.append([
            str(index),
            student.get("student_no", ""),
            student.get("full_name", ""),
            student.get("email", ""),
            student.get("phone", ""),
            student.get("programme", ""),
            student.get("year_of_study", ""),
        ])
    table = Table(rows, repeatRows=1, colWidths=[12*mm, 30*mm, 45*mm, 48*mm, 28*mm, 48*mm, 15*mm])
    table.setStyle(TableStyle([
        ("BACKGROUND", (0, 0), (-1, 0), colors.HexColor("#17365D")),
        ("TEXTCOLOR", (0, 0), (-1, 0), colors.white),
        ("FONTNAME", (0, 0), (-1, 0), "Helvetica-Bold"),
        ("FONTSIZE", (0, 0), (-1, -1), 7),
        ("GRID", (0, 0), (-1, -1), 0.35, colors.HexColor("#B8C4D6")),
        ("ROWBACKGROUNDS", (0, 1), (-1, -1), [colors.white, colors.HexColor("#EEF3F8")]),
        ("VALIGN", (0, 0), (-1, -1), "MIDDLE"),
        ("LEFTPADDING", (0, 0), (-1, -1), 4),
        ("RIGHTPADDING", (0, 0), (-1, -1), 4),
        ("TOPPADDING", (0, 0), (-1, -1), 5),
        ("BOTTOMPADDING", (0, 0), (-1, -1), 5),
    ]))
    story.append(table)
    doc.build(story)
    buffer.seek(0)
    return send_file(
        buffer, mimetype="application/pdf", as_attachment=True,
        download_name="student_report.pdf"
    )


if __name__ == "__main__":
    app.run(host="0.0.0.0", port=int(os.environ.get("PORT", 5000)), debug=False)
