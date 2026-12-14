import logging
import uuid
import bcrypt
from sqlalchemy import create_engine
from sqlalchemy.orm import declarative_base, sessionmaker, Session
from server.config import settings

logger = logging.getLogger(__name__)

connect_args = {}
if settings.DATABASE_URL.startswith("sqlite"):
    connect_args["check_same_thread"] = False

engine = create_engine(
    settings.DATABASE_URL,
    connect_args=connect_args,
    pool_pre_ping=True,
)

SessionLocal = sessionmaker(autocommit=False, autoflush=False, bind=engine)
Base = declarative_base()


def get_db():
    """Dependency that provides a SQLAlchemy database session."""
    db = SessionLocal()
    try:
        yield db
    finally:
        db.close()


def _hash_password(password: str) -> str:
    """Helper to hash password with bcrypt directly."""
    pwd_bytes = password.encode("utf-8")[:72]
    salt = bcrypt.gensalt()
    return bcrypt.hashpw(pwd_bytes, salt).decode("utf-8")


def init_db():
    """Create all database tables."""
    # Import all models to ensure they register with Base.metadata
    from server.models.user import User  # noqa: F401

    Base.metadata.create_all(bind=engine)
    logger.info("Database tables initialized.")


def seed_data(db: Session):
    """Seed initial accounts for testing and QA (idempotent)."""
    from server.models.user import User

    users_to_seed = [
        {
            "email": "test@example.com",
            "password": "testpassword",
            "name": "Test Patient",
            "role": "patient",
            "phone": "555-0101",
            "specialization": None,
        },
        {
            "email": "doctor@hospital.com",
            "password": "doctorpassword",
            "name": "Dr. Sarah Johnson",
            "role": "doctor",
            "phone": "555-0102",
            "specialization": "Cardiology",
        },
        {
            "email": "doctor@example.com",
            "password": "testpassword",
            "name": "Dr. John Smith",
            "role": "doctor",
            "phone": "555-0103",
            "specialization": "General Medicine",
        },
        {
            "email": "admin@example.com",
            "password": "adminpassword",
            "name": "Hospital Admin",
            "role": "admin",
            "phone": "555-0100",
            "specialization": None,
        },
    ]

    for user_data in users_to_seed:
        existing = db.query(User).filter(User.email == user_data["email"]).first()
        if not existing:
            new_user = User(
                id=str(uuid.uuid4()),
                email=user_data["email"],
                hashed_password=_hash_password(user_data["password"]),
                name=user_data["name"],
                role=user_data["role"],
                phone=user_data["phone"],
                specialization=user_data["specialization"],
                is_active=True,
                is_verified=True,
            )
            db.add(new_user)
            try:
                db.commit()
            except Exception as e:
                db.rollback()
                logger.warning(f"Error seeding user {user_data['email']}: {e}")
