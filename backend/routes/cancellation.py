import secrets
from flask import Blueprint, abort, redirect, render_template, request, session, url_for

CANCEL_REASONS = ["Too expensive", "Moving away", "Not using it", "Found another gym", "Other"]


def csrf_token():
    if "cancellation_csrf" not in session:
        session["cancellation_csrf"] = secrets.token_urlsafe(32)
    return session["cancellation_csrf"]


def require_csrf():
    supplied = request.form.get("csrf_token", "").encode("utf-8")
    expected = session.get("cancellation_csrf", "").encode("utf-8")
    if not expected or not secrets.compare_digest(supplied, expected):
        abort(400, "Invalid confirmation. Reload the page and try again.")


def setup_cancellation(app, get_db_connection):
    pages = Blueprint("cancellation", __name__)

    def get_membership(cursor, membership_id, member_id):
        cursor.execute(
            "SELECT id, plan, status, start_date, cancelled_at, cancel_reason FROM memberships "
            "WHERE id = %s AND user_id = %s",
            (membership_id, member_id),
        )
        membership = cursor.fetchone()
        if membership is None:
            abort(404)
        return membership

    @pages.before_request
    def require_login():
        if "user_id" not in session:
            return redirect(url_for("home"))

    @pages.after_request
    def no_cache(response):
        response.headers["Cache-Control"] = "no-store"
        return response

    @pages.route("/memberships/<int:membership_id>/cancel", methods=["GET", "POST"])
    def review(membership_id):
        member_id = session["user_id"]
        with get_db_connection() as connection, connection.cursor(dictionary=True) as cursor:
            membership = get_membership(cursor, membership_id, member_id)
            status = (membership["status"] or "").upper()
            if request.method == "POST":
                require_csrf()
                if request.form.get("confirm") != "yes":
                    abort(400, "Confirm cancellation to continue.")
                reason = request.form.get("reason")
                if reason not in CANCEL_REASONS:
                    abort(400, "Pick a reason for cancelling.")
                if status not in {"ACTIVE", "CANCELLED"}:
                    abort(409, "Only active memberships can be cancelled.")
                cursor.execute(
                    "UPDATE memberships SET status = 'CANCELLED', cancelled_at = UTC_TIMESTAMP(), cancel_reason = %s "
                    "WHERE id = %s AND user_id = %s AND UPPER(status) = 'ACTIVE'",
                    (reason, membership_id, member_id),
                )
                connection.commit()
                return redirect(url_for(".success", membership_id=membership_id), code=303)
            if status == "CANCELLED":
                return redirect(url_for(".success", membership_id=membership_id))
            if status != "ACTIVE":
                abort(409, "Only active memberships can be cancelled.")
        return render_template("cancel.html", membership=membership, reasons=CANCEL_REASONS,
                               csrf_token=csrf_token())

    @pages.get("/memberships/<int:membership_id>/cancel/success")
    def success(membership_id):
        with get_db_connection() as connection, connection.cursor(dictionary=True) as cursor:
            membership = get_membership(cursor, membership_id, session["user_id"])
        if (membership["status"] or "").upper() != "CANCELLED":
            abort(409, "This membership has not been cancelled.")
        return render_template("cancel-success.html", membership=membership, csrf_token=csrf_token())

    app.register_blueprint(pages)
