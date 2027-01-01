import os
import certifi

from pymongo import MongoClient


MONGODB_URI = os.environ.get("MONGODB_URI")
MONGODB_DATABASE = os.environ.get("MONGODB_DATABASE")

if not MONGODB_URI:
    raise RuntimeError("MONGODB_URI is not configured in .env")

if not MONGODB_DATABASE:
    raise RuntimeError("MONGODB_DATABASE is not configured in .env")


client = MongoClient(
    MONGODB_URI,
    tls=True,
    tlsCAFile=certifi.where(),
    serverSelectionTimeoutMS=15000,
    connectTimeoutMS=15000,
)

db = client[MONGODB_DATABASE]


def check_mongodb_connection():
    try:
        result = client.admin.command("ping")
        return result.get("ok") == 1
    except Exception:
        return False
