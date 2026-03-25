from motor.motor_asyncio import AsyncIOMotorClient
from pymongo import MongoClient
import os

# MongoDB connection
MONGODB_URL = "mongodb://localhost:27017/"
DATABASE_NAME = "log_monitoring"

try:
    # Sync client for synchronous operations
    client = MongoClient(MONGODB_URL)
    db = client[DATABASE_NAME]
    print("MongoDB connection successful")

    # Async client for async operations
    async_client = AsyncIOMotorClient(MONGODB_URL)
    async_db = async_client[DATABASE_NAME]

    # Collections
    log_summary_collection = db.log_summary
    reports_collection = db.reports

    # Ensure fingerprint index for deduping similar errors via deterministic fingerprint
    try:
        log_summary_collection.create_index(
            [("application", 1), ("log_type", 1), ("fingerprint", 1)],
            name="application_logtype_fingerprint_idx",
            unique=True,
            sparse=True
        )
    except Exception as idx_e:
        err_str = str(idx_e)
        # Handle pre-existing non-unique index with same name/key
        if 'IndexKeySpecsConflict' in err_str or 'same name as the requested index' in err_str:
            try:
                log_summary_collection.drop_index('application_logtype_fingerprint_idx')
                log_summary_collection.create_index(
                    [("application", 1), ("log_type", 1), ("fingerprint", 1)],
                    name="application_logtype_fingerprint_idx",
                    unique=True,
                    sparse=True
                )
            except Exception as recreate_e:
                print(f"Could not recreate fingerprint unique index: {recreate_e}")
        else:
            print(f"Could not create fingerprint index: {idx_e}")

except Exception as e:
    print(f"MongoDB connection failed: {e}")
    client = None
    db = None
    async_client = None
    async_db = None
    log_summary_collection = None
    reports_collection = None