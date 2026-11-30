# Hostel Management System

A web-based hostel management application developed using
Python, Django and MySQL for St. Xavier's Men's Hostel,
Ahmedabad.

The system provides separate interfaces for students,
the Rector, the Assistant Rector and the administrator.
It helps manage student registrations, room allocations,
leave applications, complaints and hostel notices.

## Features

### Student
- Submit hostel registration applications.
- View profile and room allocation details.
- Submit leave applications and check their status.
- Submit complaints and view staff responses.
- View hostel notices.

### Rector
- Review and approve or reject student registrations.
- Add and update hostel rooms.
- Allocate rooms and beds to active students.
- Review and process leave applications.
- Manage student complaints and responses.
- Publish and deactivate hostel notices.

### Assistant Rector
- Publish and deactivate hostel notices.

### Administrator
- Manage user accounts and student/staff profiles
  through the Django administration panel.

## Technology Stack

- Python 3.14
- Django 6.1
- MySQL 8.4
- MySQL Connector/Python
- HTML5
- CSS3
- JavaScript

## Screenshots

### Homepage
![Homepage](screenshots/01-homepage.png)

### Student Dashboard
![Student Dashboard](screenshots/05-student-dashboard.png)

### Room Management
![Room Management](screenshots/09-room-management.png)

### Leave Management
![Leave Management](screenshots/10-rector-leave.png)

### Complaint Management
![Complaint Management](screenshots/11-rector-complaints.png)

### Notice Management
![Notice Management](screenshots/12-notice-management.png)

## Project Structure

```text
hostel-management-system/
│
├── accounts/              # Users, students and staff
├── rooms/                 # Room management and allocation
├── attendance/            # Attendance models
├── leave_management/      # Leave applications
├── complaints/            # Complaint management
├── notices/               # Hostel notices
├── fees/                  # Fee models
├── core/                  # Main pages and dashboards
├── config/                # Django configuration
│
├── screenshots/           # Application screenshots
├── scripts/               # Utility scripts
├── .github/               # GitHub Actions workflow
│
├── .env.example
├── .gitignore
├── manage.py
├── requirements.txt
└── README.md
```

## Installation and Setup

### Requirements

- Python 3.14
- MySQL Server 8.4
- Git

### 1. Clone the repository

```bash
git clone https://github.com/bhavesh-chandpa/hostel-management-system.git
cd hostel-management-system
```

### 2. Create a virtual environment

```powershell
py -3.14 -m venv .venv
.\.venv\Scripts\Activate.ps1
```

### 3. Install dependencies

```powershell
python -m pip install --upgrade pip
python -m pip install -r requirements.txt
```

### 4. Create the MySQL database

Open MySQL Workbench and connect to your MySQL Server.

Execute the following SQL as a MySQL administrator:

```sql
CREATE DATABASE hostel_management
CHARACTER SET utf8mb4
COLLATE utf8mb4_unicode_ci;

CREATE USER 'hostel_app'@'127.0.0.1'
IDENTIFIED BY 'choose-a-strong-password';

GRANT ALL PRIVILEGES ON hostel_management.*
TO 'hostel_app'@'127.0.0.1';

FLUSH PRIVILEGES;
```

Use your own secure database password.

### 5. Configure environment variables

Create your local environment file:

```powershell
Copy-Item .env.example .env
```

Open `.env` and update the database credentials and Django secret key.

Generate a secret key using:

```powershell
python -c "import secrets; print(secrets.token_urlsafe(50))"
```

Paste the generated value into `SECRET_KEY` in `.env`.

The default MySQL port in `.env.example` is `3306`. Change `DB_PORT` to `3307` if your MySQL Server uses that port.

Keep `.env` private. Do not upload it to GitHub.

### 6. Apply database migrations

```powershell
python manage.py check
python manage.py migrate
```

### 7. Add sample data

To create demonstration accounts and sample records:

```powershell
python manage.py seed_demo
```

### 8. Run the application

```powershell
python manage.py runserver
```

Open the application at:

http://127.0.0.1:8000/

## Demo Accounts

The following accounts are created by the `seed_demo` command.

| Role | Username | Password |
|---|---|---|
| Rector | demo.rector | DemoRector@123 |
| Assistant Rector | demo.assistant | DemoAssistant@123 |
| Student | demo.student | DemoStudent@123 |

These credentials are intended for local demonstration only.

## Database

The application uses a custom Django User model and MySQL tables for students, staff, rooms, room allocations, attendance, leave applications, complaints, notices, fee structures and payments.

## Current Scope

The current application includes room management and allocation, leave management, complaint management and notices.

Attendance and fee models are included, but their complete management workflows have not yet been implemented.

## Future Improvements

- Attendance management.
- Fee collection and payment records.
- Downloadable payment receipts.
- Email notifications.
- Room-change request workflow.

## Repository

GitHub: https://github.com/bhavesh-chandpa/hostel-management-system