"""
MyPortal automated tests.

Runs every use case against the real MySQL database through Flask's test client.
Test accounts use @myportal.test emails and are deleted when the tests finish.

How to run (from the project folder, after loading the 3 SQL files):
    pip install pytest
    $env:MYSQL_PASSWORD="your password"      (PowerShell)
    py -m pytest tests -v
"""
import os
import re
import sys
import uuid

import pytest

sys.path.insert(0, os.path.join(os.path.dirname(__file__), "..", "backend"))
import app as portal  # noqa: E402

TEST_PASSWORD = "testpass123"


# ---------- helpers ----------

@pytest.fixture(scope="session")
def flask_app():
    portal.app.config.update(TESTING=True)
    yield portal.app
    with portal.get_db_connection() as conn, conn.cursor() as cur:
        cur.execute("DELETE FROM users WHERE email LIKE '%@myportal.test'")
        conn.commit()


@pytest.fixture
def client(flask_app):
    return flask_app.test_client()


def db_one(sql, params=()):
    with portal.get_db_connection() as conn, conn.cursor(dictionary=True) as cur:
        cur.execute(sql, params)
        return cur.fetchone()


def db_all(sql, params=()):
    with portal.get_db_connection() as conn, conn.cursor(dictionary=True) as cur:
        cur.execute(sql, params)
        return cur.fetchall()


def new_email():
    return f"test_{uuid.uuid4().hex[:10]}@myportal.test"


def register(client, email, password=TEST_PASSWORD, plan="Standard"):
    return client.post("/register", data={
        "firstName": "Test", "lastName": "Member", "email": email, "phone": "6125550100",
        "address": "1 Test St", "state": "MN", "zipCode": "55101",
        "password": password, "plan": plan,
    }, follow_redirects=True)


def login(client, email, password=TEST_PASSWORD):
    return client.post("/login", data={"userName": email, "passWord": password}, follow_redirects=True)


def member(client, plan="Standard"):
    """Register and log in a fresh test member; returns the email."""
    email = new_email()
    register(client, email, plan=plan)
    login(client, email)
    return email


def csrf(client):
    client.get("/homepage")
    with client.session_transaction() as s:
        return s["cancellation_csrf"]


def gym_cards(html):
    return html.count('class="gs-card"')


def gym_names(html):
    return [re.sub(r"<[^>]+>", "", n).strip() for n in re.findall(r'<li class="gs-card">\s*<div class="gs-card-top">\s*<h2>(.*?)</h2>', html, re.S)]


def gym_id(name):
    return db_one("SELECT id FROM gyms WHERE gym_name = %s", (name,))["id"]


def join(client, gid, token=None):
    return client.post(f"/gyms/{gid}/join", data={"csrf_token": token or csrf(client)}, follow_redirects=True)


# ---------- UC-01 Create Account / IUC-01 Select Membership Plan ----------

def test_tc01_login_page_loads(client):
    """TC-01: The login page loads with the login form and a Register link."""
    html = client.get("/").get_data(as_text=True)
    assert 'name="userName"' in html and 'name="passWord"' in html and "Register" in html


def test_tc02_register_saves_account_with_plan_and_hashed_password(client):
    """TC-02 (UC-01, IUC-01): Registering saves the account with the chosen plan and a hashed password."""
    email = new_email()
    html = register(client, email, plan="Premium").get_data(as_text=True)
    assert "Account created" in html
    user = db_one("SELECT plan, password_hash FROM users WHERE email = %s", (email,))
    assert user["plan"] == "Premium"
    assert user["password_hash"] != TEST_PASSWORD and len(user["password_hash"]) > 40


def test_tc03_register_rejects_duplicate_email(client):
    """TC-03 (UC-01 flow 6a): A second account with the same email is refused."""
    email = new_email()
    register(client, email)
    html = register(client, email).get_data(as_text=True)
    assert "already exists" in html
    assert db_one("SELECT COUNT(*) AS n FROM users WHERE email = %s", (email,))["n"] == 1


def test_tc04_register_rejects_short_password(client):
    """TC-04 (UC-01 flow 6b): Passwords under 8 characters are refused."""
    email = new_email()
    html = register(client, email, password="short").get_data(as_text=True)
    assert "at least 8 characters" in html
    assert db_one("SELECT id FROM users WHERE email = %s", (email,)) is None


# ---------- UC-02 Sign In / UC-03 Dashboard / UC-09 Sign Out ----------

def test_tc05_login_wrong_password(client):
    """TC-05 (UC-02 alternative flow): A wrong password shows an error and does not log in."""
    email = new_email()
    register(client, email)
    html = login(client, email, "wrongpass99").get_data(as_text=True)
    assert "Wrong email or password" in html
    assert client.get("/homepage").status_code == 302


def test_tc06_login_opens_dashboard(client):
    """TC-06 (UC-02, UC-03): Correct login opens the home page dashboard."""
    email = member(client)
    html = client.get("/homepage").get_data(as_text=True)
    assert "Welcome back" in html and email in html and "Find a gym" in html


@pytest.mark.parametrize("url", ["/homepage", "/gym-search", "/account"])
def test_tc07_member_pages_need_login(client, url):
    """TC-07: Member pages redirect to the login page when nobody is logged in."""
    resp = client.get(url)
    assert resp.status_code == 302 and resp.headers["Location"].endswith("/")


def test_tc08_logout_ends_session(client):
    """TC-08 (UC-09): Log out ends the session."""
    member(client)
    client.post("/logout", data={"csrf_token": csrf(client)})
    assert client.get("/homepage").status_code == 302


# ---------- UC-04 Search Gyms / UC-04-E1 Filter and Sort ----------

def test_tc09_search_lists_all_gyms(client):
    """TC-09 (UC-04): The search page lists every gym in the database (20)."""
    member(client)
    html = client.get("/gym-search").get_data(as_text=True)
    total = db_one("SELECT COUNT(*) AS n FROM gyms")["n"]
    assert total == 20 and gym_cards(html) == total


def test_tc10_search_by_city(client):
    """TC-10 (UC-04): Searching a city returns only gyms in that city."""
    member(client)
    html = client.get("/gym-search?q=Minneapolis").get_data(as_text=True)
    expected = db_one("SELECT COUNT(*) AS n FROM gyms WHERE city = 'Minneapolis'")["n"]
    assert gym_cards(html) == expected > 0


def test_tc11_search_by_zip(client):
    """TC-11 (UC-04): Searching a ZIP code returns the gym with that ZIP."""
    member(client)
    gym = db_one("SELECT gym_name, zip_code FROM gyms ORDER BY id LIMIT 1")
    html = client.get(f"/gym-search?q={gym['zip_code']}").get_data(as_text=True)
    assert gym["gym_name"] in " ".join(gym_names(html))


def test_tc12_search_by_amenity(client):
    """TC-12 (UC-04): Searching an amenity word ("pool") returns every gym with a pool."""
    member(client)
    html = client.get("/gym-search?q=pool").get_data(as_text=True)
    expected = db_one("SELECT COUNT(DISTINCT ga.gym_id) AS n FROM gym_amenities ga JOIN amenities a ON a.id = ga.amenity_id WHERE a.name LIKE '%pool%'")["n"]
    assert gym_cards(html) == expected > 0


def test_tc13_amenity_filters_must_all_match(client):
    """TC-13 (UC-04-E1): Picking Pool and Sauna shows only gyms that have both."""
    member(client)
    html = client.get("/gym-search?amenity=Pool&amenity=Sauna").get_data(as_text=True)
    expected = db_one(
        "SELECT COUNT(*) AS n FROM (SELECT ga.gym_id FROM gym_amenities ga JOIN amenities a ON a.id = ga.amenity_id "
        "WHERE a.name IN ('Pool','Sauna') GROUP BY ga.gym_id HAVING COUNT(DISTINCT a.name) = 2) t")["n"]
    assert gym_cards(html) == expected > 0


def test_tc14_max_price_filter(client):
    """TC-14 (UC-04-E1): The max price filter hides gyms above the price."""
    member(client)
    html = client.get("/gym-search?max_price=40").get_data(as_text=True)
    expected = db_one("SELECT COUNT(*) AS n FROM gym_details WHERE monthly_price <= 40")["n"]
    assert gym_cards(html) == expected > 0


def test_tc15_open_24_7_filter(client):
    """TC-15 (UC-04-E1): The 24/7 filter shows only gyms open 24/7."""
    member(client)
    html = client.get("/gym-search?open247=1").get_data(as_text=True)
    expected = db_one("SELECT COUNT(*) AS n FROM gym_details WHERE open_24_7 = 1")["n"]
    assert gym_cards(html) == expected > 0


def test_tc16_sort_by_price(client):
    """TC-16 (UC-04-E1): Sorting by lowest price puts the cheapest gym first."""
    member(client)
    html = client.get("/gym-search?sort=price_low").get_data(as_text=True)
    cheapest = db_one("SELECT g.gym_name FROM gyms g JOIN gym_details d ON d.gym_id = g.id ORDER BY d.monthly_price, g.gym_name LIMIT 1")
    assert gym_names(html)[0] == cheapest["gym_name"]


def test_tc17_sort_by_rating(client):
    """TC-17 (UC-04-E1): Sorting by rating puts the highest-rated gym first."""
    member(client)
    html = client.get("/gym-search?sort=rating").get_data(as_text=True)
    best = db_one("SELECT g.gym_name FROM gyms g JOIN gym_details d ON d.gym_id = g.id ORDER BY d.rating DESC, g.gym_name LIMIT 1")
    assert gym_names(html)[0] == best["gym_name"]


def test_tc18_no_results_message(client):
    """TC-18 (UC-04 flow 6a): A search with no matches shows a clear message."""
    member(client)
    html = client.get("/gym-search?q=zzzznotagym").get_data(as_text=True)
    assert gym_cards(html) == 0 and "No gyms match your search" in html


def test_tc19_sql_injection_is_harmless(client):
    """TC-19 (security): SQL typed into the search box is treated as text, not run."""
    member(client)
    resp = client.get("/gym-search?q=' OR 1=1; DROP TABLE gyms; --")
    assert resp.status_code == 200 and gym_cards(resp.get_data(as_text=True)) == 0
    assert db_one("SELECT COUNT(*) AS n FROM gyms")["n"] == 20


def test_tc20_bad_filter_value_is_ignored(client):
    """TC-20 (UC-04 flow 5a): An invalid price or sort value does not break the page."""
    member(client)
    resp = client.get("/gym-search?max_price=abc&sort=hack")
    assert resp.status_code == 200 and gym_cards(resp.get_data(as_text=True)) == 20


# ---------- UC-05 Join a Gym ----------

def test_tc21_join_creates_active_membership_with_plan(client):
    """TC-21 (UC-05): Joining saves an ACTIVE membership with the member's plan."""
    email = member(client, plan="Premium")
    gid = gym_id("Northloop Strength Co.")
    html = join(client, gid).get_data(as_text=True)
    assert "You joined Northloop Strength Co." in html
    m = db_one("SELECT m.status, m.plan, m.gym_id FROM memberships m JOIN users u ON u.id = m.user_id WHERE u.email = %s", (email,))
    assert m == {"status": "ACTIVE", "plan": "Premium", "gym_id": gid}


def test_tc22_only_one_active_membership(client):
    """TC-22 (UC-05 alternative flow): A member with an active membership cannot join a second gym."""
    email = member(client)
    join(client, gym_id("Northloop Strength Co."))
    html = join(client, gym_id("Lakeside Fitness Club")).get_data(as_text=True)
    assert "Cancel it before joining another gym" in html
    assert db_one("SELECT COUNT(*) AS n FROM memberships m JOIN users u ON u.id = m.user_id WHERE u.email = %s", (email,))["n"] == 1


def test_tc23_join_requires_csrf_token(client):
    """TC-23 (security): Join is refused without the form's security token."""
    member(client)
    resp = client.post(f"/gyms/{gym_id('Northloop Strength Co.')}/join", data={})
    assert resp.status_code == 400


# ---------- UC-06 Change Plan / UC-07 Change Password ----------

def test_tc24_change_plan(client):
    """TC-24 (UC-06): Changing the plan updates the account and the active membership."""
    email = member(client, plan="Basic")
    join(client, gym_id("Northloop Strength Co."))
    html = client.post("/account/plan", data={"plan": "Premium", "csrf_token": csrf(client)}, follow_redirects=True).get_data(as_text=True)
    assert "Your plan is now Premium" in html
    assert db_one("SELECT plan FROM users WHERE email = %s", (email,))["plan"] == "Premium"
    assert db_one("SELECT m.plan FROM memberships m JOIN users u ON u.id = m.user_id WHERE u.email = %s", (email,))["plan"] == "Premium"


def test_tc25_change_plan_rejects_unknown_plan(client):
    """TC-25 (UC-06 alternative flow): A plan that does not exist is refused."""
    member(client)
    resp = client.post("/account/plan", data={"plan": "Gold", "csrf_token": csrf(client)})
    assert resp.status_code == 400


def test_tc26_change_password_checks(client):
    """TC-26 (UC-07): Wrong current password, mismatch and short password are refused; a valid change works."""
    email = member(client)

    def change(current, new, confirm):
        return client.post("/account/password", data={"current_password": current, "new_password": new,
                           "confirm_password": confirm, "csrf_token": csrf(client)}, follow_redirects=True).get_data(as_text=True)

    assert "current password is wrong" in change("nopenope1", "newpass999", "newpass999")
    assert "don't match" in change(TEST_PASSWORD, "newpass999", "newpass998") or "don&#39;t match" in change(TEST_PASSWORD, "newpass999", "newpass998")
    assert "at least 8 characters" in change(TEST_PASSWORD, "short", "short")
    assert "Your password was changed" in change(TEST_PASSWORD, "newpass999", "newpass999")
    client.post("/logout", data={"csrf_token": csrf(client)})
    assert "Wrong email or password" in login(client, email, TEST_PASSWORD).get_data(as_text=True)
    assert login(client, email, "newpass999").request.path == "/homepage"


# ---------- UC-08 Cancel Membership / IUC-02 / IUC-03 ----------

def active_membership_id(email):
    return db_one("SELECT m.id FROM memberships m JOIN users u ON u.id = m.user_id WHERE u.email = %s AND m.status = 'ACTIVE'", (email,))["id"]


def test_tc27_cancel_page_lists_reasons(client):
    """TC-27 (UC-08, IUC-02): The cancel page shows the membership and the list of reasons."""
    email = member(client)
    join(client, gym_id("Northloop Strength Co."))
    html = client.get(f"/memberships/{active_membership_id(email)}/cancel").get_data(as_text=True)
    for reason in ["Too expensive", "Moving away", "Not using it", "Found another gym", "Other"]:
        assert reason in html


def test_tc28_cancel_requires_reason(client):
    """TC-28 (IUC-02): Cancelling without a reason is refused and the membership stays ACTIVE."""
    email = member(client)
    join(client, gym_id("Northloop Strength Co."))
    mid = active_membership_id(email)
    resp = client.post(f"/memberships/{mid}/cancel", data={"confirm": "yes", "csrf_token": csrf(client)})
    assert resp.status_code == 400
    assert db_one("SELECT status FROM memberships WHERE id = %s", (mid,))["status"] == "ACTIVE"


def test_tc29_cancel_with_reason(client):
    """TC-29 (UC-08, IUC-03): Cancelling with a reason sets CANCELLED, saves date and reason, and shows a confirmation."""
    email = member(client)
    join(client, gym_id("Northloop Strength Co."))
    mid = active_membership_id(email)
    html = client.post(f"/memberships/{mid}/cancel", data={"confirm": "yes", "reason": "Moving away", "csrf_token": csrf(client)},
                       follow_redirects=True).get_data(as_text=True)
    assert "Membership cancelled" in html and "Moving away" in html
    m = db_one("SELECT status, cancel_reason, cancelled_at FROM memberships WHERE id = %s", (mid,))
    assert m["status"] == "CANCELLED" and m["cancel_reason"] == "Moving away" and m["cancelled_at"] is not None


def test_tc30_cannot_cancel_someone_elses_membership(client, flask_app):
    """TC-30 (security): A member cannot open or cancel another member's membership."""
    owner = member(client)
    join(client, gym_id("Northloop Strength Co."))
    mid = active_membership_id(owner)
    other = flask_app.test_client()
    member(other)
    assert other.get(f"/memberships/{mid}/cancel").status_code == 404
    assert db_one("SELECT status FROM memberships WHERE id = %s", (mid,))["status"] == "ACTIVE"


def test_tc31_can_join_again_after_cancelling(client):
    """TC-31 (UC-05 + UC-08): After cancelling, the member can join a different gym."""
    email = member(client)
    join(client, gym_id("Northloop Strength Co."))
    mid = active_membership_id(email)
    client.post(f"/memberships/{mid}/cancel", data={"confirm": "yes", "reason": "Found another gym", "csrf_token": csrf(client)})
    html = join(client, gym_id("Lakeside Fitness Club")).get_data(as_text=True)
    assert "You joined Lakeside Fitness Club" in html
    rows = db_all("SELECT status FROM memberships m JOIN users u ON u.id = m.user_id WHERE u.email = %s ORDER BY m.id", (email,))
    assert [r["status"] for r in rows] == ["CANCELLED", "ACTIVE"]


# ---------- Design patterns in backend/secruity.py (unit tests) ----------

def test_tc32_strategy_pattern_password_hashing():
    """TC-32 (GoF Strategy): Each hashing strategy hashes and verifies; AuthService can switch strategies."""
    import secruity
    auth = secruity.AuthService()
    for strategy in [secruity.SHA256Strategy(), secruity.SHA512Strategy(), secruity.BcryptStrategy()]:
        auth.set_strategy(strategy)
        stored = auth.hash_password("MyPortal123")
        assert stored != "MyPortal123"
        assert auth.verify_password("MyPortal123", stored)
        assert not auth.verify_password("wrong-password", stored)


def test_tc33_singleton_pattern_database_connection():
    """TC-33 (GoF Singleton): MySQLConnection always returns the same instance and can connect."""
    import secruity
    a, b = secruity.MySQLConnection(), secruity.MySQLConnection.get_instance()
    assert a is b
    conn = a.get_connection()
    assert conn.is_connected()
    conn.close()
