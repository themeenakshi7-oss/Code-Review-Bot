import os

from pymongo import MongoClient
from pymongo.collection import Collection

_client: MongoClient | None = None


def get_reviews_collection() -> Collection:
    global _client
    if _client is None:
        _client = MongoClient(os.getenv("MONGO_URI", "mongodb://localhost:27017"),
                              serverSelectionTimeoutMS=3000)
    return _client[os.getenv("MONGO_DB", "code_review")]["reviews"]
