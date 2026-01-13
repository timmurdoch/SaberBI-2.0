"""
Database initialization script.
Creates all tables and sets up PostGIS extension.
"""
import sys
from sqlalchemy import text
from app.database import engine, Base
from app.models.user import User, PasswordHistory, RevokedToken
from app.models.facility import SportsFacility
from app.models.datasource import DataSource
from app.models.dashboard import Dashboard, DashboardChart
from app.models.meshblock import MeshBlock
from app.models.catchment import CatchmentResult
from config.settings import settings
import logging

logging.basicConfig(level=logging.INFO)
logger = logging.getLogger(__name__)


def init_database():
    """Initialize database with PostGIS extension and create tables."""

    logger.info("Initializing database...")

    try:
        # Create PostGIS extension
        with engine.connect() as conn:
            logger.info("Creating PostGIS extension...")
            conn.execute(text("CREATE EXTENSION IF NOT EXISTS postgis;"))
            conn.execute(text("CREATE EXTENSION IF NOT EXISTS postgis_topology;"))
            conn.commit()
            logger.info("PostGIS extension created successfully")

        # Create all tables
        logger.info("Creating database tables...")
        Base.metadata.create_all(bind=engine)
        logger.info("Database tables created successfully")

        # Create schemas for data isolation
        with engine.connect() as conn:
            logger.info("Creating user_data schema...")
            conn.execute(text("CREATE SCHEMA IF NOT EXISTS user_data;"))
            conn.commit()
            logger.info("user_data schema created successfully")

        logger.info("Database initialization completed successfully!")
        return True

    except Exception as e:
        logger.error(f"Database initialization failed: {e}")
        return False


def create_admin_user():
    """Create initial admin user (optional)."""
    from sqlalchemy.orm import Session
    from app.utils.auth import get_password_hash

    logger.info("Creating admin user...")

    try:
        with Session(engine) as session:
            # Check if admin already exists
            existing_admin = session.query(User).filter(User.username == "admin").first()

            if existing_admin:
                logger.info("Admin user already exists")
                return

            # Create admin user
            admin_user = User(
                username="admin",
                email="admin@saberbi.local",
                password_hash=get_password_hash("ChangeMe123!"),  # Default password
                full_name="System Administrator",
                role="super_admin",
                client_id="system",
                is_active=True
            )

            session.add(admin_user)
            session.commit()

            logger.info("Admin user created successfully")
            logger.warning("IMPORTANT: Default admin password is 'ChangeMe123!' - Please change immediately!")

    except Exception as e:
        logger.error(f"Failed to create admin user: {e}")


if __name__ == "__main__":
    logger.info("=== Saber BI 2.0 Database Initialization ===")
    logger.info(f"Database URL: {settings.DATABASE_URL.split('@')[1] if '@' in settings.DATABASE_URL else 'configured'}")

    # Initialize database
    success = init_database()

    if success:
        # Ask if user wants to create admin user
        if len(sys.argv) > 1 and sys.argv[1] == "--create-admin":
            create_admin_user()
    else:
        logger.error("Database initialization failed. Please check your database connection and try again.")
        sys.exit(1)
