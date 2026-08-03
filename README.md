# Job Application Tracker

## Live Demo
https://job-application-tracker-flask.onrender.com

## Overview
The Job Application Tracker is a Flask web application that helps users organize and track job applications, application statuses, follow-up dates, job links, and notes.

Users can add, view, edit, and delete applications. The app also includes search and filtering features, allowing users to search by company or job title and filter applications by status. A dashboard provides a quick overview of the total number of applications and counts by status.

## Project Purpose
I built this project to practice full CRUD functionality, database integration, Flask routing, form handling, template inheritance, and CSS styling in a realistic job-search workflow.

I later rebuilt the data layer to practice production patterns: migrating from SQLite to PostgreSQL, replacing raw SQL with SQLAlchemy models, adding database-level constraints, and deploying with a managed database and environment-based configuration.

## Features
- Add new job applications
- View all saved applications
- Edit existing applications
- Delete applications
- Search by company or job title
- Filter applications by status
- Sort applications by date applied and follow-up date
- Track follow-up dates and notes
- Display follow-up status labels for overdue, due today, upcoming, and missing follow-up dates
- Display status and follow-up badges
- View dashboard statistics
- View dashboard status breakdown chart with counts and percentages
- Responsive layout for smaller screens

## API Endpoints

The application exposes a JSON REST API alongside the HTML interface.

| Method | Endpoint | Description |
|--------|----------|-------------|
| GET | `/api/applications` | List all applications |
| GET | `/api/applications/<id>` | Retrieve a single application |
| POST | `/api/applications` | Create a new application |
| PUT | `/api/applications/<id>` | Update an existing application |
| DELETE | `/api/applications/<id>` | Delete an application |

Validation errors return 400 with a descriptive message. Requests for records
that do not exist return 404.

Example request body for POST and PUT:

    {
      "company": "Amazon",
      "job_title": "Software Development Engineer",
      "location": "Seattle, WA",
      "date_applied": "2026-07-24",
      "status": "Applied",
      "follow_up_date": "2026-08-01",
      "notes": "Referred by a friend"
    }

## Tech Stack
- Python
- Flask
- PostgreSQL
- SQLAlchemy (Flask-SQLAlchemy)
- psycopg2
- Gunicorn
- HTML
- CSS
- Jinja templating
- Git and GitHub
- Deployed on Render
- Rest API (JSON)
- Flask Blueprints
- Flask-Migrate (Alembic)

## Screenshots
### Home Page
![Home Page](screenshots/home.png)

### Add Application
![Add Application](screenshots/add-application.png)

### View Applications
![View Applications](screenshots/view-applications.png)

### Dashboard
![Dashboard](screenshots/dashboard.png)

## Installation
Clone the repository:

```bash
git clone https://github.com/DeviWilk3747/job-application-tracker-flask.git
```

Enter the project directory:

```bash
cd job-application-tracker-flask
```

Create a virtual environment:

```bash
python3 -m venv .venv
```

Activate the virtual environment on macOS or Linux:

```bash
source .venv/bin/activate
```

On Windows PowerShell:

```powershell
.venv\Scripts\Activate.ps1
```

Install the required packages:

```bash
python -m pip install -r requirements.txt
```

Create a PostgreSQL database:

```bash
createdb job_tracker
```

Create the table:

```bash
psql -d job_tracker -f schema.sql
```

Create a `.env` file in the project root:

```text
DATABASE_URL=postgresql://youruser@localhost:5432/job_tracker
SECRET_KEY=your-secret-key
```

Generate a secret key with:

```bash
python -c "import secrets; print(secrets.token_hex(32))"
```

## How to Run Locally
Start the Flask application:

```bash
python run.py
```

Then open the following address in a browser:

```text
http://127.0.0.1:5000
```

## What I Learned
- How Flask routes handle GET and POST requests
- How to build CRUD functionality
- How to use Jinja templates to display dynamic data
- How to validate form inputs on both the client and server
- How to organize templates with base.html
- How to style a web app with CSS
- How to design a PostgreSQL schema with typed columns and constraints
- How to enforce data integrity with NOT NULL and CHECK constraints
- How to aggregate data with SQL GROUP BY instead of repeated queries
- How to use SQLAlchemy models instead of raw SQL queries
- How to manage per-request database connections
- How to keep secrets out of source control with environment variables
- How to deploy a Flask app with a managed PostgreSQL database
- How to build a REST API with JSON request and response bodies
- How to use HTTP status codes correctly (200, 291, 400, 404)
- How to validate incoming data and return meaningful error messages
- How to structure a Flask app with an application facory and blueprints
- How to version database schema changes with migrations

## Future Improvements
- Add user authentication so multiple users can manage their own applications
- Add email or notification reminders for follow-up dates
- Add pagination for larger application lists
- Add application analytics by month and status

## Completed Improvements
- Deployed the app publicly with Render
- Added status badges
- Improved mobile responsiveness
- Added follow-up status labels for overdue, due today, upcoming, and missing follow-up dates
- Added dashboard status breakdown chart showing application counts and percentages 
- Added sorting by date applied and follow-up date
- Added follow-up status badges for overdue, due today, upcoming, and missing follow-up dates
- Improved the search, filter, and sorting controls with a cleaner responsive layout
- Migrated the database from SQLite to PostgreSQL
- Replaced raw SQL queries with SQLAlchemy ORM models
- Added database constraints for valid status values and required fields
- Replaced five per-status count queries with a single GROUP BY aggregation
- Moved configuration and secrets into environment variables
- Restructured the project using an application factory and blueprints
- Added database migrations with Flask-Migrate
- Added a JSON REST API covering all CRUD operations