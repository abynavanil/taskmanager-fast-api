def task_serializer(task) -> dict:
    if task is None:
        return None
    return {
        "id": str(task["_id"]),
        "title": task["title"],
        "description": task.get("description"),
        "completed": task["completed"],
    }
