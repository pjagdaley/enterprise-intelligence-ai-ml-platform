
from fastapi import FastAPI

from app.api.customers import router as customer_router
from app.core.config import settings
from app.core.database import Base, engine

# Import models so SQLAlchemy registers their tables.
from app.models import customer  # noqa: F401


Base.metadata.create_all(bind=engine)

app = FastAPI(
    title=settings.APP_NAME,
    version=settings.APP_VERSION,
    description="Enterprise Banking Customer Service",
)


app.include_router(
    customer_router,
    prefix=settings.API_V1_PREFIX,
)


@app.get("/health", tags=["Health"])
def health_check():
    return {
        "status": "healthy",
        "service": "customer-service",
    }
