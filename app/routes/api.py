from flask import Blueprint, jsonify, request, session
from datetime import date

from app import db
from app.models import Application
from app.auth_helpers import api_login_required

# JSON endpoints. url_prefix means every route here automatically starts with 
# /api, so @api_bp.route("/applications") becomes /api/applications
api_bp = Blueprint("api", __name__, url_prefix="/api")

VALID_STATUSES = ["Applied", "Interviewing", "Rejected", "Offer", "Saved"]

def application_to_dict(application):
    """Convert an Application object into a JSON-serializable dictionary."""
    return {
        "id": application.id,
        "company": application.company,
        "job_title": application.job_title,
        "location": application.location,
        "job_link": application.job_link,
        "date_applied": application.date_applied.isoformat(),
        "status": application.status,
        "follow_up_date": application.follow_up_date.isoformat() if application.follow_up_date else None,
        "notes": application.notes,
        "created_at": application.created_at.isoformat()
    }

@api_bp.route("/applications", methods=["GET"])
@api_login_required
def list_applications():
    """Return every application as a JSON array."""
    applications = Application.query.filter_by(user_id=session["user_id"]).all()
    return jsonify([application_to_dict(a) for a in applications])

@api_bp.route("/applications/<int:application_id>", methods=["GET"])
@api_login_required
def get_application(application_id):
    """Return one applicaition by ID."""
    application = Application.query.filter_by(
            id=application_id,
            user_id=session["user_id"]
        ).first()

    if application is None:
        return jsonify({"error": "Application not found"}), 404

    return jsonify(application_to_dict(application))

@api_bp.route("/applications", methods=["POST"])
@api_login_required
def create_application():
    """Create a new application from a JSON request body."""
    data = request.get_json()

    if data is None:
        return jsonify({"error": "Request body must be JSON"}), 400

    # Fields the database requires
    required = ["company", "job_title", "date_applied", "status"]
    missing = [field for field in required if not data.get(field)]
    if missing:
        return jsonify({"error": f"Missing required fields: {', '.join(missing)}"}), 400
    
    if data["status"] not in VALID_STATUSES:
        return jsonify({"error": f"status must be one of: {', '.join(VALID_STATUSES)}"}), 400

    try:
        date_applied = date.fromisoformat(data["date_applied"])
    except ValueError:
        return jsonify({"error": "date_applied must be in YYYY-MM-DD format"}), 400

    follow_up_date = None
    if data.get("follow_up_date"):
        try:
            follow_up_date = date.fromisoformat(data["follow_up_date"])
        except ValueError:
            return jsonify({"error": "follow_up_date must be in YYYY-MM-DD format"}), 400

    application = Application(
        company=data["company"],
        job_title=data["job_title"],
        location=data.get("location"),
        job_link=data.get("job_link"),
        date_applied=date_applied,
        status=data["status"],
        follow_up_date=follow_up_date,
        notes=data.get("notes"),
        user_id=session["user_id"]
    )

    db.session.add(application)
    db.session.commit()

    return jsonify(application_to_dict(application)), 201

@api_bp.route("/applications/<int:application_id>", methods=["DELETE"])
@api_login_required
def api_delete_application(application_id):
    """Delete an application by ID."""
    application = Application.query.filter_by(
            id=application_id,
            user_id=session["user_id"]
        ).first()

    if application is None:
        return jsonify({"error": "Application not found."}), 404

    db.session.delete(application)
    db.session.commit()

    return "", 204

@api_bp.route("/applications/<int:application_id>", methods=["PUT"])
@api_login_required
def update_application(application_id):
    application = Application.query.filter_by(
            id=application_id,
            user_id=session["user_id"]
        ).first()

    if application is None:
        return jsonify({"error": "Application not found."}), 404

    data = request.get_json()

    if data is None:
        return jsonify({"error": "Request body must be in JSON."}), 400

    required = ["company", "job_title", "date_applied", "status"]
    missing = [field for field in required if not data.get(field)]
    if missing:
        return jsonify({"error": f"missing required fields: {', '.join(missing)}"}), 400
    if data["status"] not in VALID_STATUSES:
        return jsonify({"error": f"status must be one of {', '.join(VALID_STATUSES)}"}), 400

    

    try:
        date_applied = date.fromisoformat(data["date_applied"])
    except ValueError:
        return jsonify({"error": "date_applied must be in YYYY-MM-DD format"}), 400

    follow_up_date = None
    if data.get("follow_up_date"):
        try:
            follow_up_date = date.fromisoformat(data["follow_up_date"])
        except ValueError:
            return jsonify({"error": "follow_up_date must be in YYYY-MM-DD format"}), 400

    application.company = data["company"]
    application.job_title = data["job_title"]
    application.location = data.get("location")
    application.job_link = data.get("job_link")
    application.date_applied = date_applied
    application.status = data["status"]
    application.follow_up_date = follow_up_date
    application.notes = data.get("notes")

    db.session.commit()
    return jsonify(application_to_dict(application)), 200