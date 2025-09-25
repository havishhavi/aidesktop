"""
Dependency Injection Container for aidesktop application.
Configures only business logic services - repositories managed by FastAPI deps.
"""

from dependency_injector import containers, providers

from ..services.user_service import UserService
from ..services.auth_service import AuthService


class Container(containers.DeclarativeContainer):
    """
    Hybrid DI container - only business services, not infrastructure.
    Database sessions managed by FastAPI's native dependency system.
    """
    
    # Configuration
    wiring_config = containers.WiringConfiguration(
        modules=[
            "app.routes.auth",
            "app.routes.user", 
            "app.routes.sso"
        ]
    )
    
    # Service providers - Only business logic services
    user_service = providers.Factory(UserService)
    auth_service = providers.Factory(AuthService)