# Pluggo — EV Charging Reservation API

Pluggo is a RESTful backend for discovering EV charging stations, checking charger availability and reserving charging slots without double bookings.

Built with FastAPI and PostgreSQL, the project focuses on database consistency, concurrency control, secure authentication and maintainable backend architecture.

## Features

- JWT authentication with access and refresh tokens.
- Role-based access control (Driver and Admin).
- Vehicle management with ownership protection.
- Charging station discovery, search and pagination.
- Admin APIs for managing stations and charging points.
- Time-based charger availability with connector compatibility.
- Concurrency-safe reservations using database row locking.
- Reservation cancellation and status management.
- 20 passing automated integration and concurrency tests.

## Tech Stack

| Technology | Purpose |
|---|---|
| Python 3.12 | Programming language |
| FastAPI | REST API framework |
| PostgreSQL (Neon) | Relational database |
| SQLAlchemy | ORM and database operations |
| Alembic | Database migrations |
| Pydantic | Data validation |
| JWT & Argon2 | Authentication and password security |
| Pytest | Automated testing |
| Postman | API development and manual testing |

## Project Architecture

```text
pluggo/
├── app/
│   ├── routers/       # API endpoints
│   ├── services/      # Business logic
│   ├── models.py      # Database models
│   ├── schemas.py     # Request and response validation
│   ├── selectors.py   # Reusable database queries
│   ├── security.py    # Authentication utilities
│   ├── deps.py        # Dependency injection
│   ├── config.py      # Application settings
│   ├── db.py          # Database configuration
│   ├── seed.py        # Demo data
│   └── main.py        # Application entry point
├── alembic/           # Database migrations
├── tests/             # Automated tests
└── requirements.txt
```

## Handling Concurrent Reservations

A key engineering challenge in Pluggo is preventing double bookings when multiple users attempt to reserve the same charging point simultaneously.

The reservation service uses PostgreSQL row-level locking (`SELECT FOR UPDATE`) within database transactions.

- Charging point locks prevent overlapping reservations by competing drivers.
- User locks prevent simultaneous overlapping bookings across different chargers.
- Availability is rechecked inside the transaction before creating a reservation.
- Conflicting requests return `409 Conflict`.

Both concurrency scenarios are verified through automated tests involving parallel requests.

## API Overview

All endpoints are prefixed with `/api/v1`.

| Method | Endpoint | Description |
|---|---|---|
| POST | `/auth/register` | Register a user |
| POST | `/auth/token` | Authenticate |
| POST | `/auth/refresh` | Refresh access token |
| GET | `/auth/me` | Current user |
| GET, POST | `/vehicles` | List or create vehicles |
| GET, PATCH, DELETE | `/vehicles/{id}` | Manage a vehicle |
| GET | `/stations` | Discover charging stations |
| GET | `/stations/{id}` | Station details |
| GET | `/availability` | Find available chargers |
| GET, POST | `/reservations` | List or create reservations |
| GET | `/reservations/{id}` | Reservation details |
| POST | `/reservations/{id}/cancel` | Cancel a reservation |
| POST | `/admin/stations` | Create a station |
| POST | `/admin/stations/{id}/points` | Add a charger |
| PATCH | `/admin/points/{id}` | Update charger status |
| GET | `/health` | Health check |

## Local Setup

Clone the repository and navigate into the project directory.

```bash
python -m venv .venv
source .venv/bin/activate
pip install -r requirements.txt
```

Create a `.env` file:

```env
DATABASE_URL=your_postgresql_connection_string
TEST_DATABASE_URL=your_test_database_connection_string
SECRET_KEY=your_secret_key
```

Apply database migrations and populate demo data:

```bash
alembic upgrade head
python -m app.seed
```

Start the development server:

```bash
uvicorn app.main:app --reload
```

API documentation: `http://127.0.0.1:8000/docs`

To promote a registered user to admin:

```bash
python -m app.make_admin user@example.com
```

## Testing

```bash
python -m pytest -v
```

| Test category | Tests |
|---|---:|
| Authentication and security | 5 |
| Vehicle management | 2 |
| Stations and availability | 4 |
| Reservations and cancellation | 7 |
| Concurrency | 2 |
| **Total passing** | **20** |

Tests use a separate PostgreSQL database to ensure isolation. Never configure the test database URL to point to a development or production database.

## Design Decisions

- Layered architecture to separate HTTP handling, business logic and database queries.
- Database transactions and row-level locking instead of introducing distributed locking infrastructure.
- Timezone-aware timestamps and shared reservation validation.
- Soft cancellation to preserve reservation history.
- Separate development, testing and production database environments.

## For later:

- Automatic expiration of unattended reservations.
- Charging session start and stop tracking.
- Dynamic pricing, billing and invoice generation.
- Duplicate station prevention.
- Operator dashboard and station management.
- Notifications, rate limiting and observability.
- CI/CD and expanded test coverage.

