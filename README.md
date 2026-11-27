# LibraryEase — College Library Management System

A Django + SQLite working starter application based on the supplied SRS.

## Run on Windows
1. Install Python 3.10 or newer.
2. Extract the ZIP and open the `LibraryEase` folder in VS Code.
3. Open Terminal and run:

```bash
py -m venv venv
venv\Scripts\activate
pip install -r requirements.txt
python manage.py migrate
python manage.py createsuperuser
python manage.py runserver
```

4. Open http://127.0.0.1:8000
5. Sign in with the superuser account to manage the site. Add books and categories in `/admin/`.
   Public registration creates Student/Faculty accounts. To create a Librarian, use Django Admin and add a Profile with role `LIBRARIAN`.

## Included
- Registration and login/logout
- Student/faculty profiles and role-aware pages
- Book catalogue, search and category filter
- Librarian/admin book creation and editing
- Borrowing (14-day due date; maximum 3 active books per member)
- Returns and automatic late fine calculation (₹10/day)
- Reservations, transaction history and dashboard statistics

## Important notes
- This is a locally runnable academic project starter. SQLite stores data in `db.sqlite3`.
- Email reminders, online payments, QR/RFID, AI recommendations and production hosting are not connected yet; these were listed as future/optional scope in the SRS.
- Before public deployment, set a strong `SECRET_KEY`, `DEBUG=False`, configure `ALLOWED_HOSTS`, HTTPS, backups and a production database.
