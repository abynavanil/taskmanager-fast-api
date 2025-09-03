from motor.motor_asyncio import AsyncIOMotorClient, AsyncIOMotorCollection
import os

# It's good practice to load sensitive info from environment variables
MONGO_DETAILS = os.getenv("MONGO_URL",)

client = AsyncIOMotorClient(MONGO_DETAILS)

# It's also better to get the database name from an environment variable
database = client.get_database(os.getenv("MONGO_DB_NAME", "taskmanager"))

task_collection: AsyncIOMotorCollection = database.get_collection("tasks")

def get_task_collection() -> AsyncIOMotorCollection:
    """
    Dependency function that returns the task_collection instance.
    This allows for easier testing and dependency management.
    """
    return task_collection

def get_db_client() -> AsyncIOMotorClient:
    """
    Dependency function that returns the database client instance.
    """
    return client
