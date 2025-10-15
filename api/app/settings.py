import os
import dotenv

dotenv.load_dotenv()

# General
API_DEBUG = True
UPLOAD_FOLDER = "uploads/"
os.makedirs(UPLOAD_FOLDER, exist_ok=True)

# Redis
REDIS_HOST = os.getenv("REDIS_HOST", "redis")
REDIS_PORT = int(os.getenv("REDIS_PORT", 6379))
REDIS_DB_ID = int(os.getenv("REDIS_DB_ID", 0))
REDIS_QUEUE = os.getenv("REDIS_QUEUE", "ml_queue")
API_SLEEP = float(os.getenv("API_SLEEP", 0.1))

# Database
DATABASE_USERNAME = os.getenv("POSTGRES_USER", "postgres")
DATABASE_NAME = os.getenv("POSTGRES_DB", "sp3")
DATABASE_PASSWORD = os.getenv("POSTGRES_PASSWORD", "postgres")
DATABASE_HOST = os.getenv("DATABASE_HOST", "postgres_db")


SECRET_KEY = os.getenv(
    "SECRET_KEY",
    "S09WWWHXBAJDIUEREHCN3752346572452VGGGVWWW526194"
)
