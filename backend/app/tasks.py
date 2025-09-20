from datetime import date, datetime
from typing import Dict, List, Optional
from fastapi import APIRouter, HTTPException, Depends, Query, status
from pydantic import BaseModel, Field
from .auth import current_user

router = APIRouter(prefix="/api/tasks", tags=["tasks"])

# In-memory task storage per user
TASKS: Dict[str, Dict[int, Dict]] = {}

# Pydantic models
class TaskCreate(BaseModel):
    title: str = Field(..., min_length=1, max_length=200)
    description: Optional[str] = Field(None, max_length=1000)
    priority: str = Field("medium", pattern="^(low|medium|high)$")
    status: str = Field("todo", pattern="^(todo|in_progress|done)$")
    due_date: Optional[date] = None
    tags: List[str] = Field(default_factory=list)

class TaskUpdate(BaseModel):
    title: Optional[str] = Field(None, min_length=1, max_length=200)
    description: Optional[str] = Field(None, max_length=1000)
    priority: Optional[str] = Field(None, pattern="^(low|medium|high)$")
    status: Optional[str] = Field(None, pattern="^(todo|in_progress|done)$")
    due_date: Optional[date] = None
    tags: Optional[List[str]] = None

class TaskResponse(BaseModel):
    id: int
    title: str
    description: Optional[str]
    priority: str
    status: str
    due_date: Optional[date]
    tags: List[str]
    created_at: str
    updated_at: str

def get_next_task_id(user_email: str) -> int:
    if user_email not in TASKS:
        return 1
    return max(TASKS[user_email].keys(), default=0) + 1

@router.get("/", response_model=List[TaskResponse])
async def get_tasks(
    status_filter: Optional[str] = Query(None, alias="status"),
    search: Optional[str] = Query(None, alias="q"),
    current_user: Dict = Depends(current_user)
):
    user_email = current_user["email"]
    if user_email not in TASKS:
        return []
    
    tasks = list(TASKS[user_email].values())
    
    # Filter by status
    if status_filter:
        tasks = [t for t in tasks if t["status"] == status_filter]
    
    # Search in title and description
    if search:
        search_lower = search.lower()
        tasks = [
            t for t in tasks 
            if search_lower in t["title"].lower() or 
            (t["description"] and search_lower in t["description"].lower())
        ]
    
    return [TaskResponse(**task) for task in tasks]

@router.post("/", response_model=TaskResponse, status_code=status.HTTP_201_CREATED)
async def create_task(
    task_data: TaskCreate,
    current_user: Dict = Depends(current_user)
):
    user_email = current_user["email"]
    if user_email not in TASKS:
        TASKS[user_email] = {}
    
    task_id = get_next_task_id(user_email)
    now = datetime.utcnow().isoformat()
    
    task = {
        "id": task_id,
        "title": task_data.title,
        "description": task_data.description,
        "priority": task_data.priority,
        "status": task_data.status,
        "due_date": task_data.due_date,
        "tags": task_data.tags,
        "created_at": now,
        "updated_at": now
    }
    
    TASKS[user_email][task_id] = task
    return TaskResponse(**task)

@router.get("/{task_id}", response_model=TaskResponse)
async def get_task(
    task_id: int,
    current_user: Dict = Depends(current_user)
):
    user_email = current_user["email"]
    if user_email not in TASKS or task_id not in TASKS[user_email]:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail="Task not found"
        )
    
    return TaskResponse(**TASKS[user_email][task_id])

@router.patch("/{task_id}", response_model=TaskResponse)
async def update_task(
    task_id: int,
    task_data: TaskUpdate,
    current_user: Dict = Depends(current_user)
):
    user_email = current_user["email"]
    if user_email not in TASKS or task_id not in TASKS[user_email]:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail="Task not found"
        )
    
    task = TASKS[user_email][task_id]
    
    # Update only provided fields
    update_data = task_data.dict(exclude_unset=True)
    for field, value in update_data.items():
        task[field] = value
    
    task["updated_at"] = datetime.utcnow().isoformat()
    
    return TaskResponse(**task)

@router.delete("/{task_id}", status_code=status.HTTP_204_NO_CONTENT)
async def delete_task(
    task_id: int,
    current_user: Dict = Depends(current_user)
):
    user_email = current_user["email"]
    if user_email not in TASKS or task_id not in TASKS[user_email]:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail="Task not found"
        )
    
    del TASKS[user_email][task_id]
