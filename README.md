# Civic System

A Flask-based digital public service platform that enables citizens to access public services, submit applications online, track application progress, and communicate with administrators through a centralized portal.

## Live Demo

The Civic System is deployed and accessible online.

- **Live Application:** [https://civic-system-w7ra.onrender.com](https://civic-system-w7ra.onrender.com)

## Features

- **User Authentication:** Citizen registration, login, logout, and password reset.
- **Citizen Dashboard:** Personalized dashboard with application summaries and account information.
- **Public Services:** Browse services, application options, requirements, eligibility, fees, and processing periods.
- **Online Applications:** Submit service applications and receive unique reference numbers.
- **Application Tracking:** Monitor application status and view administrative remarks.
- **Notifications:** Receive updates on application and support-request activities.
- **Support System:** Submit support requests and follow up on responses.
- **Admin Dashboard:** Manage applications, citizens, and support requests.
- **Citizen Management:** View, edit, activate, deactivate, and anonymize citizen accounts.
- **Application Management:** Filter applications, update statuses, and provide administrative remarks.
- **Role-Based Access Control:** Separate citizen and administrator functionality.

## Available Services

- Business Permits
- Building Plan Approval
- Public Health Services
- Fire Safety Services
- Waste Management
- Market Services

## Technology Stack

- **Backend:** Python, Flask
- **Database:** SQLAlchemy, SQLite (local development)
- **Migrations:** Flask-Migrate, Alembic
- **Authentication:** Flask-Login
- **Forms & Validation:** Flask-WTF, WTForms
- **Security:** Flask-Limiter, CSRF Protection
- **Frontend:** HTML5, CSS3, Bootstrap 5, JavaScript
- **Icons:** Bootstrap Icons
- **Testing:** Pytest

## Project Structure

```text
Civic_system/
├── app/
│   ├── forms/
│   ├── models/
│   ├── routes/
│   ├── services/
│   ├── static/
│   └── templates/
├── migrations/
├── scripts/
│   └── seed_services.py
├── tests/
├── .env.example.template
├── config.py
├── requirements.txt
├── run.py
└── README.md
```

## Installation and Setup

### 1. Clone the repository

```bash
git clone https://github.com/harizonelopez/Civic_system.git
cd Civic_system
```

### 2. Create and activate a virtual environment

```bash
python -m venv .venv
```

Windows (Git Bash):

```bash
source .venv/Scripts/activate
```

Linux/macOS:

```bash
source .venv/bin/activate
```

### 3. Install dependencies

```bash
pip install -r requirements.txt
```

Install pytest if it is not included:

```bash
pip install pytest
```

### 4. Configure environment variables

Copy the example environment file:

```bash
cp .env.example.template .env
```

Configure your `.env` file:

```env
SECRET_KEY=your-secret-key
DATABASE_URL=sqlite:///civic_system.db
```

Generate a secure secret key using:

```bash
python -c "import secrets; print(secrets.token_hex(32))"
```

### 5. Apply database migrations

```bash
python -m flask --app run.py db upgrade
```

### 6. Seed public services

```bash
python scripts/seed_services.py
```

### 7. Run the application

```bash
python -m flask --app run.py run --debug
```

Open your browser at:

```text
http://127.0.0.1:5000
```

## Running Tests

Run the complete automated test suite:

```bash
pytest -v
```

Run an individual test module:

```bash
pytest tests/test_auth.py -v
```

The test suite uses an isolated in-memory SQLite database to avoid modifying the development database.

**Current test status:** 52 tests passing.

## Security

The application incorporates:

- Password hashing.
- Authentication and role-based authorization.
- CSRF protection.
- Request rate limiting.
- Form validation.
- Application ownership checks.
- Environment-based configuration.

 >Never commit `.env` files, secret keys, or database credentials to version control.

## Author

**GitHub:** [@harizonelopez](https://github.com/harizonelopez)
