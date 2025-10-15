# api/app/main.py
from fastapi import FastAPI

from app.auth.router import router as auth_router
from app.feedback.router import router as feedback_router
from app.model.router import router as model_router
from app.user.router import router as user_router

app = FastAPI(title="Image Prediction API", version="0.0.1")

app.include_router(auth_router)
app.include_router(model_router)
app.include_router(user_router)
app.include_router(feedback_router)
