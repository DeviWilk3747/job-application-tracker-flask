import os
import psycopg2
from flask import Flask, g, render_template, request, redirect, url_for, flash
from dotenv import load_dotenv
from datetime import date

load_dotenv() 


# Create Flask application
app = Flask(__name__)

app.config["SECRET_KEY"] = os.environ["SECRET_KEY"]

def get_db():
    """Return this request's database connection, creating it if needed."""
    if "db" not in g:
        g.db = psycopg2.connect(os.environ["DATABASE_URL"])
    return g.db

@app.teardown_appcontext
def close_db(exception):
    """CLose the connection at the end of the request, if one was opened."""
    db = g.pop("db", None)
    if db is not None:
        db.close()

# Home page route
@app.route("/")
def home():
    return render_template("index.html")

@app.route("/add-application", methods=["GET", "POST"])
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

        connection = get_db()
        cursor = connection.cursor()
        cursor.execute(
            """
            INSERT INTO applications
            (company, job_title, location, job_link, date_applied, status, follow_up_date, notes)
            VALUES (%s, %s, %s, %s, %s, %s, %s, %s)
            """,
            (company, job_title, location, job_link, date_applied, status, follow_up_date, notes)
        )

        connection.commit()
        cursor.close()

        flash("Application added successfully!")
        return redirect(url_for("view_applications"))

    return render_template("add_application.html")
    
@app.route("/view-applications")
def view_applications():

    # URL Values

    search = request.args.get("search", "").strip()
    status = request.args.get("status", "").strip()
    sort = request.args.get("sort", "").strip()

    connection = get_db()
    cursor = connection.cursor()
    query = ("SELECT * FROM applications")
    conditions = []
    parameters = []

    if search:
        # Searches and displays applications entered
        conditions.append("(company ILIKE %s OR job_title ILIKE %s)")
        parameters.append(f"%{search}%")
        parameters.append(f"%{search}%")

    if status:
        # Displays applications based on status selected
        conditions.append("status = %s")
        parameters.append(status)

    if conditions:
        query += " WHERE " + " AND ".join(conditions)
    
    if sort == "date_applied_asc":
        query += " ORDER BY date_applied ASC"
    
    elif sort == "date_applied_desc":
        query += " ORDER BY date_applied DESC"

    elif sort == "follow_up_asc":
        query += " ORDER BY follow_up_date ASC NULLS LAST"
    
    elif sort == "follow_up_desc":
        query += " ORDER BY follow_up_date DESC NULLS LAST"

    cursor.execute(query, parameters)

    applications = cursor.fetchall()

    cursor.close()
    today = date.today()

    applications_with_followups = []

    for application in applications:
        follow_up_date = application[7]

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

@app.route("/delete-application/<int:application_id>", methods=["POST"])
def delete_application(application_id):
    connection = get_db()
    cursor = connection.cursor()
    cursor.execute(
        """
        DELETE FROM applications
        WHERE id = %s
        """,
        (application_id,)
    )
    connection.commit()
    cursor.close()

    flash("Application deleted successfully.")
    return redirect(url_for("view_applications"))

@app.route("/edit-application/<int:application_id>", methods=["GET", "POST"])
def edit_application(application_id):
    # Retrieves submitted data
    if request.method == "POST":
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
                application=(application_id, company, job_title, location, job_link, date_applied, status, follow_up_date, notes)
            )
        connection = get_db()
        cursor = connection.cursor()
        cursor.execute(
            """
            UPDATE applications
            SET
                company = %s,
                job_title = %s,
                location = %s,
                job_link = %s,
                date_applied = %s,
                status = %s,
                follow_up_date = %s,
                notes = %s
            WHERE id = %s
            """,
            (company, job_title, location, job_link, date_applied, status, follow_up_date, notes, application_id)
        )

        connection.commit()
        cursor.close()
        flash("Application updated successfully")
        return redirect(url_for("view_applications"))
    
    # A GET request retrieves the current application for the form
    if request.method == "GET":
        connection = get_db()
        cursor = connection.cursor()
        cursor.execute(
            """
            SELECT * FROM applications
            WHERE id = %s
            """,
            (application_id,)
        )

        application = cursor.fetchone()
        cursor.close()

        # Handles an ID that does not exist
        if application is None:
            return "Application not found", 404

    # Send selected application to edit form    
    return render_template("edit_application.html", application=application)

@app.route("/dashboard")
def dashboard():
    # Total number of applications
    connection = get_db()
    cursor = connection.cursor()
    cursor.execute("SELECT COUNT(*) FROM applications")
    total_applications = cursor.fetchone()[0]

    # Get counts per status - one query instead of five
    cursor.execute("SELECT status, COUNT(*) FROM applications GROUP BY status")
    rows = cursor.fetchall()
    counts = dict(rows)

    cursor.close()

    all_statuses = ["Applied", "Interviewing", "Rejected", "Offer", "Saved"]
    status_data = []

    for status in all_statuses:
        if status in counts:
            count = counts[status]
        else:
            count = 0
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

# Run Flask server
if __name__ == "__main__":
    app.run(debug=True)
