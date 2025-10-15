import os

# Where model service reads uploaded images
UPLOAD_FOLDER = "/src/uploads"
os.makedirs(UPLOAD_FOLDER, exist_ok=True)

# Redis connection
REDIS_HOST = os.getenv("REDIS_HOST", "redis")
REDIS_PORT = int(os.getenv("REDIS_PORT", 6379))
REDIS_QUEUE = os.getenv("REDIS_QUEUE", "ml_queue")

# Worker sleep
SERVER_SLEEP = float(os.getenv("SERVER_SLEEP", 0.1))
