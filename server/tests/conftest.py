import pytest
from fastapi.testclient import TestClient
from sqlalchemy import create_engine
from sqlalchemy.orm import sessionmaker
from sqlalchemy.pool import StaticPool

from server.database import Base, get_db, seed_data
from server.main import app
from server.services.auth import create_access_token

# Test database engine using SQLite in-memory with StaticPool
TEST_DATABASE_URL = "sqlite:///:memory:"
test_engine = create_engine(
    TEST_DATABASE_URL,
    connect_args={"check_same_thread": False},
    poolclass=StaticPool,
)
TestingSessionLocal = sessionmaker(autocommit=False, autoflush=False, bind=test_engine)


@pytest.fixture(scope="session", autouse=True)
def setup_test_database():
    """Create all tables in the in-memory test database and seed initial users."""
    from server.models.user import User  # noqa: F401

    Base.metadata.create_all(bind=test_engine)
    db = TestingSessionLocal()
    seed_data(db)
    db.close()
    yield
    Base.metadata.drop_all(bind=test_engine)


@pytest.fixture
def db_session():
    """Provide a transactional database session for tests."""
    session = TestingSessionLocal()
    try:
        yield session
    finally:
        session.close()


@pytest.fixture
def client(db_session):
    """Provide a TestClient with database dependency override."""

    def override_get_db():
        try:
            yield db_session
        finally:
            pass

    app.dependency_overrides[get_db] = override_get_db
    with TestClient(app) as c:
        yield c
    app.dependency_overrides.clear()


@pytest.fixture
def doctor_token():
    """Generate a valid JWT token for a doctor."""
    return create_access_token(
        data={
            "sub": "doctor@hospital.com",
            "role": "doctor",
            "name": "Dr. Sarah Johnson",
        }
    )


@pytest.fixture
def patient_token():
    """Generate a valid JWT token for a patient."""
    return create_access_token(
        data={
            "sub": "test@example.com",
            "role": "patient",
            "name": "Test Patient",
        }
    )


@pytest.fixture
def admin_token():
    """Generate a valid JWT token for an admin."""
    return create_access_token(
        data={
            "sub": "admin@example.com",
            "role": "admin",
            "name": "Hospital Admin",
        }
    )


@pytest.fixture
def doctor_headers(doctor_token):
    return {"Authorization": f"Bearer {doctor_token}"}


@pytest.fixture
def patient_headers(patient_token):
    return {"Authorization": f"Bearer {patient_token}"}


@pytest.fixture
def admin_headers(admin_token):
    return {"Authorization": f"Bearer {admin_token}"}
