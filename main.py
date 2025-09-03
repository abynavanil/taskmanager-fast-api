from dotenv import load_dotenv
load_dotenv()
from fastapi.middleware.cors import CORSMiddleware
from fastapi import FastAPI, HTTPException, status, Depends
from contextlib import asynccontextmanager
import logging
from motor.motor_asyncio import AsyncIOMotorClient
from routes import task_routes
from database.mongodb import client, get_db_client



logging.basicConfig(level=logging.INFO)
logger = logging.getLogger(__name__)



@asynccontextmanager
async def lifespan(app: FastAPI):
    # On startup, check MongoDB connection
    logger.info("Attempting to connect to MongoDB...")
    try:
        await client.admin.command('ping')
        logger.info("Successfully connected to MongoDB!")
    except Exception as e:
        logger.error(f"Failed to connect to MongoDB: {e}")
    yield
    # On shutdown, close the client
    logger.info("Closing MongoDB connection.")
    client.close()



app = FastAPI(lifespan=lifespan)
# Configure CORS
origins = [
    "http://localhost:5173",  # React dev server
]
app.add_middleware(
    CORSMiddleware,
    allow_origins=origins,
    allow_credentials=True,
    allow_methods=["*"],   # allow all HTTP methods
    allow_headers=["*"],   # allow all headers
)



# include task routes
app.include_router(task_routes.router)
@app.get("/", tags=["Root"])
async def read_root():
    return {"message": "Welcome to the FastAPI Task Manager API"}

@app.get("/health", tags=["Health Check"])
async def health_check(db_client: AsyncIOMotorClient = Depends(get_db_client)):
    """Check if the service and database connection are active."""
    try:
        # The ping command is cheap and does not require auth.
        await db_client.admin.command('ping')
        return {"status": "ok", "database": "connected"}
    except Exception:
        raise HTTPException(
            status_code=status.HTTP_503_SERVICE_UNAVAILABLE,
            detail="Cannot connect to the database.",
        )
