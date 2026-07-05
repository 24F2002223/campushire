# CampusHire

CampusHire is a Flask-based campus recruitment and placement management web application that connects students, companies, and administrators on a single platform. Students can apply for placement drives, companies can manage hiring campaigns, and administrators can oversee the entire process through a centralized dashboard.

---

## Features

### Student
- Register and log in to a personal account
- Update profile with semester, branch, CGPA, and resume upload
- Browse all approved companies and their active placement drives
- Apply for drives (with CGPA eligibility checks)
- View application history and status updates

### Company
- Register and log in to a company account
- Create a company profile with logo and overview
- Post and manage placement drives (title, description, minimum CGPA, deadline)
- View and manage applicants — shortlist, waitlist, or reject candidates
- Mark drives as complete

### Admin
- Approve or blacklist company registrations
- Blacklist student accounts when necessary
- View all active drives and pending applications
- Search for students and companies by name
- Dashboard with visual analytics:
  - Pie chart — distribution of students by branch
  - Bar chart — number of applications by status

---

## Tech Stack

| Layer      | Technology                          |
|------------|-------------------------------------|
| Backend    | Python, Flask                       |
| ORM        | Flask-SQLAlchemy                    |
| Database   | SQLite                              |
| Frontend   | Jinja2 HTML Templates, CSS          |
| Charts     | Matplotlib, Pandas                  |
| File I/O   | Pillow, Werkzeug                    |

---

## Project Structure

```
campushire/
├── app.py                  # Main application — routes, models, logic
├── requirements.txt        # Python dependencies
├── static/
│   ├── bg.jpg              # Background image
│   ├── style.css           # Stylesheet
│   └── uploads/            # Uploaded resumes and company logos
└── templates/
    ├── index.html          # Landing page
    ├── login.html          # Student login
    ├── register.html       # Student registration
    ├── s_dashboard.html    # Student dashboard
    ├── update.html         # Student profile update
    ├── history.html        # Application history
    ├── drives.html         # List of drives for a company
    ├── apply.html          # Drive application page
    ├── c_login.html        # Company login
    ├── c_register.html     # Company registration
    ├── c_dashboard.html    # Company dashboard
    ├── c_profile.html      # Company profile creation
    ├── create_dr.html      # Create a new drive
    ├── candidates.html     # View shortlisted/waiting candidates
    ├── update_app.html     # Update application statuses
    ├── s_app.html          # Individual application review
    ├── a_dashboard.html    # Admin dashboard
    ├── search_result.html  # Search results page
    ├── view_drive.html     # Admin view of a drive
    ├── view_app.html       # Admin view of an application
    └── message.html        # Generic status/message page
```

---

## Database Models

| Model         | Description                                                  |
|---------------|--------------------------------------------------------------|
| `User`        | Student accounts with name, email, password, and role        |
| `UProfile`    | Student academic profile — semester, branch, CGPA, resume    |
| `Company`     | Company accounts with name, email, password, and approval status |
| `CProfile`    | Company profile — logo and overview                          |
| `Drive`       | Placement drives linked to a company                         |
| `Application` | Student applications to drives with status tracking          |
| `Role`        | Roles assigned to users (admin, student, blacklisted)        |

---

## Installation & Setup

1. **Clone the repository**
   ```bash
   git clone https://github.com/your-username/campushire.git
   cd campushire
   ```

2. **Create and activate a virtual environment**
   ```bash
   python -m venv venv
   source venv/bin/activate        # On Windows: venv\Scripts\activate
   ```

3. **Install dependencies**
   ```bash
   pip install -r requirements.txt
   ```

4. **Seed the database**

   After the first run (or after the DB is created), open the SQLite database and insert the required seed data before using the app.

   ```bash
   sqlite3 instance/db.sqlite3
   ```

   Insert roles:
   ```sql
   INSERT INTO role (role_id, role_name) VALUES (1, 'admin');
   INSERT INTO role (role_id, role_name) VALUES (2, 'student');
   INSERT INTO role (role_id, role_name) VALUES (3, 'blacklisted');
   ```

   Insert the admin user:
   ```sql
   INSERT INTO user (name, email, password, role_id) VALUES ('Admin', 'admin@campushire.com', 'yourpassword', 1);
   ```

   > Replace `'yourpassword'` with a password of your choice.

5. **Run the application**
   ```bash
   python app.py
   ```

6. **Open in your browser**
   ```
   http://127.0.0.1:5000
   ```

---

## Usage

The app has three separate login portals:

| Portal    | URL          | Description                         |
|-----------|--------------|-------------------------------------|
| Student   | `/login`     | For student registration and login  |
| Company   | `/c_login`   | For company registration and login  |
| Admin     | `/login`     | Admin uses the student login portal (role-based redirect) |

---

## File Upload Notes

- **Allowed formats:** PNG, JPG, JPEG
- **Student resumes** are saved as `{user_id}_resume.{ext}`
- **Company logos** are saved as `{company_id}_logo.{ext}`
- All uploaded files are stored in the `static/uploads/` directory
