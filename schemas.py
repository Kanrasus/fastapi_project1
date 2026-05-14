from pydantic import BaseModel, EmailStr
from typing import Optional
from datetime import datetime

# Схемы для пользователя
class UserBase(BaseModel):
    username: str
    email: EmailStr

class UserCreate(UserBase):
    password: str

class UserOut(UserBase):
    id: int
    class Config:
        from_attributes = True

# Схемы для категории
class CategoryBase(BaseModel):
    name: str

class CategoryCreate(CategoryBase):
    pass

class CategoryOut(CategoryBase):
    id: int
    class Config:
        from_attributes = True

# Схемы для задачи
class TaskBase(BaseModel):
    title: str
    description: Optional[str] = None
    status: Optional[bool] = False
    importance: Optional[int] = 1  # от 1 до 5
    urgency: Optional[int] = 1     # от 1 до 5
    due_date: Optional[datetime] = None
    category_id: Optional[int] = None

class TaskCreate(TaskBase):
    pass

class TaskUpdate(BaseModel):
    title: Optional[str] = None
    description: Optional[str] = None
    status: Optional[bool] = None
    importance: Optional[int] = None
    urgency: Optional[int] = None
    due_date: Optional[datetime] = None
    category_id: Optional[int] = None

class TaskOut(TaskBase):
    id: int
    created_at: datetime
    owner_id: int
    category: Optional[CategoryOut] = None
    class Config:
        from_attributes = True

# Схема для бизнес-задачи: рекомендация задачи с наибольшим приоритетом
class PriorityResult(BaseModel):
    task_id: int
    title: str
    priority_score: float
    recommendation: str

