# IntelliYouth

AI-powered barangay profiling and predictive youth program recommendation system.

## Quick Start

1. Create and activate a Python virtual environment:

```powershell
python -m venv .venv
.\.venv\Scripts\activate.bat
```

2. Install dependencies:

```powershell
pip install -r requirements.txt
```

3. Configure the database:

- Preferred: MySQL/MariaDB on `127.0.0.1:3306`
- Database name: `intelliyouth_db1`
- Default user: `root`
- Default password: empty

If you want to use SQLite instead for local testing, set:

```powershell
set INTELLIYOUTH_USE_SQLITE=1
```

4. Run migrations:

```powershell
python manage.py migrate
```

5. Start the development server:

```powershell
python manage.py runserver
```

6. Open the app in your browser:

```text
http://127.0.0.1:8000
```

## Documentation

Main project documentation is in the `docs/` folder.

- HTML index: `docs/index.html`
- Markdown overview: `docs/README.md`
- Launch guide: `LAUNCH_GUIDE.md`

## What this repo contains

- `intelliyouth/` — Django project settings and URL configuration
- `core/` — main app with models, views, admin, and ML integration
- `templates/` — HTML templates
- `static/` — styles and scripts
- `ml_models/` — trained model artifacts
- `scripts/` — utility and data-import helpers

## Notes for future use

- Keep `db.sqlite3` out of version control.
- Use `.venv` for local Python dependencies.
- If you add a `settings.py` override, keep it outside version control.

## GitHub

Repository: https://github.com/Gio9163/Intelliyouth.git
