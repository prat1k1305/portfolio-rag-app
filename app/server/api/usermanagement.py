# app/server/api/usermanagement.py
from fastapi import APIRouter, Depends, Form, HTTPException, status
from pydantic import BaseModel
from typing import List
from app.server.api.auth import (
    User,
    create_user,
    update_user,
    delete_user,
    get_current_user
)
from app.server.db.user_db import get_user_by_email, list_all_users

router = APIRouter()

# Dependency to check super-admin

def super_admin_required(current_user: User = Depends(get_current_user)):
    user_info = get_user_by_email(current_user.email)
    if not user_info or user_info.get("user_group") != "super-admin":
        raise HTTPException(
            status_code=status.HTTP_403_FORBIDDEN,
            detail="Super-admin privileges required"
        )
    return current_user

class UserInfo(BaseModel):
    name: str
    email: str
    resume_path: str
    created_at: str

@router.post("/register", response_model=User)
def register(username: str = Form(...), email: str = Form(...), password: str = Form(...), user_group: str = Form('user'), current_user: User = Depends(super_admin_required)):
    """Registers a new user. Only super-admins can register users."""
    return create_user(username, email, password, user_group)

@router.post("/update_user", response_model=User)
def update_user_endpoint(email: str = Form(...), username: str = Form(None), password: str = Form(None), current_user: User = Depends(super_admin_required)):
    """Updates a user's information. Only super-admins can update users."""
    return update_user(email, username, password)

@router.post("/delete_user")
def delete_user_endpoint(email: str = Form(...), current_user: User = Depends(super_admin_required)):
    """Deletes a user. Only super-admins can delete users."""
    return delete_user(email)

@router.get("/me", response_model=UserInfo)
def get_me(current_user: User = Depends(get_current_user)):
    """Gets the current user's information."""
    user_info = get_user_by_email(current_user.email)
    if not user_info:
        raise HTTPException(status_code=404, detail="User not found")
    return UserInfo(
        name=user_info["username"],
        email=user_info["email"],
        resume_path="",  # Not stored in SQLite
        created_at=user_info["created_at"]
    )

@router.get("/users", response_model=List[UserInfo])
def list_users(current_user: User = Depends(super_admin_required)):
    """Lists all users. Only super-admins can list users."""
    users = list_all_users()
    return [UserInfo(
        name=u["username"],
        email=u["email"],
        resume_path="",  # Not stored in SQLite
        created_at=u["created_at"]
    ) for u in users]

@router.get("/users/{email}", response_model=UserInfo)
def get_user_by_email_endpoint(email: str, current_user: User = Depends(super_admin_required)):
    user_info = get_user_by_email(email)
    if not user_info:
        raise HTTPException(status_code=404, detail="User not found")
    return UserInfo(
        name=user_info["username"],
        email=user_info["email"],
        resume_path="",  # Not stored in SQLite
        created_at=user_info["created_at"]
    )

