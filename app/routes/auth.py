from flask import Blueprint, render_template, request, redirect, url_for, flash, session

from app import db
from app.models import User

# Authentication routes: register, login, logout
auth_bp = Blueprint("auth", __name__)

@auth_bp.route("/register", methods=["GET", "POST"])
def register():
    if request.method == "POST":
        email = request.form.get("email", "").strip()
        password = request.form.get("password", "").strip()

        if not email or not password:
            return render_template("register.html", error="Email and password are required.", email=email)
        
        # Checks whether the user's password is a valid imput
        error = None
        if len(password) < 8:
            error = "Password must be at least 8 characters long."
        
        elif not any(char.isupper() for char in password):
            error = "Password must contain at least one uppercase letter."
        
        elif not any(char.islower() for char in password):
            error = "Password must contain at lease one lowercase letter."
        
        elif not any(char.isdigit() for char in password):
            error = "Password must contain at least one number."
        
        if error:
            return render_template("register.html", error=error, email=email)
        
        # Emails are stored lowecase so the same address can't register twice
        # under different capitalization
        email = email.lower()

        # Reject duplicate registrations
        existing_user = User.query.filter_by(email=email).first()
        if existing_user:
            return render_template(
                "register.html",
                error="An account with that email already exists.",
                email=email
            )
        
        # Create the user. set_password hashes it - the plaintext is never stored
        user =  User(email=email)
        user.set_password(password)
        db.session.add(user)
        db.session.commit()

        # Log them in by storing their ID in the signed session cookie
        session["user_id"] = user.id

        flash("Account created successfully.", "success")
        return redirect(url_for("applications.dashboard"))
    
    return render_template("register.html")
        
@auth_bp.route("/login", methods=["GET", "POST"])
def login():
    if request.method == "POST":
        email = request.form.get("email", "").strip()
        password = request.form.get("password", "").strip()

        user = User.query.filter_by(email=email.lower()).first()

        if user is None or not user.check_password(password):
            return render_template("login.html", error="Invalid email or password.", email=email)

        session["user_id"] = user.id
        flash("Logged in successfully.", "success")
        return redirect(url_for("applications.dashboard"))
        
    return render_template("login.html")

@auth_bp.route("/logout")
def logout():
    session.clear()
    flash("Logout successful.", "success")
    return redirect(url_for("auth.login"))