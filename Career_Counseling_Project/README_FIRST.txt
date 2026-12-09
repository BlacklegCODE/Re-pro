# Career Counseling Platform — Junior Handover Package

This archive contains the project source code and a draft user/developer manual. It has been cleaned for sharing: local virtual environments, the private `.env`, the original database dump, and user-uploaded media have been excluded. Credentials found in the source configuration have been replaced with environment-variable lookups.

## Before you start
1. Install Python (the original project environment used Python 3.12; validate dependency compatibility on your machine).
2. Install MySQL Server 8.x. MySQL Workbench alone is not a database server.
3. Create a local database named `careerdb` and a local database user.
4. Copy `.env.example` to `.env` and fill in your own values. Never share `.env`.
5. Create and activate a virtual environment, then install `requirements.txt`.
6. Run `python manage.py showmigrations` and `python manage.py migrate`.
7. Create an administrator using `python manage.py createsuperuser`.
8. Run `python manage.py runserver` and open http://127.0.0.1:8000/.

Example Windows commands (run from the folder containing `manage.py`):

```bat
py -m venv .venv
.venv\Scripts\activate
python -m pip install --upgrade pip
pip install -r requirements.txt
python manage.py showmigrations
python manage.py migrate
python manage.py createsuperuser
python manage.py runserver
```

## Important database note
The original `careerdb.sql` backup was intentionally not included because it contains existing account/user data and should not be distributed to juniors. Migrations create the database schema, but they do not necessarily populate the domain/question/course content needed for a complete demonstration. A maintainer should prepare and review a separate sanitized demo-data fixture or add required content through Django admin.

## API integrations
Gemini chatbot, Google OAuth and SerpApi job search require credentials. Add them to `.env` only if you have permission to use those services. Empty credentials mean those integrations may not work. The project should be tested after configuration.

## Important
This is a sanitized source handover package, not a guaranteed one-click runnable build. The manual is explicitly marked DRAFT. Verify migrations, seed data, dependencies and every feature on a clean computer before calling it production-ready.
