
import os

from dotenv import load_dotenv
from sqlalchemy import create_engine, text
from sqlalchemy.engine import URL

# Load database credentials from the .env file
load_dotenv()

# Read database settings
db_url = URL.create(
    drivername="postgresql+psycopg2",
    username=os.getenv("DB_USER"),
    password=os.getenv("DB_PASSWORD"),
    host=os.getenv("DB_HOST"),
    port=int(os.getenv("DB_PORT", "5432")),
    database=os.getenv("DB_NAME"),
)

# Create the database engine
engine = create_engine(db_url, pool_pre_ping=True)


def test_connection():
    """Test the PostgreSQL database connection."""
    try:
        with engine.connect() as connection:
            result = connection.execute(text("SELECT version();"))
            print("PostgreSQL connection successful!")
            print(result.scalar())

    except Exception as error:
        print("Database connection failed.")
        print(f"Error: {error}")


if __name__ == "__main__":
    test_connection()
