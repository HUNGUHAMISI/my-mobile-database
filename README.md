# My Mobile Database — Student Management

A mobile-first student records portal built with **Python + Flask + ZODB**, with an **Android Java WebView** wrapper. The same responsive web interface works on mobile browsers and inside the Android app.

## Features
- Admin login (password hash stored in environment configuration, not in source code).
- Responsive dashboard and student list.
- Add, edit, delete and search student records.
- CSV export.
- ZODB persistent file database (`server/data.fs` is created automatically).
- JSON endpoint (`/api/students`) protected by admin login.
- Health endpoint (`/health`) for deployment checks.
- Android WebView starter project.
- CSRF checks on form submissions and secure cookie options for HTTPS deployments.

## Project structure
```text
my-mobile-database/
├── server/
│   ├── app.py
│   ├── database.py
│   ├── requirements.txt
│   ├── .env.example
│   ├── Dockerfile
│   ├── Procfile
│   ├── static/{style.css,app.js}
│   └── templates/{base.html,login.html,index.html,student_form.html}
└── mobile-app/
    ├── settings.gradle
    ├── build.gradle
    ├── app/build.gradle
    └── app/src/main/...
```

## 1. Run the Flask server locally (Windows PowerShell)
```powershell
cd my-mobile-database\server
py -m venv .venv
.\.venv\Scripts\Activate.ps1
pip install -r requirements.txt
```
Create a password hash:
```powershell
py -c "from werkzeug.security import generate_password_hash; print(generate_password_hash('Choose-A-Strong-Password'))"
```
Copy `server/.env.example` to `server/.env`, then set `ADMIN_USERNAME`, `ADMIN_PASSWORD_HASH`, and a long random `SECRET_KEY`. PowerShell does not automatically load `.env`; set variables in the current terminal, for example:
```powershell
$env:ADMIN_USERNAME="admin"
$env:ADMIN_PASSWORD_HASH="PASTE_HASH_HERE"
$env:SECRET_KEY="replace-with-a-long-random-secret"
$env:COOKIE_SECURE="false"
py app.py
```
Open `http://127.0.0.1:5000`. The app refuses login until a password hash is configured.

## 2. Access from a phone on the same Wi-Fi
Find the computer's private IPv4 address using `ipconfig`, then open `http://COMPUTER-IP:5000` on the phone. Allow Python through the Windows firewall only on a trusted private network. This is for local testing only; do not send real student records over plain HTTP.

## 3. Online deployment
Deploy the `server` folder to a Python host that supports persistent disk storage. Configure:
- `SECRET_KEY`: long random secret.
- `ADMIN_USERNAME`: administrator username.
- `ADMIN_PASSWORD_HASH`: Werkzeug hash generated above.
- `COOKIE_SECURE=true` when HTTPS is enabled.
- `ZODB_FILE`: path on the host's persistent disk, e.g. `/persistent-data/data.fs`.
- `PORT`: normally supplied by the host.

Use the included Dockerfile or Procfile as a starting point. Attach a persistent volume to `/persistent-data`. Keep **one Gunicorn worker** for this single-file ZODB configuration; do not run multiple app instances/workers against the same `data.fs`. Back up the ZODB file regularly and test restore procedures. For larger multi-user deployments, migrate to a server database such as PostgreSQL.

## 4. Build Android APK
See `mobile-app/README.md`. Android Studio and Android SDK are required. Set the real HTTPS server URL and allowed host in `MainActivity.java`, then use **Build > Build APK(s)**. The generated APK will be in `mobile-app/app/build/outputs/apk/debug/`. This source ZIP does not contain a compiled APK because the Android build toolchain is not available in this package-generation environment.

## 5. Important student-data safeguards
- Use HTTPS for any online access.
- Change all example secrets and configure a strong admin password.
- Limit administrator access to authorized staff.
- Collect only necessary student information; follow your institution's privacy and retention rules.
- Back up data securely; never publish `data.fs`, `.env`, or password hashes.
- The starter app is a foundation, not a full institutional student information system. Add roles, audit trails, backup automation and stronger operational monitoring before production use.

## Troubleshooting
- **Cannot log in:** check `ADMIN_USERNAME` and that `ADMIN_PASSWORD_HASH` is a valid Werkzeug hash.
- **ZODB permission error:** ensure the process can write to the directory containing `data.fs`.
- **Phone cannot connect on Wi-Fi:** ensure both devices share the same network, use the computer's LAN IP, and allow the Flask port through the private-network firewall.
- **Android shows blank page:** verify the HTTPS URL, certificate, deployed server status, and allowed host in `MainActivity.java`.
