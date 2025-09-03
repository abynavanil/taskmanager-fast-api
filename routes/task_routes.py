from fastapi import APIRouter, HTTPException, Response, status, Depends
from bson import ObjectId
from bson.errors import InvalidId
from pymongo import ReturnDocument
from motor.motor_asyncio import AsyncIOMotorCollection

from models.task_model import TaskCreate, TaskUpdate
from utils.serializer import task_serializer
from database.mongodb import get_task_collection

router = APIRouter(prefix="/tasks", tags=["Tasks"])


@router.post("/", status_code=status.HTTP_201_CREATED)
async def create_task(task: TaskCreate, db: AsyncIOMotorCollection = Depends(get_task_collection)):
    """
    Create a new task.
    """
    new_task = await db.insert_one(task.model_dump())
    created_task = await db.find_one({"_id": new_task.inserted_id})
    return task_serializer(created_task)


@router.get("/")
async def get_tasks(db: AsyncIOMotorCollection = Depends(get_task_collection)):
    """
    Retrieve all tasks.
    """
    return [task_serializer(task) async for task in db.find()]


@router.put("/{task_id}")
async def update_task(task_id: str, task: TaskUpdate, db: AsyncIOMotorCollection = Depends(get_task_collection)):
    """
    Update an existing task. This allows for partial updates.
    """
    try:
        obj_id = ObjectId(task_id)
    except InvalidId:
        raise HTTPException(
            status_code=status.HTTP_400_BAD_REQUEST, detail=f"Invalid task ID: {task_id}"
        )

    task_data = task.model_dump(exclude_unset=True)
    if not task_data:
        raise HTTPException(
            status_code=status.HTTP_400_BAD_REQUEST, detail="No update data provided"
        )

    updated_task = await db.find_one_and_update(
        {"_id": obj_id}, {"$set": task_data}, return_document=ReturnDocument.AFTER
    )

    if updated_task is None:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail=f"Task with id {task_id} not found",
        )

    return task_serializer(updated_task)


@router.delete("/{task_id}", status_code=status.HTTP_204_NO_CONTENT)
async def delete_task(task_id: str, db: AsyncIOMotorCollection = Depends(get_task_collection)):
    """
    Delete a task.
    """
    try:
        obj_id = ObjectId(task_id)
    except InvalidId:
        raise HTTPException(
            status_code=status.HTTP_400_BAD_REQUEST, detail=f"Invalid task ID: {task_id}"
        )

    delete_result = await db.delete_one({"_id": obj_id})

    if delete_result.deleted_count == 0:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail=f"Task with id {task_id} not found",
        )

    return Response(status_code=status.HTTP_204_NO_CONTENT)
