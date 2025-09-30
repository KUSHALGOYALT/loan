## Land & Loan Approval Backend (Django + DRF)

### Quickstart

1. Create venv and install deps:

```bash
python3 -m venv .venv && source .venv/bin/activate
python -m pip install --upgrade pip
pip install -r requirements.txt
```

2. Run migrations and start server:

```bash
python manage.py migrate
python manage.py runserver
```

3. API Endpoints (base `/api/`):
- `GET/POST /api/projects/`
- `GET /api/projects/{id}/blocks/`
- `POST /api/rulebucket/{department_id}/evaluate/` body: `{ "project_id": number }`
- `POST /api/loan-requests/{id}/approve/`

### PostgreSQL (optional)
Set env vars to switch from SQLite to PostgreSQL:

```bash
export POSTGRES_DB=yourdb
export POSTGRES_USER=youruser
export POSTGRES_PASSWORD=yourpass
export POSTGRES_HOST=localhost
export POSTGRES_PORT=5432
```

### Notes
- GeoJSON parser extracts FeatureCollection → Blocks with geometry
- Add more serializers/viewsets for remaining models as needed.

