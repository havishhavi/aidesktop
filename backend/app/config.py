import os
from decouple import config
from typing import List
from dotenv import load_dotenv

# Load environment variables from .env file
load_dotenv()

class Settings:
    DATABASE_URL = os.getenv("DATABASE_URL", default="postgresql://postgres:postgres@localhost:5432/aidesktop_db")
    SECRET_KEY = os.getenv("SECRET_KEY", default="your-secret-key-here")
    ALGORITHM: str = "HS256"
    ACCESS_TOKEN_EXPIRE_MINUTES: int = 30
    REFRESH_TOKEN_EXPIRE_DAYS: int = 7
    
    GOOGLE_CLIENT_ID = os.getenv("GOOGLE_CLIENT_ID", "")
    GOOGLE_CLIENT_SECRET = os.getenv("GOOGLE_CLIENT_SECRET", "")
    SSO_REDIRECT_URL = os.getenv("SSO_REDIRECT_URL", "http://localhost:8000/api/auth/callback/google")
    FRONTEND_URL = os.getenv("FRONTEND_URL", "http://localhost:5173")
    # ...existing code...
    
    # CORS
    ALLOWED_ORIGINS = os.getenv("ALLOWED_ORIGINS", "http://localhost:3000,http://localhost:5173").split(",")
    # ALLOWED_ORIGINS: List[str] = config(
    #     "ALLOWED_ORIGINS", 
    #     default="http://localhost:3000,http://localhost:5173",
    #     cast=lambda v: [origin.strip() for origin in v.split(',')]
    # )
    
    # Environment
    ENVIRONMENT = os.getenv("ENVIRONMENT", default="development")

settings = Settings()