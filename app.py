"""
============================================================
 Smart Blood Donation Management System (SBDMS)
 Main Flask Application
============================================================
 Tech stack : Flask (Python) + SQLite + Bootstrap
 Author     : Generated per SRS (Aashika Dixit & Akriti Ojha)
============================================================
"""

from flask import Flask, render_template, request, redirect, url_for, session, flash, g
from werkzeug.security import generate_password_hash, check_password_hash
import sqlite3
import os
from datetime import datetime
from functools import wraps

# ------------------------------------------------------------
# App configuration
# ------------------------------------------------------------
app = Flask(__name__)
app.secret_key = "sbdms-college-project-secret-key-change-in-production"

DATABASE = os.path.join(os.path.dirname(__file__), "database.db")
VALID_BLOOD_GROUPS = ["A+", "A-", "B+", "B-", "AB+", "AB-", "O+", "O-"]


# ------------------------------------------------------------
# Database helpers
# ------------------------------------------------------------
def get_db():
    """Open a new database connection if one does not exist for the
    current application context, and return it."""
    if "db" not in g:
        g.db = sqlite3.connect(DATABASE)
        g.db.row_factory = sqlite3.Row
        g.db.execute("PRAGMA foreign_keys = ON")
    return g.db


@app.teardown_appcontext
def close_db(exception=None):
    """Close the database connection at the end of the request."""
    db = g.pop("db", None)
    if db is not None:
        db.close()


def query_db(query, args=(), one=False):
    """Run a SELECT query and return rows (or a single row)."""
    cur = get_db().execute(query, args)
    rows = cur.fetchall()
    cur.close()
    return (rows[0] if rows else None) if one else rows


def execute_db(query, args=()):
    """Run an INSERT/UPDATE/DELETE query and commit."""
    db = get_db()
    cur = db.execute(query, args)
    db.commit()
    last_id = cur.lastrowid
    cur.close()
    return last_id


# ------------------------------------------------------------
# Auth decorators
# ------------------------------------------------------------
def login_required(f):
    """Restrict a route to logged-in donors/recipients."""
    @wraps(f)
    def decorated(*args, **kwargs):
        if "user_id" not in session:
            flash("Please log in to continue.", "warning")
            return redirect(url_for("login"))
        return f(*args, **kwargs)
    return decorated


def donor_required(f):
    @wraps(f)
    def decorated(*args, **kwargs):
        if "user_id" not in session or session.get("role") != "donor":
            flash("This page is only for donor accounts.", "warning")
            return redirect(url_for("login"))
        return f(*args, **kwargs)
    return decorated


def recipient_required(f):
    @wraps(f)
    def decorated(*args, **kwargs):
        if "user_id" not in session or session.get("role") != "recipient":
            flash("This page is only for recipient accounts.", "warning")
            return redirect(url_for("login"))
        return f(*args, **kwargs)
    return decorated


def admin_required(f):
    @wraps(f)
    def decorated(*args, **kwargs):
        if "admin_id" not in session:
            flash("Please log in as admin to continue.", "warning")
            return redirect(url_for("admin_login"))
        return f(*args, **kwargs)
    return decorated


# ------------------------------------------------------------
# Context processor - available in every template
# ------------------------------------------------------------
@app.context_processor
def inject_globals():
    unread_count = 0
    if "user_id" in session:
        row = query_db(
            "SELECT COUNT(*) AS c FROM notifications WHERE user_id = ? AND is_read = 0",
            (session["user_id"],), one=True
        )
        unread_count = row["c"] if row else 0
    return dict(
        current_year=datetime.now().year,
        session=session,
        unread_notifications=unread_count
    )


# ============================================================
# PUBLIC PAGES
# ============================================================
@app.route("/")
def index():
    """Landing page with live stats pulled from the database."""
    total_donors = query_db(
        "SELECT COUNT(*) AS c FROM users WHERE role='donor' AND is_active=1", one=True
    )["c"]
    total_units = query_db(
        "SELECT COALESCE(SUM(units_available),0) AS c FROM blood_inventory", one=True
    )["c"]
    pending_requests = query_db(
        "SELECT COUNT(*) AS c FROM blood_requests WHERE status='Pending'", one=True
    )["c"]
    completed_donations = query_db(
        "SELECT COUNT(*) AS c FROM donation_records", one=True
    )["c"]
    inventory = query_db("SELECT * FROM blood_inventory ORDER BY blood_group")
    return render_template(
        "index.html",
        total_donors=total_donors,
        total_units=total_units,
        pending_requests=pending_requests,
        completed_donations=completed_donations,
        inventory=inventory
    )


@app.route("/about")
def about():
    return render_template("about.html")


@app.route("/contact", methods=["GET", "POST"])
def contact():
    """Simple contact form. Since no email service is required by the
    SRS, submitted messages are simply acknowledged via flash message."""
    if request.method == "POST":
        name = request.form.get("name", "").strip()
        email = request.form.get("email", "").strip()
        message = request.form.get("message", "").strip()

        if not name or not email or not message:
            flash("Please fill in all fields before submitting.", "danger")
            return redirect(url_for("contact"))

        # In a full production system this would be emailed/stored.
        flash(f"Thank you {name}! Your message has been received. We'll get back to you soon.", "success")
        return redirect(url_for("contact"))

    return render_template("contact.html")


@app.route("/inventory")
def inventory_public():
    """Public blood stock page - visible to everyone, no login required."""
    inventory = query_db("SELECT * FROM blood_inventory ORDER BY blood_group")
    return render_template("inventory.html", inventory=inventory)


# ============================================================
# REGISTRATION & LOGIN (Donor / Recipient)
# ============================================================
@app.route("/register", methods=["GET", "POST"])
def register():
    if request.method == "POST":
        name = request.form.get("name", "").strip()
        email = request.form.get("email", "").strip().lower()
        password = request.form.get("password", "")
        confirm_password = request.form.get("confirm_password", "")
        blood_group = request.form.get("blood_group", "")
        contact_number = request.form.get("contact_number", "").strip()
        city = request.form.get("city", "").strip()
        role = request.form.get("role", "")

        # ---------------- Server-side validation ----------------
        errors = []
        if not name or len(name) < 3:
            errors.append("Please enter a valid full name (min 3 characters).")
        if not email or "@" not in email:
            errors.append("Please enter a valid email address.")
        if blood_group not in VALID_BLOOD_GROUPS:
            errors.append("Please select a valid blood group.")
        if not contact_number or not contact_number.isdigit() or len(contact_number) < 10:
            errors.append("Please enter a valid 10-digit contact number.")
        if not city:
            errors.append("Please enter your city/location.")
        if role not in ("donor", "recipient"):
            errors.append("Please select a valid role.")
        if len(password) < 6:
            errors.append("Password must be at least 6 characters long.")
        if password != confirm_password:
            errors.append("Passwords do not match.")

        if query_db("SELECT user_id FROM users WHERE email = ?", (email,), one=True):
            errors.append("An account with this email already exists.")
        if query_db("SELECT user_id FROM users WHERE contact_number = ?", (contact_number,), one=True):
            errors.append("An account with this contact number already exists.")

        if errors:
            for e in errors:
                flash(e, "danger")
            return render_template("register.html", form=request.form)

        # ---------------- Create account ----------------
        password_hash = generate_password_hash(password)
        execute_db(
            """INSERT INTO users (name, email, password_hash, blood_group, contact_number,
               city, role, availability, is_approved, is_active)
               VALUES (?, ?, ?, ?, ?, ?, ?, 'Available', 1, 1)""",
            (name, email, password_hash, blood_group, contact_number, city, role)
        )

        flash("Registration successful! You can now log in.", "success")
        return redirect(url_for("login"))

    return render_template("register.html", form={})


@app.route("/login", methods=["GET", "POST"])
def login():
    if request.method == "POST":
        email = request.form.get("email", "").strip().lower()
        password = request.form.get("password", "")

        user = query_db("SELECT * FROM users WHERE email = ?", (email,), one=True)

        if user is None or not check_password_hash(user["password_hash"], password):
            flash("Invalid email or password.", "danger")
            return redirect(url_for("login"))

        if not user["is_active"]:
            flash("Your account has been deactivated. Please contact the admin.", "danger")
            return redirect(url_for("login"))

        session["user_id"] = user["user_id"]
        session["name"] = user["name"]
        session["role"] = user["role"]
        session["blood_group"] = user["blood_group"]

        flash(f"Welcome back, {user['name']}!", "success")
        if user["role"] == "donor":
            return redirect(url_for("donor_dashboard"))
        return redirect(url_for("recipient_dashboard"))

    return render_template("login.html")


@app.route("/logout")
def logout():
    session.clear()
    flash("You have been logged out successfully.", "info")
    return redirect(url_for("index"))


# ============================================================
# DONOR DASHBOARD
# ============================================================
@app.route("/donor/dashboard")
@donor_required
def donor_dashboard():
    user = query_db("SELECT * FROM users WHERE user_id = ?", (session["user_id"],), one=True)

    incoming_requests = query_db(
        """SELECT br.*, u.name AS recipient_name, u.contact_number AS recipient_contact
           FROM blood_requests br
           JOIN users u ON br.recipient_id = u.user_id
           WHERE br.donor_id = ?
           ORDER BY br.request_date DESC""",
        (session["user_id"],)
    )

    total_donations = query_db(
        "SELECT COUNT(*) AS c FROM donation_records WHERE donor_id = ?",
        (session["user_id"],), one=True
    )["c"]

    pending_count = query_db(
        "SELECT COUNT(*) AS c FROM blood_requests WHERE donor_id = ? AND status='Pending'",
        (session["user_id"],), one=True
    )["c"]

    return render_template(
        "donor_dashboard.html",
        user=user,
        incoming_requests=incoming_requests,
        total_donations=total_donations,
        pending_count=pending_count
    )


@app.route("/donor/availability/toggle")
@donor_required
def toggle_availability():
    user = query_db("SELECT availability FROM users WHERE user_id = ?", (session["user_id"],), one=True)
    new_status = "Unavailable" if user["availability"] == "Available" else "Available"
    execute_db("UPDATE users SET availability = ? WHERE user_id = ?", (new_status, session["user_id"]))
    flash(f"Your availability is now set to '{new_status}'.", "success")
    return redirect(url_for("donor_dashboard"))


@app.route("/donor/history")
@donor_required
def donation_history():
    donations = query_db(
        """SELECT dr.*, br.hospital_name FROM donation_records dr
           LEFT JOIN blood_requests br ON dr.request_id = br.request_id
           WHERE dr.donor_id = ? ORDER BY dr.donation_date DESC""",
        (session["user_id"],)
    )
    return render_template("donation_history.html", donations=donations)


# ============================================================
# RECIPIENT DASHBOARD
# ============================================================
@app.route("/recipient/dashboard")
@recipient_required
def recipient_dashboard():
    user = query_db("SELECT * FROM users WHERE user_id = ?", (session["user_id"],), one=True)

    my_requests = query_db(
        """SELECT br.*, u.name AS donor_name, u.contact_number AS donor_contact
           FROM blood_requests br
           LEFT JOIN users u ON br.donor_id = u.user_id
           WHERE br.recipient_id = ?
           ORDER BY br.request_date DESC""",
        (session["user_id"],)
    )

    pending_count = sum(1 for r in my_requests if r["status"] == "Pending")
    completed_count = sum(1 for r in my_requests if r["status"] == "Completed")

    return render_template(
        "recipient_dashboard.html",
        user=user,
        my_requests=my_requests,
        pending_count=pending_count,
        completed_count=completed_count
    )


# ============================================================
# SEARCH DONORS
# ============================================================
@app.route("/search", methods=["GET"])
@login_required
def search_donors():
    blood_group = request.args.get("blood_group", "").strip()
    city = request.args.get("city", "").strip()
    only_available = request.args.get("only_available", "")

    query = """SELECT user_id, name, blood_group, contact_number, city, availability
               FROM users WHERE role = 'donor' AND is_active = 1"""
    params = []

    if blood_group:
        query += " AND blood_group = ?"
        params.append(blood_group)
    if city:
        query += " AND city LIKE ?"
        params.append(f"%{city}%")
    if only_available == "yes":
        query += " AND availability = 'Available'"

    query += " ORDER BY availability DESC, name ASC"
    donors = query_db(query, tuple(params))

    return render_template(
        "search_donors.html",
        donors=donors,
        blood_groups=VALID_BLOOD_GROUPS,
        selected_blood_group=blood_group,
        selected_city=city,
        only_available=only_available
    )


# ============================================================
# BLOOD REQUEST MANAGEMENT
# ============================================================
@app.route("/request/send/<int:donor_id>", methods=["GET", "POST"])
@recipient_required
def send_request(donor_id):
    donor = query_db("SELECT * FROM users WHERE user_id = ? AND role='donor'", (donor_id,), one=True)
    if donor is None:
        flash("Donor not found.", "danger")
        return redirect(url_for("search_donors"))

    if request.method == "POST":
        units_needed = request.form.get("units_needed", "1")
        hospital_name = request.form.get("hospital_name", "").strip()
        city = request.form.get("city", "").strip()
        urgency = request.form.get("urgency", "Normal")
        notes = request.form.get("notes", "").strip()

        if not units_needed.isdigit() or int(units_needed) < 1:
            flash("Please enter a valid number of units.", "danger")
            return redirect(url_for("send_request", donor_id=donor_id))
        if not hospital_name:
            flash("Please enter the hospital name.", "danger")
            return redirect(url_for("send_request", donor_id=donor_id))

        request_id = execute_db(
            """INSERT INTO blood_requests
               (recipient_id, donor_id, blood_group, units_needed, hospital_name, city, urgency, status, notes)
               VALUES (?, ?, ?, ?, ?, ?, ?, 'Pending', ?)""",
            (session["user_id"], donor_id, donor["blood_group"], int(units_needed),
             hospital_name, city, urgency, notes)
        )

        # Notify the donor
        execute_db(
            "INSERT INTO notifications (user_id, message) VALUES (?, ?)",
            (donor_id, f"You have received a new blood request (#{request_id}) from {session['name']}.")
        )

        flash("Your blood request has been sent to the donor successfully!", "success")
        return redirect(url_for("recipient_dashboard"))

    return render_template("send_request.html", donor=donor)


@app.route("/request/update/<int:request_id>/<string:new_status>")
@donor_required
def update_request_status(request_id, new_status):
    if new_status not in ("Accepted", "Rejected", "Completed"):
        flash("Invalid status update.", "danger")
        return redirect(url_for("donor_dashboard"))

    req = query_db(
        "SELECT * FROM blood_requests WHERE request_id = ? AND donor_id = ?",
        (request_id, session["user_id"]), one=True
    )
    if req is None:
        flash("Request not found.", "danger")
        return redirect(url_for("donor_dashboard"))

    execute_db("UPDATE blood_requests SET status = ? WHERE request_id = ?", (new_status, request_id))

    # If the donation is marked completed, log it and adjust inventory
    if new_status == "Completed":
        execute_db(
            """INSERT INTO donation_records (donor_id, request_id, units_donated, location)
               VALUES (?, ?, ?, ?)""",
            (session["user_id"], request_id, req["units_needed"], req["hospital_name"])
        )
        execute_db(
            "UPDATE blood_inventory SET units_available = units_available + ?, last_updated = CURRENT_TIMESTAMP WHERE blood_group = ?",
            (req["units_needed"], req["blood_group"])
        )

    # Notify the recipient
    execute_db(
        "INSERT INTO notifications (user_id, message) VALUES (?, ?)",
        (req["recipient_id"], f"Your blood request (#{request_id}) has been marked as '{new_status}' by the donor.")
    )

    flash(f"Request marked as '{new_status}'.", "success")
    return redirect(url_for("donor_dashboard"))


# ============================================================
# PROFILE MANAGEMENT
# ============================================================
@app.route("/profile", methods=["GET", "POST"])
@login_required
def profile():
    user = query_db("SELECT * FROM users WHERE user_id = ?", (session["user_id"],), one=True)

    if request.method == "POST":
        name = request.form.get("name", "").strip()
        contact_number = request.form.get("contact_number", "").strip()
        city = request.form.get("city", "").strip()
        blood_group = request.form.get("blood_group", "")

        errors = []
        if not name or len(name) < 3:
            errors.append("Please enter a valid name.")
        if not contact_number or not contact_number.isdigit() or len(contact_number) < 10:
            errors.append("Please enter a valid contact number.")
        if not city:
            errors.append("Please enter your city.")
        if blood_group not in VALID_BLOOD_GROUPS:
            errors.append("Please select a valid blood group.")

        if errors:
            for e in errors:
                flash(e, "danger")
            return redirect(url_for("profile"))

        execute_db(
            "UPDATE users SET name=?, contact_number=?, city=?, blood_group=? WHERE user_id=?",
            (name, contact_number, city, blood_group, session["user_id"])
        )
        session["name"] = name
        session["blood_group"] = blood_group
        flash("Profile updated successfully.", "success")
        return redirect(url_for("profile"))

    return render_template("profile.html", user=user, blood_groups=VALID_BLOOD_GROUPS)


@app.route("/notifications")
@login_required
def notifications():
    notes = query_db(
        "SELECT * FROM notifications WHERE user_id = ? ORDER BY created_at DESC",
        (session["user_id"],)
    )
    execute_db("UPDATE notifications SET is_read = 1 WHERE user_id = ?", (session["user_id"],))
    return render_template("notifications.html", notifications=notes)


# ============================================================
# ADMIN AUTH
# ============================================================
@app.route("/admin/login", methods=["GET", "POST"])
def admin_login():
    if request.method == "POST":
        username = request.form.get("username", "").strip()
        password = request.form.get("password", "")

        admin = query_db("SELECT * FROM admin WHERE username = ?", (username,), one=True)
        if admin is None or not check_password_hash(admin["password_hash"], password):
            flash("Invalid admin credentials.", "danger")
            return redirect(url_for("admin_login"))

        session["admin_id"] = admin["admin_id"]
        session["admin_username"] = admin["username"]
        flash("Welcome back, Admin!", "success")
        return redirect(url_for("admin_dashboard"))

    return render_template("admin_login.html")


@app.route("/admin/logout")
def admin_logout():
    session.pop("admin_id", None)
    session.pop("admin_username", None)
    flash("Admin logged out successfully.", "info")
    return redirect(url_for("index"))


# ============================================================
# ADMIN DASHBOARD
# ============================================================
@app.route("/admin/dashboard")
@admin_required
def admin_dashboard():
    total_donors = query_db("SELECT COUNT(*) AS c FROM users WHERE role='donor'", one=True)["c"]
    total_recipients = query_db("SELECT COUNT(*) AS c FROM users WHERE role='recipient'", one=True)["c"]
    total_units = query_db("SELECT COALESCE(SUM(units_available),0) AS c FROM blood_inventory", one=True)["c"]
    pending_requests = query_db("SELECT COUNT(*) AS c FROM blood_requests WHERE status='Pending'", one=True)["c"]
    completed_donations = query_db("SELECT COUNT(*) AS c FROM donation_records", one=True)["c"]
    pending_approvals = query_db("SELECT COUNT(*) AS c FROM users WHERE is_approved=0", one=True)["c"]

    recent_requests = query_db(
        """SELECT br.*, ru.name AS recipient_name, du.name AS donor_name
           FROM blood_requests br
           JOIN users ru ON br.recipient_id = ru.user_id
           LEFT JOIN users du ON br.donor_id = du.user_id
           ORDER BY br.request_date DESC LIMIT 5"""
    )

    inventory = query_db("SELECT * FROM blood_inventory ORDER BY blood_group")

    return render_template(
        "admin_dashboard.html",
        total_donors=total_donors,
        total_recipients=total_recipients,
        total_units=total_units,
        pending_requests=pending_requests,
        completed_donations=completed_donations,
        pending_approvals=pending_approvals,
        recent_requests=recent_requests,
        inventory=inventory
    )


@app.route("/admin/users")
@admin_required
def admin_users():
    role_filter = request.args.get("role", "")
    query = "SELECT * FROM users"
    params = ()
    if role_filter in ("donor", "recipient"):
        query += " WHERE role = ?"
        params = (role_filter,)
    query += " ORDER BY created_at DESC"
    users = query_db(query, params)
    return render_template("admin_users.html", users=users, role_filter=role_filter)


@app.route("/admin/users/toggle_active/<int:user_id>")
@admin_required
def admin_toggle_user_active(user_id):
    user = query_db("SELECT * FROM users WHERE user_id = ?", (user_id,), one=True)
    if user is None:
        flash("User not found.", "danger")
        return redirect(url_for("admin_users"))
    new_status = 0 if user["is_active"] else 1
    execute_db("UPDATE users SET is_active = ? WHERE user_id = ?", (new_status, user_id))
    action = "activated" if new_status else "deactivated"
    flash(f"User '{user['name']}' has been {action}.", "success")
    return redirect(url_for("admin_users"))


@app.route("/admin/users/delete/<int:user_id>")
@admin_required
def admin_delete_user(user_id):
    user = query_db("SELECT * FROM users WHERE user_id = ?", (user_id,), one=True)
    if user is None:
        flash("User not found.", "danger")
        return redirect(url_for("admin_users"))

    execute_db("DELETE FROM blood_requests WHERE recipient_id = ? OR donor_id = ?", (user_id, user_id))
    execute_db("DELETE FROM donation_records WHERE donor_id = ?", (user_id,))
    execute_db("DELETE FROM notifications WHERE user_id = ?", (user_id,))
    execute_db("DELETE FROM users WHERE user_id = ?", (user_id,))

    flash(f"User '{user['name']}' and their related records were permanently deleted.", "success")
    return redirect(url_for("admin_users"))


@app.route("/admin/requests")
@admin_required
def admin_requests():
    status_filter = request.args.get("status", "")
    query = """SELECT br.*, ru.name AS recipient_name, ru.contact_number AS recipient_contact,
               du.name AS donor_name, du.contact_number AS donor_contact
               FROM blood_requests br
               JOIN users ru ON br.recipient_id = ru.user_id
               LEFT JOIN users du ON br.donor_id = du.user_id"""
    params = ()
    if status_filter:
        query += " WHERE br.status = ?"
        params = (status_filter,)
    query += " ORDER BY br.request_date DESC"
    requests_list = query_db(query, params)
    return render_template("admin_requests.html", requests=requests_list, status_filter=status_filter)


@app.route("/admin/inventory", methods=["GET", "POST"])
@admin_required
def admin_inventory():
    if request.method == "POST":
        blood_group = request.form.get("blood_group", "")
        units = request.form.get("units_available", "")

        if blood_group not in VALID_BLOOD_GROUPS or not units.lstrip("-").isdigit() or int(units) < 0:
            flash("Please provide a valid blood group and a non-negative unit count.", "danger")
            return redirect(url_for("admin_inventory"))

        execute_db(
            "UPDATE blood_inventory SET units_available = ?, last_updated = CURRENT_TIMESTAMP WHERE blood_group = ?",
            (int(units), blood_group)
        )
        flash(f"Inventory for {blood_group} updated to {units} units.", "success")
        return redirect(url_for("admin_inventory"))

    inventory = query_db("SELECT * FROM blood_inventory ORDER BY blood_group")
    return render_template("admin_inventory.html", inventory=inventory)


@app.route("/admin/hospitals")
@admin_required
def admin_hospitals():
    hospitals = query_db("SELECT * FROM hospitals ORDER BY name")
    return render_template("admin_hospitals.html", hospitals=hospitals)


# ============================================================
# ERROR HANDLERS
# ============================================================
@app.errorhandler(404)
def page_not_found(e):
    return render_template("404.html"), 404


@app.errorhandler(500)
def server_error(e):
    return render_template("500.html"), 500


# ============================================================
# ENTRY POINT
# ============================================================
if __name__ == "__main__":
    if not os.path.exists(DATABASE):
        print("[!] database.db not found. Please run 'python init_db.py' first.")
    app.run(debug=True)
