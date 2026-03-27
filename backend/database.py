from motor.motor_asyncio import AsyncIOMotorClient
from pymongo import MongoClient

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
        # Handle E11000 duplicate key errors (duplicates already exist in collection)
        elif '11000' in err_str or 'DuplicateKey' in err_str or 'duplicate key' in err_str:
            print("⚠️  Found duplicate documents with same fingerprint. Merging duplicates...")
            try:
                # Find all duplicate groups by {application, log_type, fingerprint}
                duplicates_pipeline = [
                    {
                        "$group": {
                            "_id": {"app": "$application", "type": "$log_type", "fp": "$fingerprint"},
                            "ids": {"$push": "$_id"},
                            "count": {"$sum": 1},
                            "total_events": {"$sum": "$count"},
                            "first_seen": {"$min": "$first_seen"},
                            "last_seen": {"$max": "$last_seen"}
                        }
                    },
                    {"$match": {"count": {"$gt": 1}}}
                ]
                duplicates = list(log_summary_collection.aggregate(duplicates_pipeline))
                
                for dup_group in duplicates:
                    if len(dup_group['ids']) > 1:
                        keep_id = dup_group['ids'][0]
                        remove_ids = dup_group['ids'][1:]
                        # Merge all into first doc
                        log_summary_collection.update_one(
                            {"_id": keep_id},
                            {
                                "$set": {
                                    "count": dup_group['total_events'],
                                    "first_seen": dup_group['first_seen'],
                                    "last_seen": dup_group['last_seen']
                                }
                            }
                        )
                        # Delete other duplicates
                        log_summary_collection.delete_many({"_id": {"$in": remove_ids}})
                print(f"✅ Merged {len(duplicates)} duplicate groups")
                
                # Try creating index again
                log_summary_collection.create_index(
                    [("application", 1), ("log_type", 1), ("fingerprint", 1)],
                    name="application_logtype_fingerprint_idx",
                    unique=True,
                    sparse=True
                )
                print("✅ Fingerprint unique index created successfully after deduplication")
            except Exception as merge_e:
                print(f"❌ Could not merge duplicates or create index: {merge_e}")
        else:
            print(f"❌ Could not create fingerprint index: {idx_e}")

except Exception as e:
    print(f"MongoDB connection failed: {e}")
    client = None
    db = None
    async_client = None
    async_db = None
    log_summary_collection = None
    reports_collection = None