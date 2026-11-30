
from fastapi import FastAPI

from app.api.accounts import router as account_router
from app.core.config import settings
from app.core.database import Base, engine

# Register SQLAlchemy models.
from app.models import account  # noqa: F401


Base.metadata.create_all(bind=engine)

app = FastAPI(
    title=settings.APP_NAME,
    version=settings.APP_VERSION,
    description="Enterprise Banking Account Service",
)

app.include_router(
    account_router,
    prefix=settings.API_V1_PREFIX,
)


@app.get("/health", tags=["Health"])
def health_check():
    return {
        "status": "healthy",
        "service": "account-service",
    }
