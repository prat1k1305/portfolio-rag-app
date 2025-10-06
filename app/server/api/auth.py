# app/server/api/auth.py
from fastapi.security import OAuth2PasswordBearer
from jose import JWTError, jwt
from fastapi import HTTPException, Depends, status
from datetime import datetime, timedelta
from pydantic import BaseModel
from app.server.config import configDict
from app.server.db.user_db import (
    create_user as db_create_user,
    get_user_by_email,
    update_user as db_update_user,
    delete_user as db_delete_user,
    verify_password as db_verify_password
)

SECRET_KEY = configDict.get('security').get('secret_key')
ACCESS_TOKEN_EXPIRE_MINUTES = configDict.get('server').get('token_timeout', 30)
ALGORITHM = configDict.get('server').get('algorithm')
oauth2_scheme = OAuth2PasswordBearer(tokenUrl="/token")

class Token(BaseModel):
    access_token: str
    token_type: str

class User(BaseModel):
    username: str
    email: str
    disabled: bool = False
    user_group: str = 'user'

def get_user(email: str):
    user = get_user_by_email(email)
    if user:
        return User(username=user["username"], email=user["email"], disabled=user["disabled"])
    return None

def authenticate_user(email: str, password: str):
    user = get_user_by_email(email)
    if not user or not db_verify_password(email, password):
        return None
    return User(username=user["username"], email=email, disabled=user["disabled"])

def create_access_token(data: dict, expires_delta: timedelta = None):
    to_encode = data.copy()
    from datetime import UTC
    expire = datetime.now(UTC) + (expires_delta or timedelta(minutes=int(ACCESS_TOKEN_EXPIRE_MINUTES)))
    to_encode.update({"exp": expire})
    if "sub" not in to_encode:
        to_encode["sub"] = data.get("email")
    encoded_jwt = jwt.encode(to_encode, SECRET_KEY, algorithm=ALGORITHM)
    return encoded_jwt

def create_user(username: str, email: str, password: str,user_group: str = "user"):
    user = db_create_user(username, email, password, user_group)
    if not user:
        raise HTTPException(status_code=400, detail="User already exists")
    return User(username=user["username"], email=email, disabled=user["disabled"])

def update_user(email: str, username: str = None, password: str = None, user_group: str = "user"):
    user = db_update_user(email, username, password,user_group)
    if not user:
        raise HTTPException(status_code=404, detail="User not found")
    return User(username=user["username"], email=email, disabled=user["disabled"])

def delete_user(email: str):
    success = db_delete_user(email)
    if not success:
        raise HTTPException(status_code=404, detail="User not found")
    return {"detail": "User deleted"}

def get_current_user(token: str = Depends(oauth2_scheme)):
    credentials_exception = HTTPException(
        status_code=status.HTTP_401_UNAUTHORIZED,
        detail="Could not validate credentials",
        headers={"WWW-Authenticate": "Bearer"},
    )
    try:
        payload = jwt.decode(token, SECRET_KEY, algorithms=[ALGORITHM])
        email: str = payload.get("sub")
        if email is None:
            raise credentials_exception
    except JWTError:
        raise credentials_exception
    user = get_user(email)
    if user is None:
        raise credentials_exception
    return user
