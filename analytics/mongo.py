from pymongo import MongoClient
from django.conf import settings
from datetime import datetime, timezone

client = MongoClient(settings.MONGO_URI)
db = client[settings.MONGO_DB_NAME]


def log_search(endpoint, params, user_id, execution_time):
    db.search_logs.insert_one({
        "endpoint": endpoint,
        "params": params,
        "user_id": user_id,
        "execution_time_ms": execution_time,
        "timestamp": datetime.now(timezone.utc)
    })

def get_top_routes(limit=5):
    pipeline = [
        {
            "$group": {
                "_id": {
                    "endpoint": "$endpoint",
                    "source": "$params.source",
                    "destination": "$params.destination"
                },
                "count": {"$sum": 1}
            }
        },
        {"$sort": {"count": -1}},
        {"$limit": limit}
    ]

    result = db.search_logs.aggregate(pipeline)

    return [
        {
            "endpoint": r["_id"]["endpoint"],
            "source": r["_id"]["source"],
            "destination": r["_id"]["destination"],
            "hits": r["count"]
        }
        for r in result
    ]
