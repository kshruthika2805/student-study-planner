# Student Study Planner (StudyFlow)

Includes student registration/login, task planning, study-time logging, weekly/monthly analytics, admin dashboard, exam-date announcements with browser notifications, and dark mode. MySQL is supported; SQLite is the default for easy local testing. Capacitor configuration is included for an Android wrapper.

## 1. Run on Windows

Open PowerShell in this folder:

```powershell
py -m venv venv
.\venv\Scripts\python.exe -m pip install -r requirements.txt
Copy-Item .env.example .env
```

Edit `.env`: set a long random `SECRET_KEY`, and set `ADMIN_EMAIL` and `ADMIN_PASSWORD` to create the first admin account. Then run:

```powershell
.\venv\Scripts\python.exe app.py
```

Open http://127.0.0.1:5000. Register a student account, or sign in with the admin credentials from `.env`.

## 2. Use MySQL

1. Create a database in MySQL Workbench:

```sql
CREATE DATABASE study_planner CHARACTER SET utf8mb4 COLLATE utf8mb4_unicode_ci;
```

2. In `.env`, set `DATABASE_URL=mysql+pymysql://YOUR_USER:YOUR_PASSWORD@localhost/study_planner` (URL-encode special characters in the password).
3. Restart the app. SQLAlchemy creates the tables automatically.

## 3. Android packaging (important)

This project is a Flask web application. The Android Capacitor wrapper cannot directly host the Flask server or connect to `localhost` on a user's phone. First deploy the Flask backend to an HTTPS host and configure the mobile frontend to use that backend, or build a dedicated mobile frontend. Do not publish the included placeholder `www` page as the finished app. For a quick local demo, run the server on your laptop and access it from a phone on the same Wi-Fi using the laptop's LAN IP; this is testing only.

## Features / limitations

- Login passwords are hashed; use HTTPS in production and change the default secret.
- Admin account is bootstrapped from environment variables on first database creation. Keep `.env` private.
- Exam alerts are browser notifications while the dashboard is open; they are not guaranteed background/push notifications. For real push notifications, add a push service and platform permissions.
- Analytics are based on study minutes logged by the student; this is not automatic device tracking.
- Student data and tasks are stored in the configured database.
