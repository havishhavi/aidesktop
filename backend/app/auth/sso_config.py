from authlib.integrations.starlette_client import OAuth
from starlette.config import Config
from app.config import settings
import os

print(f"Loading Auth client_id:{settings.GOOGLE_CLIENT_ID}")

# OAuth configuration
#config = Config()
oauth = OAuth()

# Configure Google OAuth
oauth.register(
    name="google",
    client_id=os.getenv("GOOGLE_CLIENT_ID"),
    client_secret=os.getenv("GOOGLE_CLIENT_SECRET"),
    server_metadata_url="https://accounts.google.com/.well-known/openid-configuration",
    client_kwargs={
        "scope": "openid email profile",
        "prompt": "select_account"  # Add this to force account selection
    }
)