# Consulting Portal

A web portal and REST API for an independent R&D chemistry consultant. Lists
services, collects project inquiries, books consultations without
double-booking, and gives the consultant a dashboard to track her client
pipeline.

CPSC 4660 is a different course; this is **CPSC 3720**, University of
Lethbridge, Fall 2026. Built for a real stakeholder, Amal Omar.

## Stack

FastAPI, SQLAlchemy, SQLite, plain HTML/CSS/JavaScript, pytest.

## Setup

    python3 -m venv .venv
    source .venv/bin/activate
    pip install -r requirements.txt

## Run

    uvicorn app.main:app --reload

- Site: http://127.0.0.1:8000
- Interactive API docs: http://127.0.0.1:8000/docs

The database is created and seeded on first start with four services, six
open time slots, and one admin account. Delete `consulting.db` and restart to
reset it.

**Demo login:** `admin` / `admin123`

## Tests

    pytest -v

18 tests. `tests/unit/` calls the business rules directly with no HTTP or
database. `tests/api/` runs through the application with a fresh in-memory
database per test.

## Layout

    app/
      logic/      business rules, no FastAPI imports
      routers/    HTTP endpoints
      models.py   SQLAlchemy entities
      schemas.py  request and response shapes
    static/       four pages, stylesheet, page scripts
    tests/        unit and api
    docs/         diagrams, mockups, bug log

Business rules live in `app/logic/` rather than in the route handlers, so they
can be unit tested without going through HTTP. The routers only translate rule
exceptions into status codes.

## Known limitations

- Sessions are held in memory and are lost when the server restarts. There is
  no server-side logout.
- Password hashing is salted SHA-256 rather than bcrypt. Fine for a one-user
  local demo, not for deployment.
- `POST /inquiries` accepts an invalid email address and accepts empty strings.
  The browser form blocks both, the API does not. See BUG-02 and BUG-03 in
  `docs/bug_log.md`.
- The booking conflict check reads then writes, so simultaneous requests could
  both pass it. The uniqueness constraint on `slot_id` keeps the data correct
  but would surface as a 500 rather than a 409.

## Documentation

- `docs/diagrams/` use case, class, sequence and architecture diagrams
- `docs/mockups/` interface screenshots
- `docs/bug_log.md` defects and design notes