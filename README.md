## Job Application Tracker API

Backend API for tracking job applications, resumes sent, and email reminders.  
Built with **Django + Django REST Framework** and **PostgreSQL** (SQLite for local dev).

### Tech stack

- **Backend**: Django 6, Django REST Framework
- **Auth**: Token authentication (`rest_framework.authtoken`)
- **Database**: PostgreSQL in production, SQLite locally
- **Deployment**: Render or Railway, `gunicorn` + `Procfile`

### Local setup

```bash
python -m venv venv
source venv/bin/activate  # Windows: venv\Scripts\activate
pip install -r requirements.txt

# Use SQLite locally
export USE_SQLITE=True
export DJANGO_DEBUG=True

python manage.py migrate
python manage.py runserver
```

The API will be available at `http://127.0.0.1:8000/api/`.

### Authentication

- **Register**: `POST /api/auth/register/`
  - Body: `{ "username": "...", "email": "...", "password": "..." }`
- **Login**: `POST /api/auth/login/`
  - Body: `{ "username": "...", "password": "..." }`
  - Returns: `{ "token": "..." }`
- Use the token in all requests:
  - Header: `Authorization: Token <token>`

### Jobs (CRUD, search, filter)

- **List jobs**: `GET /api/jobs/`
- **Create job**: `POST /api/jobs/`
  - Body:
    - `company_name` (string)
    - `role` (string)
    - `date_applied` (YYYY-MM-DD)
    - `status` (one of: `applied`, `interview`, `rejected`, `offer`)
    - `interview_date` (optional, YYYY-MM-DD)
    - `notes` (optional)
    - `resume_id` (optional, ID of uploaded resume)
- **Edit job**: `PUT/PATCH /api/jobs/<id>/`
- **Delete job**: `DELETE /api/jobs/<id>/`
- **Search**: `GET /api/jobs/?search=company-or-role`
- **Filter by status**: `GET /api/jobs/?status=applied|interview|rejected|offer`

### Dashboard

- **Summary stats**: `GET /api/dashboard/summary/`
  - Returns:
    - `total_jobs`
    - `interviews`
    - `offers`
- **Monthly graph data**: `GET /api/dashboard/monthly/`
  - Returns an array like:
    - `[{"year": 2026, "month": 2, "count": 5}, ...]`

### Resume upload

- **Upload resume**: `POST /api/resumes/` (multipart/form-data)
  - Field: `file` (PDF)
- **List resumes**: `GET /api/resumes/`
- Each job can be linked to a resume using `resume_id` when creating/updating a job.

### Email reminders

- **Trigger reminders**: `POST /api/reminders/send/`
  - Interview reminder: jobs with `status="interview"` and `interview_date` within the next 2 days.
  - Follow-up reminder: jobs with `status="applied"` and `date_applied` exactly 7 days ago.
  - Uses `EMAIL_BACKEND` (console backend by default in `settings.py`).

In production, configure a real SMTP backend via environment variables:

- `EMAIL_BACKEND`
- `DEFAULT_FROM_EMAIL`

### Deployment (Render)

This repo includes `render.yaml` and `Procfile`.

Steps:

1. Push this project to **GitHub**.
2. In Render:
   - "New +", **Blueprint**.
   - Connect your GitHub repo and pick this project.
   - Render will read `render.yaml`, create a **PostgreSQL** DB and a **Web Service**.
3. Deploy. Once live, you’ll get a URL like:
   - **Live link**: `https://your-render-app.onrender.com`
4. Update `DJANGO_ALLOWED_HOSTS` in the Render dashboard if needed.

### Deployment (Railway) – alternative

1. Push to **GitHub**.
2. In Railway:
   - Create a new project from your GitHub repo.
   - Add a **PostgreSQL** plugin.
3. Set environment variables:
   - `DJANGO_DEBUG=False`
   - `USE_SQLITE=False`
   - `DJANGO_ALLOWED_HOSTS=<your-railway-domain>`
   - `POSTGRES_DB`, `POSTGRES_USER`, `POSTGRES_PASSWORD`, `POSTGRES_HOST`, `POSTGRES_PORT`
   - `SECRET_KEY` (generate a strong value)
4. Set the start command: `gunicorn core.wsgi:application`.

Once deployed, note:

- **Live link**: (Railway URL or Render URL)
- **GitHub link**: (your GitHub repository URL)


