import os
from functools import wraps

from flask import Flask, flash, redirect, render_template, request, send_file, session, url_for
from werkzeug.security import check_password_hash, generate_password_hash

from ai_helper import build_suggestions, generate_resume_with_gemini
from database import get_connection, init_db, now
from pdf_generator import build_pdf


app = Flask(__name__)
app.config["SECRET_KEY"] = os.environ.get("SECRET_KEY", "ai-resume-builder-local-secret")


RESUME_FIELDS = [
    "title",
    "template",
    "full_name",
    "email",
    "phone",
    "address",
    "linkedin",
    "portfolio",
    "career_objective",
    "education",
    "experience",
    "projects",
    "skills",
    "certifications",
    "languages",
    "interests",
]


def login_required(view):
    @wraps(view)
    def wrapped_view(*args, **kwargs):
        if "user_id" not in session:
            flash("Please login to continue.", "warning")
            return redirect(url_for("login"))
        return view(*args, **kwargs)

    return wrapped_view


def current_user():
    if "user_id" not in session:
        return None
    with get_connection() as conn:
        return conn.execute("SELECT * FROM users WHERE id = ?", (session["user_id"],)).fetchone()


@app.context_processor
def inject_user():
    return {"current_user": current_user()}


@app.route("/")
def index():
    if "user_id" in session:
        return redirect(url_for("dashboard"))
    return render_template("index.html")


@app.route("/register", methods=["GET", "POST"])
def register():
    if request.method == "POST":
        name = request.form.get("name", "").strip()
        email = request.form.get("email", "").strip().lower()
        password = request.form.get("password", "")
        confirm = request.form.get("confirm_password", "")

        if not name or not email or not password:
            flash("All required fields must be filled.", "danger")
            return render_template("register.html")
        if password != confirm:
            flash("Passwords do not match.", "danger")
            return render_template("register.html")
        if len(password) < 6:
            flash("Password must be at least 6 characters long.", "danger")
            return render_template("register.html")

        try:
            with get_connection() as conn:
                cursor = conn.execute(
                    "INSERT INTO users (name, email, password_hash, created_at) VALUES (?, ?, ?, ?)",
                    (name, email, generate_password_hash(password), now()),
                )
                session["user_id"] = cursor.lastrowid
            flash("Account created successfully.", "success")
            return redirect(url_for("dashboard"))
        except Exception:
            flash("This email is already registered.", "danger")

    return render_template("register.html")


@app.route("/login", methods=["GET", "POST"])
def login():
    if request.method == "POST":
        email = request.form.get("email", "").strip().lower()
        password = request.form.get("password", "")
        with get_connection() as conn:
            user = conn.execute("SELECT * FROM users WHERE email = ?", (email,)).fetchone()
        if user and check_password_hash(user["password_hash"], password):
            session.clear()
            session["user_id"] = user["id"]
            flash("Welcome back.", "success")
            return redirect(url_for("dashboard"))
        flash("Invalid email or password.", "danger")
    return render_template("login.html")


@app.route("/logout")
def logout():
    session.clear()
    flash("You have been logged out.", "info")
    return redirect(url_for("index"))


@app.route("/dashboard")
@login_required
def dashboard():
    with get_connection() as conn:
        resumes = conn.execute(
            "SELECT * FROM resumes WHERE user_id = ? ORDER BY updated_at DESC",
            (session["user_id"],),
        ).fetchall()
    return render_template("dashboard.html", resumes=resumes)


def form_data():
    return {field: request.form.get(field, "").strip() for field in RESUME_FIELDS}


def generate_ai_resume_response(data, mode):
    try:
        generated = generate_resume_with_gemini(data)
        flash("Gemini generated resume content. Review it, then save the resume.", "success")
        return render_template("resume_form.html", resume=generated, mode=mode)
    except RuntimeError as exc:
        flash(str(exc), "danger")
        return render_template("resume_form.html", resume=data, mode=mode)
    except Exception as exc:
        flash(f"Gemini generation failed: {exc}", "danger")
        return render_template("resume_form.html", resume=data, mode=mode)


@app.route("/resume/new", methods=["GET", "POST"])
@login_required
def create_resume():
    if request.method == "POST":
        data = form_data()
        if request.form.get("action") == "generate_ai":
            return generate_ai_resume_response(data, "Create")
        if not data["title"] or not data["full_name"] or not data["email"]:
            flash("Resume title, full name, and email are required.", "danger")
            return render_template("resume_form.html", resume=data, mode="Create")
        columns = ", ".join(["user_id", *RESUME_FIELDS, "created_at", "updated_at"])
        placeholders = ", ".join(["?"] * (len(RESUME_FIELDS) + 3))
        values = [session["user_id"], *[data[field] for field in RESUME_FIELDS], now(), now()]
        with get_connection() as conn:
            cursor = conn.execute(f"INSERT INTO resumes ({columns}) VALUES ({placeholders})", values)
        flash("Resume created successfully.", "success")
        return redirect(url_for("preview_resume", resume_id=cursor.lastrowid))
    return render_template("resume_form.html", resume={"template": "classic"}, mode="Create")


def get_resume_or_404(resume_id):
    with get_connection() as conn:
        resume = conn.execute(
            "SELECT * FROM resumes WHERE id = ? AND user_id = ?",
            (resume_id, session["user_id"]),
        ).fetchone()
    return resume


@app.route("/resume/<int:resume_id>/edit", methods=["GET", "POST"])
@login_required
def edit_resume(resume_id):
    resume = get_resume_or_404(resume_id)
    if not resume:
        flash("Resume not found.", "danger")
        return redirect(url_for("dashboard"))
    if request.method == "POST":
        data = form_data()
        if request.form.get("action") == "generate_ai":
            return generate_ai_resume_response(data, "Edit")
        if not data["title"] or not data["full_name"] or not data["email"]:
            flash("Resume title, full name, and email are required.", "danger")
            return render_template("resume_form.html", resume=data, mode="Edit")
        assignments = ", ".join([f"{field} = ?" for field in RESUME_FIELDS] + ["updated_at = ?"])
        values = [data[field] for field in RESUME_FIELDS] + [now(), resume_id, session["user_id"]]
        with get_connection() as conn:
            conn.execute(f"UPDATE resumes SET {assignments} WHERE id = ? AND user_id = ?", values)
        flash("Resume updated successfully.", "success")
        return redirect(url_for("preview_resume", resume_id=resume_id))
    return render_template("resume_form.html", resume=resume, mode="Edit")


@app.route("/resume/<int:resume_id>")
@login_required
def preview_resume(resume_id):
    resume = get_resume_or_404(resume_id)
    if not resume:
        flash("Resume not found.", "danger")
        return redirect(url_for("dashboard"))
    suggestions = build_suggestions(dict(resume))
    return render_template("preview.html", resume=resume, suggestions=suggestions)


@app.route("/resume/<int:resume_id>/delete", methods=["POST"])
@login_required
def delete_resume(resume_id):
    with get_connection() as conn:
        conn.execute("DELETE FROM resumes WHERE id = ? AND user_id = ?", (resume_id, session["user_id"]))
    flash("Resume deleted.", "info")
    return redirect(url_for("dashboard"))


@app.route("/resume/<int:resume_id>/download")
@login_required
def download_resume(resume_id):
    resume = get_resume_or_404(resume_id)
    if not resume:
        flash("Resume not found.", "danger")
        return redirect(url_for("dashboard"))
    pdf = build_pdf(dict(resume))
    filename = f"{resume['full_name'].replace(' ', '_')}_Resume.pdf"
    return send_file(pdf, mimetype="application/pdf", as_attachment=True, download_name=filename)


if __name__ == "__main__":
    init_db()
    app.run(debug=True)
