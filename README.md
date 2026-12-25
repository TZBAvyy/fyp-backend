# fyp-backend

A small REST API built with FastAPI, SQLAlchemy and MySQL.

## Run with Docker

```bash
cp .env.example .env      # then change the passwords
docker compose up --build
```

- API: http://localhost:8000
- Interactive docs: http://localhost:8000/docs

Migrations are applied each time the API container starts. Use
`docker compose down` to stop, or `docker compose down -v` to also delete the
database data.

MySQL only reads the user, passwords and database name the first time it starts.
To change them later, delete the data with `docker compose down -v` first.

## Run the API locally

```bash
python -m venv .venv
source .venv/bin/activate      # Windows: .venv\Scripts\activate
pip install -r requirements-dev.txt

docker compose up -d --wait db # only MySQL runs in Docker
alembic upgrade head
uvicorn app.main:app --reload
```

## Tests

```bash
python -m pytest
```

Tests use an in-memory SQLite database, so MySQL does not need to be running.

## Project structure

```
app/
  main.py          creates the FastAPI app
  config.py        settings from environment variables / .env
  schemas.py       Pydantic schemas (request and response bodies)
  routers/         API endpoints
  db/              database files
    database.py    database connection and session
    models.py      SQLAlchemy models (database tables)
alembic/versions/  database migrations
tests/
```

`Item` is an example resource. Copy its pattern for your own tables, then remove it.

## Changing the database

After editing `app/models.py`, with MySQL running and your virtual environment active:

```bash
alembic upgrade head
alembic revision --autogenerate -m "describe the change"
alembic upgrade head
```

Check the generated file in `alembic/versions/` before applying it.
