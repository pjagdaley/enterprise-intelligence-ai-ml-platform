
from fastapi import FastAPI

from app.api.transactions import router as transaction_router
from app.core.config import settings
from app.core.database import Base, engine

# Register ORM models.
from app.models import account, transaction  # noqa: F401


Base.metadata.create_all(bind=engine)

app = FastAPI(
    title=settings.APP_NAME,
    version=settings.APP_VERSION,
    description="Enterprise Banking Transaction Service",
)

app.include_router(
    transaction_router,
    prefix=settings.API_V1_PREFIX,
)


@app.get("/health", tags=["Health"])
def health_check():
    return {
        "status": "healthy",
        "service": "transaction-service",
    }
