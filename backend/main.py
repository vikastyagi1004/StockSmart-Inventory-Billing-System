from contextlib import asynccontextmanager
from pathlib import Path

from fastapi import FastAPI, HTTPException, Depends
from fastapi.staticfiles import StaticFiles
from fastapi.responses import FileResponse

from sqlalchemy import text

from backend.database import engine, Base

from backend.models import product, sale, user

from backend.routers import (
    products,
    billing,
    dashboard,
    auth
)

from backend.security import require_admin


BASE_DIR = Path(__file__).resolve().parent.parent

FRONTEND_DIR = BASE_DIR / "frontend"


@asynccontextmanager
async def lifespan(app: FastAPI):

    Base.metadata.create_all(bind=engine)

    yield


app = FastAPI(
    title="StockSmart API",
    description="Smart Inventory and Billing Management System",
    version="1.0.0",
    lifespan=lifespan
)


# Authentication Router
app.include_router(auth.router)


# Protected Routers
app.include_router(
    products.router,
    dependencies=[Depends(require_admin)]
)

app.include_router(
    billing.router,
    dependencies=[Depends(require_admin)]
)

app.include_router(
    dashboard.router,
    dependencies=[Depends(require_admin)]
)


# Frontend Static Files
app.mount(
    "/static",
    StaticFiles(directory=str(FRONTEND_DIR)),
    name="static"
)


# Frontend Home Page
@app.get("/", include_in_schema=False)
def home():

    return FileResponse(
        FRONTEND_DIR / "index.html"
    )


# Health Check
@app.get("/api/health")
def health_check():

    try:

        with engine.connect() as connection:

            connection.execute(text("SELECT 1"))

        return {
            "backend": "Running",
            "database": "Connected",
            "status": "Healthy"
        }

    except Exception:

        raise HTTPException(
            status_code=503,
            detail="Database connection failed"
        )