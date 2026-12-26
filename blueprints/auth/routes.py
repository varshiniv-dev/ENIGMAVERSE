from flask import Blueprint, flash, redirect, render_template, request, session, url_for
from database import get_db
from services.auth_service import (
    authenticate_user,
    log_activity,
    register_user,
    validate_registration,
)

auth_bp = Blueprint("auth", __name__, url_prefix="/auth")


@auth_bp.route("/register", methods=["GET", "POST"])
def register():
    if "user_id" in session:
        return redirect(url_for("main.dashboard"))

    if request.method == "POST":
        full_name = request.form.get("full_name", "")
        username = request.form.get("username", "")
        email = request.form.get("email", "")
        password = request.form.get("password", "")
        confirm_password = request.form.get("confirm_password", "")

        errors = validate_registration(
            full_name, username, email, password, confirm_password)
        if errors:
            for err in errors:
                flash(err, "danger")
            return render_template(
                "auth/register.html",
                form_data={"full_name": full_name,
                           "username": username, "email": email},
            ), 400

        db = get_db()
        ok, result = register_user(
            db, full_name, username, email, password, role="player")
        if not ok:
            flash(str(result), "danger")
            return render_template(
                "auth/register.html",
                form_data={"full_name": full_name,
                           "username": username, "email": email},
            ), 400

        flash("Investigator credentials issued. Please sign in to enter Headquarters.", "success")
        return redirect(url_for("auth.login"))

    return render_template("auth/register.html", form_data={})


@auth_bp.route("/login", methods=["GET", "POST"])
def login():
    if "user_id" in session:
        return redirect(
            url_for("admin.overview") if session.get(
                "role") == "admin" else url_for("main.dashboard")
        )

    if request.method == "POST":
        identifier = request.form.get("identifier", "")
        password = request.form.get("password", "")
        remember = request.form.get("remember") == "on"

        db = get_db()
        user, error = authenticate_user(
            db, identifier, password, client_ip=request.remote_addr or "")
        if error:
            flash(error, "danger")
            return render_template("auth/login.html", identifier=identifier), 401

        session.clear()
        session["user_id"] = user["user_id"]
        session["username"] = user["username"]
        session["role"] = user["role"]
        session.permanent = remember

        flash(
            f"Welcome back, Agent {user['username']}. Clearance verified.", "success")
        if user["role"] == "admin":
            return redirect(url_for("admin.overview"))
        return redirect(url_for("play.choose"))

    return render_template("auth/login.html", identifier="")


@auth_bp.route("/logout", methods=["POST", "GET"])
def logout():
    user_id = session.get("user_id")
    if user_id:
        db = get_db()
        log_activity(db, user_id, "Signed out of Headquarters")
        db.commit()
    session.clear()
    flash("Session terminated. Encrypted channel closed.", "info")
    return redirect(url_for("main.landing"))
