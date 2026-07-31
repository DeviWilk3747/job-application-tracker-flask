from app import db


class Application(db.Model):
    """A single job application record."""

    # Without this, SQLAlchemy would derive the table name from the class name
    # and look for "application" (singular), which doesn't exist
    __tablename__ = "applications"

    id = db.Column(db.Integer, primary_key=True)
    company = db.Column(db.String(200), nullable=False)
    job_title = db.Column(db.String(200), nullable=False)
    location = db.Column(db.String(200))
    job_link = db.Column(db.String(200))

    # The date the user says they applied — user-supplied and editable
    date_applied = db.Column(db.Date, nullable=False)

    status = db.Column(db.Text, nullable=False)
    follow_up_date = db.Column(db.Date)
    notes = db.Column(db.Text)

    # When the row was actually inserted. Set by the database rather than by
    # Python so it's correct even for rows created outside the app
    created_at = db.Column(db.DateTime, server_default=db.func.now())

    # Constraints that reference a column by name are table-level, so they go
    # here rather than as an argument to db.Column. The trailing comma is
    # required — this has to be a tuple
    __table_args__ = (
        db.CheckConstraint(
            "status IN ('Applied', 'Interviewing', 'Rejected', 'Offer', 'Saved')",
            name="applications_status_check"
        ),
    )