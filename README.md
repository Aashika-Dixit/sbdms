# Smart Blood Donation Management System (SBDMS)

A complete, working web application built for a B.Tech Software Engineering
project, based on the attached SRS (Aashika Dixit & Akriti Ojha, Indore
Institute of Science and Technology).

SBDMS is a decentralized platform that connects blood donors and recipients
quickly during emergencies — donors register and manage availability,
recipients search and send requests, and an admin manages users, requests,
and blood stock.

---

## 1. Tech Stack

| Layer     | Technology                          |
|-----------|--------------------------------------|
| Frontend  | HTML5, CSS3, JavaScript, Bootstrap 5 |
| Backend   | Python, Flask                        |
| Database  | SQLite                               |
| Icons     | Bootstrap Icons                      |
| Fonts     | Google Fonts (Poppins, Inter, Roboto Mono) |

No React, Angular, Vue, Firebase, or Node.js is used, per project requirements.

---

## 2. Features Implemented

- User Registration (Donor / Recipient) with server-side validation
- Login / Logout with hashed passwords (Werkzeug security)
- Donor Dashboard — availability toggle, incoming requests, accept/reject/complete
- Recipient Dashboard — request tracking, status visibility
- Donor Search — filter by blood group, city, availability
- Blood Request Management — send, accept, reject, complete (with notifications)
- Blood Inventory — public live view + admin stock control
- Donation History — per-donor completed donation log
- Admin Dashboard — platform-wide statistics
- Admin: User Management — activate/deactivate/delete users
- Admin: Request Management — filter and review all requests
- Admin: Blood Stock Management — update unit counts per blood group
- Hospital directory (reference list used when sending requests)
- Simple in-app Notifications
- Profile Management (edit name, contact, city, blood group)
- Contact Page (working form with flash-message acknowledgement)
- About Page
- Custom 404 / 500 error pages
- Flash messages for every action (success/danger/info/warning)
- Responsive, mobile-friendly white + red medical theme

---

## 3. Folder Structure

```
sbdms/
│
├── app.py                     # Main Flask application (all routes & logic)
├── init_db.py                 # One-time DB initialization script
├── schema.sql                 # SQLite schema (tables + seed data)
├── requirements.txt           # Python dependencies
├── database.db                # SQLite database file (created by init_db.py)
├── README.md                  # This file
│
├── templates/                 # Jinja2 HTML templates
│   ├── base.html               # Shared layout: navbar, flash messages, footer
│   ├── index.html               # Landing page
│   ├── about.html               # About page
│   ├── contact.html             # Contact form
│   ├── login.html                # User login
│   ├── register.html             # User registration
│   ├── admin_login.html          # Admin login
│   ├── donor_dashboard.html      # Donor dashboard
│   ├── recipient_dashboard.html  # Recipient dashboard
│   ├── search_donors.html        # Donor search + filters
│   ├── send_request.html         # Blood request form
│   ├── donation_history.html     # Donor's donation log
│   ├── profile.html              # Profile edit form
│   ├── notifications.html        # In-app notifications
│   ├── inventory.html            # Public blood stock page
│   ├── admin_dashboard.html      # Admin overview + stats
│   ├── admin_users.html          # Admin: manage users
│   ├── admin_requests.html       # Admin: view all requests
│   ├── admin_inventory.html      # Admin: update stock
│   ├── admin_hospitals.html      # Admin: hospital directory
│   ├── 404.html                  # Not Found page
│   └── 500.html                  # Server Error page
│
└── static/
    ├── css/
    │   └── style.css           # Custom stylesheet (theme, layout, animations)
    ├── js/
    │   └── script.js           # Client-side interactivity & validation
    └── images/
        └── .gitkeep             # Reserved for custom images (not required)
```

---

## 4. Database Design

### `users`
Stores donors and recipients (role-based). Fields: `user_id`, `name`, `email`,
`password_hash`, `blood_group`, `contact_number`, `city`, `role`,
`availability`, `is_approved`, `is_active`, `created_at`.

### `admin`
Stores admin login credentials separately from regular users.

### `blood_requests`
Each recipient request to a donor: `blood_group`, `units_needed`,
`hospital_name`, `city`, `urgency`, `status` (Pending/Accepted/Rejected/Completed),
`notes`, `request_date`.

### `blood_inventory`
One row per blood group (A+, A-, B+, B-, AB+, AB-, O+, O-) with `units_available`.

### `donation_records`
Logged automatically whenever a donor marks a request "Completed".

### `hospitals`
A simple reference directory of hospitals used when sending requests.

### `notifications`
Simple in-app notifications, e.g. "You have a new blood request".

Full schema with comments: see [`schema.sql`](./schema.sql).

---

## 5. Installation & Setup

### Prerequisites
- Python 3.9 or higher
- pip

### Steps

1. **Unzip / place the project folder** anywhere on your machine, then open a
   terminal inside the `sbdms/` folder.

2. **(Recommended) Create a virtual environment:**
   ```bash
   python -m venv venv
   source venv/bin/activate      # On Windows: venv\Scripts\activate
   ```

3. **Install dependencies:**
   ```bash
   pip install -r requirements.txt
   ```

4. **Initialize the database** (run once — this creates `database.db`):
   ```bash
   python init_db.py
   ```
   This creates all tables, seeds blood inventory + sample hospitals, and
   creates:
   - A default **admin account**: `admin` / `admin123`
   - A few **sample donor/recipient accounts** for quick testing (see below)

5. **Run the application:**
   ```bash
   python app.py
   ```

6. **Open your browser** and go to:
   ```
   http://127.0.0.1:5000
   ```

> If you ever want a fresh database (e.g., to clear test data), simply run
> `python init_db.py` again — it safely rebuilds `database.db` from scratch.

---

## 6. Demo Credentials

| Role      | Email / Username              | Password  |
|-----------|--------------------------------|-----------|
| Admin     | `admin`                        | `admin123`|
| Donor     | `rahul.donor@example.com`      | `donor123`|
| Donor     | `priya.donor@example.com`      | `donor123`|
| Donor     | `aman.donor@example.com`       | `donor123`|
| Recipient | `sneha.recipient@example.com`  | `recip123`|

You can also register brand-new donor/recipient accounts from the **Register** page.

---

## 7. How to Demo the Full Flow

1. Log in as **Sneha** (recipient) → go to **Search Donors** → filter by
   blood group `O+` → click **Send Request** on Rahul Sharma → fill in
   hospital details → submit.
2. Log out, log in as **Rahul** (donor) → open the **Donor Dashboard** →
   see the incoming request → click **Accept**, then later **Mark Completed**.
   This automatically logs a donation record and increases blood inventory.
3. Log in as **admin** (`admin` / `admin123`) → view the **Admin Dashboard**
   for live stats, manage users, review all requests, or manually adjust
   blood stock under **Blood Inventory**.

---

## 8. Code Quality Notes

- Passwords are always hashed with Werkzeug's `generate_password_hash` /
  `check_password_hash` — never stored in plain text.
- All forms are validated both client-side (HTML5 + Bootstrap `needs-validation`)
  and server-side (in `app.py`), since client-side validation alone is not secure.
- Flash messages confirm every create/update/delete action.
- SQL queries use parameterized statements (`?` placeholders) to prevent SQL
  injection.
- Custom 404 and 500 error pages keep the experience consistent even when
  something goes wrong.
- Route access is protected using Python decorators: `@login_required`,
  `@donor_required`, `@recipient_required`, `@admin_required`.

---

## 9. Future Scope

As noted in the SRS, this project intentionally keeps scope limited for an
academic build. Potential extensions:

- Real-time GPS-based donor matching
- SMS/Email notifications instead of in-app only
- Hospital login portal with direct request integration
- Medical eligibility verification before donation
- Admin approval workflow for new registrations (`is_approved` field is
  already present in the schema for this purpose)
- Analytics dashboard with charts (Chart.js integration)
- Password reset via email/OTP

---

## 10. Screenshots

_Add screenshots of your running application here before submission, e.g.:_

- `screenshots/landing-page.png`
- `screenshots/donor-dashboard.png`
- `screenshots/recipient-dashboard.png`
- `screenshots/admin-dashboard.png`
- `screenshots/search-donors.png`

---

## 11. Credits

Built to satisfy the Software Requirements Specification for the
**Smart Blood Donation Management System**, prepared by **Aashika Dixit**
and **Akriti Ojha**, Indore Institute of Science and Technology.
