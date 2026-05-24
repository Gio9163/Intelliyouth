# IntelliYouth System - Launch & Setup Guide

## Quick Start

### 1. Prerequisites
Before launching, ensure you have:
- ✓ **MySQL Server** running on `127.0.0.1:3306`
- ✓ **Database** `intelliyouth_db1` created (empty is fine)
- ✓ **Python 3.9+** in the virtual environment (✓ installed: Python 3.9.13)

### 2. Database Setup (One-time)
If the database doesn't exist, create it:
```bash
mysql -u root -p
> CREATE DATABASE intelliyouth_db1 CHARACTER SET utf8mb4 COLLATE utf8mb4_unicode_ci;
> EXIT;
```

### 3. Launch the System

**Option A: Using the batch script (Windows)**
```bash
.\LAUNCH.bat
```

**Option B: Manual command line**
```bash
# Activate virtual environment
.\.venv\Scripts\activate.bat

# Run migrations
python manage.py migrate

# Start development server
python manage.py runserver
```

### 3.1 Optional SQLite Development Mode
If MySQL is not available locally, use SQLite for development and testing:
```bash
set INTELLIYOUTH_USE_SQLITE=1
python manage.py migrate
python manage.py runserver
```

### 4. Access the Application
Once the server starts, open your browser and go to:
```
http://127.0.0.1:8000
```

## Current System Status

### ✓ Installed Components
- Django 5.2.9
- PyMySQL 1.1.2
- scikit-learn (ML models)
- pandas & numpy (data processing)
- reportlab (PDF generation)

### Migration Chain
```
0001_initial.py
   ↓
0002_recommendations_update.py
   ↓
0003_alter_grouprecommendation_id.py  ┐
0003_program_signoff.py               ├─ Merge
   ↓                                  │
0004_merge_20251222_2344.py          ┘
```

### Database Configuration
- **Engine**: MySQL 5.7+ / MariaDB 10.4+
- **Host**: 127.0.0.1
- **Port**: 3306
- **Database**: intelliyouth_db1
- **User**: root (default)
- **Password**: (empty by default)

## Troubleshooting

### "Can't connect to MySQL server"
1. Make sure MySQL is running: `mysql --version`
2. Check database exists: `mysql -u root -e "SHOW DATABASES;"`
3. If database missing, create it as shown in section 2

### "ModuleNotFoundError: No module named 'django'"
1. Activate the virtual environment: `.\.venv\Scripts\activate.bat`
2. Install dependencies: `pip install -r requirements.txt`

### Migration errors
1. First, verify database connectivity: `python scripts/innodb_status.py`
2. Check migration status: `python manage.py showmigrations`
3. Try migration with verbose output: `python manage.py migrate --verbosity=2`

### Port 8000 already in use
Run on a different port:
```bash
python manage.py runserver 8001
```

## Key Features
- Youth profile management system
- AI-powered program recommendations
- Barangay official dashboard
- PDF reporting and analytics
- Program enrollment tracking

## Project Structure
```
manage.py                 # Django management
intelliyouth/            # Project settings
core/                    # Main app (models, views, forms)
templates/               # HTML templates
static/                  # CSS, JS, images
scripts/                 # Utility scripts
ml_models/              # Trained ML models
```

## Support
For issues or questions:
1. Check the migration log: `python manage.py showmigrations --list`
2. Verify database: `python scripts/check_engines.py`
3. Check system readiness: `python scripts/system_readiness_check.py`
