import os
import secrets
from flask import Flask, render_template, request, redirect, url_for, session, abort, flash
from werkzeug.security import generate_password_hash, check_password_hash
import mysql.connector
from routes.cancellation import setup_cancellation, csrf_token, require_csrf
from routes.gym_search import setup_gym_search

# templates/ and static/ live one level up from backend/
PROJECT_ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))

app = Flask(
    __name__,
    template_folder=os.path.join(PROJECT_ROOT, "templates"),
    static_folder=os.path.join(PROJECT_ROOT, "static"),
)
app.secret_key = os.environ.get("SECRET_KEY") or secrets.token_hex(32)
app.config.update(SESSION_COOKIE_HTTPONLY=True, SESSION_COOKIE_SAMESITE="Lax")

# Membership plans a member can pick
PLANS = {
    "Basic": "Gym floor and cardio machines",
    "Standard": "Basic plus group classes",
    "Premium": "Standard plus pool, sauna and personal training",
}

# Helper function to connect to your local MySQL database
def get_db_connection():
    return mysql.connector.connect(
        host=os.environ.get("MYSQL_HOST", "localhost"),
        user=os.environ.get("MYSQL_USER", "root"),
        password=os.environ.get("MYSQL_PASSWORD", "password123"),
        database=os.environ.get("MYSQL_DATABASE", "gym_portal_db")
    )

# 1. Route to render your main login/landing page
@app.route('/')
def home():
    if "user_id" in session:
        return redirect(url_for('homepage_view'))
    return render_template('dashboard.html')

# 2. Route to handle login validation against MySQL
@app.route('/login', methods=['POST'])
def handle_login():
    username = request.form.get('userName')
    password = request.form.get('passWord')

    try:
        conn = get_db_connection()
        cursor = conn.cursor(dictionary=True)

        query = "SELECT * FROM users WHERE email = %s"
        cursor.execute(query, (username,))
        user = cursor.fetchone()

        cursor.close()
        conn.close()

        # Verify credentials
        if user and check_password_hash(user['password_hash'], password):
            session.clear()
            session["user_id"] = user["id"]
            session["user_email"] = user["email"]
            # REDIRECT to a dedicated URL route instead of rendering raw HTML on /login
            return redirect(url_for('homepage_view'))
        else:
            flash("Wrong email or password. Please try again.")
            return redirect(url_for('home'))

    except mysql.connector.Error as err:
        return f"Database error: {err}", 500

# 3. Dedicated Route so the URL cleanly displays /homepage
@app.route('/homepage')
def homepage_view():
    if "user_id" not in session:
        return redirect(url_for("home"))
    with get_db_connection() as connection, connection.cursor(dictionary=True) as cursor:
        cursor.execute(
            "SELECT m.id, m.plan, m.status, m.start_date, m.cancelled_at, g.gym_name, g.city "
            "FROM memberships m LEFT JOIN gyms g ON g.id = m.gym_id "
            "WHERE m.user_id = %s ORDER BY m.id DESC", (session["user_id"],)
        )
        memberships = cursor.fetchall()
    return render_template("HomePage.html", user_email=session["user_email"],
                           memberships=memberships, csrf_token=csrf_token())

@app.post("/logout")
def logout():
    if "user_id" not in session:
        abort(401)
    require_csrf()
    session.clear()
    return redirect(url_for("home"))

@app.route('/register', methods=['GET'])
def register_page():
    return render_template('RegistrationPage.html', plans=PLANS)

@app.route('/register', methods=['POST'])
def handle_register():
    first_name = request.form.get('firstName')
    last_name = request.form.get('lastName')
    email = request.form.get('email')
    phone = request.form.get('phone')
    address = request.form.get('address')
    state = request.form.get('state')
    zip_code = request.form.get('zipCode')
    password = request.form.get('password')
    plan = request.form.get('plan')
    if plan not in PLANS:
        plan = "Basic"
    if len(password or "") < 8:
        flash("Your password needs at least 8 characters.")
        return redirect(url_for('register_page'))

    try:
        conn = get_db_connection()
        cursor = conn.cursor()

        # Make sure the email is not already used
        cursor.execute("SELECT id FROM users WHERE email = %s", (email,))
        if cursor.fetchone():
            cursor.close()
            conn.close()
            flash("An account with that email already exists. Please log in.")
            return redirect(url_for('register_page'))

        query = """
            INSERT INTO users (first_name, last_name, email, phone, address, state, zip_code, plan, password_hash)
            VALUES (%s, %s, %s, %s, %s, %s, %s, %s, %s)
        """
        cursor.execute(query, (first_name, last_name, email, phone, address, state, zip_code, plan,
                               generate_password_hash(password)))
        conn.commit()
        cursor.close()
        conn.close()
    except mysql.connector.Error as err:
        return f"Database error: {err}", 500

    flash("Account created! You can log in now.")
    return redirect(url_for('home'))

def find_active_membership(cursor, user_id):
    cursor.execute(
        "SELECT m.id, g.gym_name FROM memberships m LEFT JOIN gyms g ON g.id = m.gym_id "
        "WHERE m.user_id = %s AND UPPER(m.status) = 'ACTIVE' ORDER BY m.id DESC LIMIT 1",
        (user_id,)
    )
    return cursor.fetchone()

# 4. Join a gym: creates an ACTIVE membership. One active membership at a time,
#    so a member has to cancel before switching gyms.
@app.post('/gyms/<int:gym_id>/join')
def join_gym(gym_id):
    if "user_id" not in session:
        return redirect(url_for("home"))
    require_csrf()
    with get_db_connection() as connection, connection.cursor(dictionary=True) as cursor:
        cursor.execute("SELECT id, gym_name FROM gyms WHERE id = %s", (gym_id,))
        gym = cursor.fetchone()
        if gym is None:
            abort(404)
        active = find_active_membership(cursor, session["user_id"])
        if active:
            flash(f"You already have an active membership (#{active['id']}). "
                  "Cancel it before joining another gym.")
            return redirect(url_for("gym_search"), code=303)
        cursor.execute("SELECT plan FROM users WHERE id = %s", (session["user_id"],))
        plan = cursor.fetchone()["plan"] or "Basic"
        cursor.execute(
            "INSERT INTO memberships (user_id, gym_id, plan, status, start_date) "
            "VALUES (%s, %s, %s, 'ACTIVE', CURRENT_DATE)", (session["user_id"], gym_id, plan)
        )
        connection.commit()
    flash(f"You joined {gym['gym_name']}. Your membership is now active.")
    return redirect(url_for("homepage_view"), code=303)

# 5. Account page: shows the member's details, plan and password form
@app.route('/account')
def account_info():
    if "user_id" not in session:
        return redirect(url_for("home"))
    with get_db_connection() as connection, connection.cursor(dictionary=True) as cursor:
        cursor.execute(
            "SELECT first_name, last_name, email, phone, address, state, zip_code, plan "
            "FROM users WHERE id = %s", (session["user_id"],)
        )
        user = cursor.fetchone()
    return render_template("account.html", user=user, plans=PLANS, csrf_token=csrf_token())

# 6. Change plan (used the next time the member joins a gym)
@app.post('/account/plan')
def change_plan():
    if "user_id" not in session:
        return redirect(url_for("home"))
    require_csrf()
    plan = request.form.get("plan")
    if plan not in PLANS:
        abort(400)
    with get_db_connection() as connection, connection.cursor() as cursor:
        cursor.execute("UPDATE users SET plan = %s WHERE id = %s", (plan, session["user_id"]))
        cursor.execute(
            "UPDATE memberships SET plan = %s WHERE user_id = %s AND UPPER(status) = 'ACTIVE'",
            (plan, session["user_id"])
        )
        connection.commit()
    flash(f"Your plan is now {plan}.")
    return redirect(url_for("account_info"), code=303)

# 7. Change password
@app.post('/account/password')
def change_password():
    if "user_id" not in session:
        return redirect(url_for("home"))
    require_csrf()
    current = request.form.get("current_password", "")
    new = request.form.get("new_password", "")
    confirm = request.form.get("confirm_password", "")
    with get_db_connection() as connection, connection.cursor(dictionary=True) as cursor:
        cursor.execute("SELECT password_hash FROM users WHERE id = %s", (session["user_id"],))
        user = cursor.fetchone()
        if not check_password_hash(user["password_hash"], current):
            flash("Your current password is wrong.")
        elif len(new) < 8:
            flash("Your new password needs at least 8 characters.")
        elif new != confirm:
            flash("The new passwords don't match.")
        else:
            cursor.execute("UPDATE users SET password_hash = %s WHERE id = %s",
                           (generate_password_hash(new), session["user_id"]))
            connection.commit()
            flash("Your password was changed.")
    return redirect(url_for("account_info"), code=303)

setup_cancellation(app, lambda: get_db_connection())

setup_gym_search(app, get_db_connection, find_active_membership, csrf_token)

if __name__ == '__main__':
    app.run(debug=True)
