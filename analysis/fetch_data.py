from pymongo import MongoClient
from pymongo.errors import ConnectionFailure, ConfigurationError, ServerSelectionTimeoutError, PyMongoError
import pandas as pd

MONGO_URI = "mongodb://yogarajansujeevan2002_db_user:IOTBDA81@ac-die1gpm-shard-00-00.1kws2ir.mongodb.net:27017,ac-die1gpm-shard-00-01.1kws2ir.mongodb.net:27017,ac-die1gpm-shard-00-02.1kws2ir.mongodb.net:27017/parkingDB?ssl=true&replicaSet=atlas-4j3m4l-shard-0&authSource=admin&appName=ParkingSystem"
DB_NAME = "parkingDB"

client = None
db = None


def connect_to_mongodb():
    global client, db
    try:
        client = MongoClient(MONGO_URI, serverSelectionTimeoutMS=5000)
        client.admin.command("ping")  # test connection
        db = client[DB_NAME]
        print("MongoDB connection successful.")
        return db

    except ConnectionFailure as e:
        print(f"ConnectionFailure: Could not connect to MongoDB. {e}")
    except ConfigurationError as e:
        print(f"ConfigurationError: Check your MongoDB URI/configuration. {e}")
    except ServerSelectionTimeoutError as e:
        print(f"ServerSelectionTimeoutError: Server not reachable. {e}")
    except PyMongoError as e:
        print(f"PyMongoError: MongoDB error occurred. {e}")
    except Exception as e:
        print(f"Unexpected error while connecting to MongoDB: {e}")

    return None


def fetch_collection_as_df(collection_name):
    try:
        if db is None:
            raise ConnectionError("Database is not connected. Call connect_to_mongodb() first.")

        if collection_name not in db.list_collection_names():
            print(f"Warning: Collection '{collection_name}' does not exist in database '{DB_NAME}'.")
            return pd.DataFrame()

        data = list(db[collection_name].find({}, {"_id": 0}))

        if not data:
            print(f"Warning: Collection '{collection_name}' is empty.")
            return pd.DataFrame()

        df = pd.DataFrame(data)
        print(f"Fetched {len(df)} records from '{collection_name}'.")
        return df

    except ConnectionError as e:
        print(f"ConnectionError: {e}")
    except PyMongoError as e:
        print(f"PyMongoError while fetching '{collection_name}': {e}")
    except Exception as e:
        print(f"Unexpected error while fetching '{collection_name}': {e}")

    return pd.DataFrame()


def get_slots_df():
    return fetch_collection_as_df("slothistory")


def get_alerts_df():
    return fetch_collection_as_df("alerts")


def get_vehicles_df():
    return fetch_collection_as_df("vehicles")


if __name__ == "__main__":
    connect_to_mongodb()

    slots_df = get_slots_df()
    alerts_df = get_alerts_df()
    vehicles_df = get_vehicles_df()

    print("\nSlots DataFrame:")
    print(slots_df.head())

    print("\nAlerts DataFrame:")
    print(alerts_df.head())

    print("\nVehicles DataFrame:")
    print(vehicles_df.head())