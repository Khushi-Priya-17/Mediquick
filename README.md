# MediQuick 🏥

**MediQuick** is a web-based healthcare and personal medical management application built with **Django**. It helps users and families organize appointments, track medications, and store medical records in one centralized dashboard.

---

## ✨ Key Features

- **User Authentication (`accounts`):** Secure user registration, login, and profile management.
- **Centralized Dashboard (`dashboard`):** Quick overview of upcoming appointments, active medications, and recent health records.
- **Appointment Scheduling (`appointments`):** Book, view, and manage doctor visits and medical consultations.
- **Family Health Profiles (`family`):** Manage healthcare details and schedules for multiple family members under one account.
- **Medication Tracker (`medicines`):** Keep track of prescribed medicines, dosages, and schedules.
- **Medical Records (`records`):** Store and organize medical history, prescriptions, and reports.

## 📸 Screenshots

![Dashboard Preview] <img width="1910" height="1091" alt="Screenshot 2026-12-23 073146" src="https://github.com/user-attachments/assets/1bec8dda-c5fe-4506-8e31-32cb8bea1c1d" />



---


## 🛠️ Tech Stack

- **Backend:** Python, Django
- **Frontend:** HTML5, CSS3, JavaScript (Django Templates & Static Files)
- **Database:** SQLite (`db.sqlite3`)

---

## 📁 Project Structure

```text
Mediquick/
├── accounts/        # User authentication & profile management
├── appointments/    # Doctor appointment scheduling
├── dashboard/       # Main user dashboard & overview
├── family/          # Family member profiles
├── medicines/       # Medication & prescription tracking
├── mediquick/       # Core Django project settings & URLs
├── records/         # Medical history & health records
├── static/          # CSS, JavaScript, and image assets
├── templates/       # HTML templates
├── .env.example     # Sample environment variables
├── manage.py        # Django management script
└── requirements.txt # Python dependencies
