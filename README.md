# TeamBoard

TeamBoard is a B2B Knowledge Base API backend. Customer companies can integrate it into helpdesks, onboarding tools, developer portals, and chatbots to fetch technical Q&A results.

This backend is built to satisfy three core product goals:

- Company onboarding: register companies and issue credentials (`api_key`) for API access.
- Knowledge-base search: allow authenticated companies to query Q&A entries by keyword and log every query for analytics.
- Admin visibility: provide usage summaries such as total query volume and top search terms.

Tech stack: Django + DRF, JWT auth, and PostgreSQL (via Docker).

## Prerequisites

- Python 3.12+
- Docker and Docker Compose
- A `.env` file at the repository root

## Environment Setup

Create a `.env` file in the project root with your database credentials and Django settings.

Example:

```env
DB_NAME=team_board
DB_USER=team_board_user
DB_PASSWORD=change-me
DB_HOST=localhost
DB_PORT=5432
```

If you need a starting point, copy from `.env.example`.

## Database Setup

Choose one of the following approaches.

### Option A: PostgreSQL via Docker (recommended)

Start PostgreSQL with Docker Compose from the repository root:

```bash
docker compose up -d db
```

If your Docker installation only supports the legacy command, use:

```bash
docker-compose up -d db
```

The database container reads credentials from `.env`, so you only need to change values in one place.

If port `5432` is already in use on your machine, change host port mapping in `docker-compose.yml` and use the same value in `.env`:

```env
DB_PORT=5433
```

### Option B: Local PostgreSQL via pgAdmin

You can also use a local PostgreSQL instance (without Docker) and create/manage the database in pgAdmin.

1. Install PostgreSQL and pgAdmin locally.
2. In pgAdmin, create a database user (or use an existing one).
3. In pgAdmin, create a database (example: `team_board_db`).
4. Update `.env` to point to your local PostgreSQL instance:

```env
DB_NAME=team_board_db
DB_USER=postgres
DB_PASSWORD=your_password
DB_HOST=localhost
DB_PORT=5432
```

Important: use either Docker PostgreSQL or local PostgreSQL for the app at one time by keeping `.env` aligned with the instance you want to use.

## Install Dependencies

Create and activate a virtual environment, then install the pinned dependencies:

```bash
python -m venv .venv
source .venv/bin/activate
pip install -r requirements.txt
```

## Apply Migrations

Run migrations from the Django project directory:

```bash
cd team_board
python manage.py migrate
```

## Run the Server

Start the development server from the Django project directory:

```bash
cd team_board
python manage.py runserver
```

## Seed KB Entries

You can seed knowledge-base entries through the Django shell.

```bash
cd team_board
python manage.py shell
```

Then run:

```python
from api.models import KBEntry

KBEntry.objects.bulk_create([
    KBEntry(question='How do I reset my password?', answer='Use the reset password link on the login page.', category='general'),
    KBEntry(question='Where is the API documentation?', answer='Check the internal docs portal for the latest API reference.', category='api'),
    KBEntry(question='How do I connect to the database?', answer='Use the credentials from .env and the PostgreSQL container started by Docker Compose.', category='database'),
    KBEntry(question='How do I authenticate requests?', answer='Call /auth/login/ to get a JWT access token and send it as Bearer token in Authorization header.', category='api'),
    KBEntry(question='How can I onboard a new company?', answer='Use /auth/register/ with username, password, and company_name to create the account and company profile.', category='general'),
    KBEntry(question='Which endpoint is used for KB search?', answer='Use /kb/query/ with the search key in request body to fetch matching entries.', category='api'),
    KBEntry(question='Can I run PostgreSQL without local install?', answer='Yes, run docker compose up -d db and use env variables for connection settings.', category='database'),
    KBEntry(question='How are queries tracked?', answer='Each search request creates a QueryLog record with search_term and results_count.', category='framework'),
    KBEntry(question='Who can access usage summary?', answer='Only admin role users can call /admin/usage-summary/ successfully.', category='general'),
    KBEntry(question='What if no KB result is found?', answer='The API still returns search and count fields, and count becomes 0 with an empty results list.', category='framework'),
])
```

## API Overview

The backend exposes four endpoints:

- `POST /auth/register/`
- `POST /auth/login/`
- `POST /kb/query/`
- `GET /admin/usage-summary/`

## Postman Collection

A ready-to-use Postman collection is included in the repository:

- `postman/TeamBoard.postman_collection.json`

### How to use

1. Open Postman.
2. Click Import.
3. Select `postman/TeamBoard.postman_collection.json` from this project.
4. Update request base URL if needed (default local server is typically `http://127.0.0.1:8000`).
5. Run `POST /auth/register/` or `POST /auth/login/` first to get a JWT access token.
6. For protected endpoints, add header `Authorization: Bearer <your_access_token>`.

Tip: If your app is running on a different host/port, update the URL in each request or create a Postman environment variable (for example, `base_url`) and reuse it across requests.

## Decisions Taken

- `get_or_create` is used in the user post-save signal so company profile creation is idempotent and does not fail if the profile already exists.
- Register and login are public endpoints with empty authentication and permission classes, while the rest of the API uses the global JWT + authenticated defaults.
- The auth responses return the company data the client needs immediately after signup or login, including `company_name` and `api_key`.
- Request validation and response shaping are implemented with DRF serializers for register, login, KB query, and usage summary endpoints.
- Common response and validation logic is shared in helper functions in `api/views.py` to reduce repeated code in endpoint handlers.

## Notes

- Django reads database settings from environment variables loaded from `.env`.
- PostgreSQL is provided by Docker Compose, so you do not need to install Postgres locally.