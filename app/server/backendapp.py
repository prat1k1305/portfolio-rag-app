# app/server/backendapp.py
from fastapi import FastAPI, Depends
from app.server.api.routes import router as api_router
from app.server.api.auth import get_current_user
from fastapi import APIRouter, Depends, Form, HTTPException
from fastapi.security import OAuth2PasswordBearer, OAuth2PasswordRequestForm
from app.server.api.auth import Token, authenticate_user, create_access_token
from app.server.api.usermanagement import router as user_management_router
from fastapi.middleware.cors import CORSMiddleware


portfolioapp = FastAPI(title="Portfolio RAG Backend")

# Allow Dash app on localhost:8051 to access the API
portfolioapp.add_middleware(
    CORSMiddleware,
    allow_origins=[
        "http://127.0.0.1:8051",
        "http://localhost:8051",
    ],
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)

@portfolioapp.post("/token", response_model=Token)
def login(form_data: OAuth2PasswordRequestForm = Depends()):
    user = authenticate_user(form_data.username, form_data.password)
    if not user:
        raise HTTPException(status_code=400, detail="Incorrect email or password")
    access_token = create_access_token(data={"sub": user.email})
    return {"access_token": access_token, "token_type": "bearer"}

portfolioapp.include_router(api_router, prefix="/api",dependencies=[Depends(get_current_user)],tags=["api"])
portfolioapp.include_router(user_management_router, prefix="/user_management",dependencies=[Depends(get_current_user)],tags=["user_management"])
