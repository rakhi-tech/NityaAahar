import os
from pymongo import MongoClient
from pymongo.database import Database


_mongo_client = None


def get_mongo_client() -> MongoClient:
    """
    Return one reusable MongoDB client.
    """

    global _mongo_client

    if _mongo_client is None:
        mongo_uri = os.getenv("MONGODB_URI")

        if not mongo_uri:
            raise RuntimeError(
                "MONGODB_URI environment variable is not configured."
            )

        _mongo_client = MongoClient(
            mongo_uri,
            serverSelectionTimeoutMS=5000,
            connectTimeoutMS=5000,
        )

    return _mongo_client


def get_database() -> Database:
    """
    Return the configured NityaAahar database.
    """

    database_name = os.getenv("MONGODB_DATABASE")

    if not database_name:
        raise RuntimeError(
            "MONGODB_DATABASE environment variable is not configured."
        )

    return get_mongo_client()[database_name]


def ping_mongodb() -> dict:
    """
    Verify that MongoDB is responding.
    """

    client = get_mongo_client()

    return client.admin.command("ping")
