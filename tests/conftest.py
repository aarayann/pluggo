import os

from dotenv import load_dotenv
from sqlalchemy.engine import make_url

load_dotenv()

test_url = os.getenv("TEST_DATABASE_URL")
dev_url = os.getenv("DATABASE_URL")

if not test_url or not dev_url:
    raise RuntimeError("Database URLs are missing")

if make_url(test_url).host == make_url(dev_url).host:
    raise RuntimeError("Test and development hosts must differ")

os.environ["DATABASE_URL"] = test_url



import pytest
from datetime import UTC, datetime, timedelta
from decimal import Decimal

from fastapi.testclient import TestClient
from sqlalchemy import text

from app.db import Base, SessionLocal, engine
from app.main import app
from app.models import (
    User, Role, Vehicle, Connector,
    Station, ChargingPoint
)
from app.security import create_access_token, hash_password



@pytest.fixture(scope="session", autouse=True)
def tables():
    Base.metadata.drop_all(engine)
    Base.metadata.create_all(engine)
    yield
    Base.metadata.drop_all(engine)


@pytest.fixture(autouse=True)
def clean_tables():
    yield

    names = ", ".join(
        table.name for table in Base.metadata.sorted_tables
    )

    with engine.begin() as conn:
        conn.execute(
            text(f"TRUNCATE {names} RESTART IDENTITY CASCADE")
        )


@pytest.fixture
def db():
    with SessionLocal() as session:
        yield session




def make_user(db, email, role=Role.DRIVER):
    user = User(
        email=email,
        password_hash=hash_password("Str0ngPass!"),
        role=role
    )
    db.add(user)
    db.commit()
    return user


@pytest.fixture
def driver(db):
    return make_user(db, "driver@example.com")


@pytest.fixture
def other_driver(db):
    return make_user(db, "other@example.com")


@pytest.fixture
def admin(db):
    return make_user(db, "admin@example.com", Role.ADMIN)




@pytest.fixture
def client_for():
    def make(user):
        return TestClient(
            app,
            headers={
                "Authorization": f"Bearer {create_access_token(user.id)}"
            }
        )

    return make




@pytest.fixture
def vehicle(db, driver):
    v = Vehicle(
        owner_id=driver.id,
        registration_label="UP16AB1234",
        connector_type=Connector.CCS2
    )
    db.add(v)
    db.commit()
    return v


@pytest.fixture
def point(db):
    station = Station(
        name="Test Hub",
        address="Sector 62",
        city="Noida"
    )
    db.add(station)
    db.flush()

    p = ChargingPoint(
        station_id=station.id,
        code="P1",
        connector_type=Connector.CCS2,
        power_kw=Decimal("60.00")
    )
    db.add(p)
    db.commit()
    return p



@pytest.fixture
def slot():
    start = datetime.now(UTC) + timedelta(days=1)
    end = start + timedelta(minutes=60)

    return start, end


