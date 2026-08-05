from datetime import date

from flask import Blueprint, render_template, request, redirect, url_for, flash, session

from app import db
from app.models import Application

from app.auth_helpers import login_required

# Routes for managin job applications. The name "applications" is the prefix
# url_for() uses, e.g. url_for("applications.view_applications")

applications_bp = Blueprint("applications", __name__)

# Home page route
@applications_bp.route("/")
def home():
    return render_template("index.html")

@applications_bp.route("/add-application", methods=["GET", "POST"])
@login_required
def add_application():
    if request.method == "POST":

        # Retrieve submitted form data
        company = request.form.get("company", "").strip()
        job_title = request.form.get("job_title", "").strip()
        location = request.form.get("location", "").strip() or None
        job_link = request.form.get("job_link", "").strip() or None
        date_applied = request.form.get("date_applied", "").strip()
        status = request.form.get("status", "").strip()
        follow_up_date = request.form.get("follow_up_date", "").strip() or None
        notes = request.form.get("notes", "").strip() or None

        if not company or not job_title or not date_applied or not status:
            return render_template(
                "add_application.html",
                error="All fields required."
            )

        
        new_application = Application(
            company=company,
            job_title=job_title,
            location=location,
            job_link=job_link,
            date_applied=date_applied,
            status=status,
            follow_up_date=follow_up_date,
            notes=notes,
            user_id=session["user_id"]
        )

        db.session.add(new_application)
        db.session.commit()

        flash("Application added successfully!", "success")
        return redirect(url_for("applications.view_applications"))

    return render_template("add_application.html")
    
@applications_bp.route("/view-applications")
@login_required
def view_applications():

    # URL Values

    search = request.args.get("search", "").strip()
    status = request.args.get("status", "").strip()
    sort = request.args.get("sort", "").strip()
    query = Application.query.filter_by(user_id=session["user_id"])

    if search:
        # Searches and displays applications entered
        query = query.filter(
            db.or_(
                Application.company.ilike(f"%{search}%"),
                Application.job_title.ilike(f"%{search}%")
            )
        )

    if status:
        # Displays applications based on status selected
        query = query.filter_by(status=status)
    
    if sort == "date_applied_asc":
        query = query.order_by(Application.date_applied.asc())
    
    elif sort == "date_applied_desc":
        query = query.order_by(Application.date_applied.desc())

    elif sort == "follow_up_asc":
        query = query.order_by(Application.follow_up_date.asc().nullslast())
    
    elif sort == "follow_up_desc":
        query = query.order_by(Application.follow_up_date.desc().nullslast())

    applications = query.all()
    today = date.today()

    applications_with_followups = []

    for application in applications:
        follow_up_date = application.follow_up_date

        if not follow_up_date:
            follow_up_status = "No follow-up date"
        elif follow_up_date < today:
            follow_up_status = "Overdue"
        elif follow_up_date == today:
            follow_up_status = "Due today"
        else:
            follow_up_status = "Upcoming"
        
        applications_with_followups.append((application, follow_up_status))


    return render_template("view_applications.html", applications=applications_with_followups, search=search, status=status, sort=sort)

@applications_bp.route("/delete-application/<int:application_id>", methods=["POST"])
@login_required
def delete_application(application_id):
    application = Application.query.filter_by(
            id=application_id,
            user_id=session["user_id"]
        ).first()
    db.session.delete(application)
    db.session.commit()

    flash("Application deleted successfully.", "success")
    return redirect(url_for("applications.view_applications"))

@applications_bp.route("/edit-application/<int:application_id>", methods=["GET", "POST"])
@login_required
def edit_application(application_id):

    if request.method == "POST":
        # Read submitted form data
        company = request.form.get("company", "").strip()
        job_title = request.form.get("job_title", "").strip()
        location = request.form.get("location", "").strip() or None
        job_link = request.form.get("job_link", "").strip() or None
        date_applied = request.form.get("date_applied", "").strip() or None
        status = request.form.get("status", "").strip()
        follow_up_date = request.form.get("follow_up_date", "").strip() or None
        notes = request.form.get("notes", "").strip() or None

        # Stops if any required field is empty
        if not company or not job_title or not date_applied or not status:
            return render_template(
                "edit_application.html",
                error="Company, job title, date applied, and status are required.",
                application=Application(
                    id=application_id,
                    company=company,
                    job_title=job_title,
                    location=location,
                    job_link=job_link,
                    date_applied=date_applied,
                    status=status,
                    follow_up_date=follow_up_date,
                    notes=notes
                )
            )

        # Update the existing record
        application = Application.query.filter_by(
            id=application_id,
            user_id=session["user_id"]
        ).first()

        if application is None:
            return "Application not found", 404

        application.company = company
        application.job_title = job_title
        application.location = location
        application.job_link = job_link
        application.date_applied = date_applied
        application.status = status
        application.follow_up_date = follow_up_date
        application.notes = notes

        db.session.commit()
        flash("Application updated successfully", "success")
        return redirect(url_for("applications.view_applications"))

    # GET request: load the record so the form can display it
    application = Application.query.filter_by(
            id=application_id,
            user_id=session["user_id"]
        ).first()

    if application is None:
        return "Application not found", 404

    return render_template("edit_application.html", application=application)

@applications_bp.route("/dashboard")
@login_required
def dashboard():
    # Total number of applications
    total_applications = Application.query.filter_by(user_id=session["user_id"]).count()

    rows = (
        db.session.query(Application.status, db.func.count(Application.id))
        .filter_by(user_id=session["user_id"])
        .group_by(Application.status)
        .all()
    )
    counts = dict(rows)

    all_statuses = ["Applied", "Interviewing", "Rejected", "Offer", "Saved"]
    status_data = []

    for status in all_statuses:
        count = counts.get(status, 0)
        status_data.append({"name": status, "count": count})
        
    for status in status_data:
        if total_applications > 0:
            status["percentage"] = round(status["count"] / total_applications * 100, 1)
        else:
            status["percentage"] = 0

    return render_template(
        "dashboard.html",
        total_applications=total_applications,
        status_data=status_data
    )