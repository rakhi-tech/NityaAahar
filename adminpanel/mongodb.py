import os
from pymongo import MongoClient

# Read MongoDB configuration from environment variables
MONGODB_URI = os.environ.get("MONGODB_URI")
MONGODB_DATABASE = os.environ.get("MONGODB_DATABASE")

if not MONGODB_URI:
    raise RuntimeError("MONGODB_URI is not configured in .env")

if not MONGODB_DATABASE:
    raise RuntimeError("MONGODB_DATABASE is not configured in .env")

# Connect to MongoDB Atlas
client = MongoClient(
    MONGODB_URI,
    serverSelectionTimeoutMS=10000,
    connectTimeoutMS=10000
)

# Select database
db = client[MONGODB_DATABASE]


def check_mongodb_connection():
    """Check whether MongoDB Atlas is reachable."""
    try:
        result = client.admin.command("ping")
        return result.get("ok") == 1
    except Exception:
        return False