from fastapi import FastAPI
from fastapi import status
from fastapi.middleware.cors import CORSMiddleware
from fastapi.responses import JSONResponse
from contextlib import asynccontextmanager
from app.core.config import get_settings
from app.core.database import check_database_connection
from app.core.errors import install_error_handling
from app.core.logging import logger
from app.api.v1 import auth, admin, users, audit, model_patients, directors, patients, predictions, analytics, therapies
from app.services.model_patient_service import ModelPatientService
import app.models

settings = get_settings()


@asynccontextmanager
async def lifespan(app: FastAPI):
    logger.info(f"Starting {settings.APP_NAME} v{settings.APP_VERSION}")
    logger.info(f"Environment: {settings.ENV}")
    logger.info(f"Debug mode: {settings.DEBUG}")
    logger.info(f"CORS origins enabled: {settings.cors_origins_list()}")
    yield
    logger.info(f"Shutting down {settings.APP_NAME}")


app = FastAPI(
    title=settings.APP_NAME,
    version=settings.APP_VERSION,
    description="Clinical Decision Support System with AI-based Toxicity Prediction",
    lifespan=lifespan
)

# Global request-id and error format handlers
# Must be installed before adding middleware so exception handlers are registered
install_error_handling(app)

# CORS middleware - added LAST so it wraps all responses (executes first on request, last on response)
cors_origins = settings.cors_origins_list()
if cors_origins:
    logger.info(f"Configuring CORS for origins: {cors_origins}")
    app.add_middleware(
        CORSMiddleware,
        allow_origins=cors_origins,
        allow_credentials=True,
        allow_methods=["*"],
        allow_headers=["*"],
        expose_headers=["X-Request-ID"],
        max_age=600,  # 10 minutes cache for preflight
    )
else:
    logger.warning("No CORS origins configured! Cross-origin requests will be blocked.")

# Include routers
app.include_router(auth.router, prefix="/api/v1")
app.include_router(admin.router, prefix="/api/v1")
app.include_router(users.router, prefix="/api/v1")
app.include_router(audit.router, prefix="/api/v1")
app.include_router(model_patients.router, prefix="/api/v1")
app.include_router(directors.router, prefix="/api/v1")
app.include_router(therapies.router, prefix="/api/v1")

# Canonical runtime flow:
# - /api/v1/model-patients
# - /api/v1/model-predictions
# Legacy clinical/prediction routers stay mounted for transitional compatibility
# and are explicitly marked deprecated in OpenAPI.
app.include_router(patients.router, prefix="/api/v1")
app.include_router(predictions.router, prefix="/api/v1")
app.include_router(analytics.router, prefix="/api/v1")


def _check_readiness() -> dict:
    checks: dict[str, dict[str, str | bool]] = {}
    overall_ready = True

    try:
        check_database_connection()
        checks["database"] = {"ready": True, "detail": "ok"}
    except Exception as exc:
        checks["database"] = {"ready": False, "detail": type(exc).__name__}
        overall_ready = False

    try:
        ModelPatientService.ensure_model_bundle_consistency()
        checks["model_artifacts"] = {"ready": True, "detail": "ok"}
    except Exception as exc:
        checks["model_artifacts"] = {"ready": False, "detail": type(exc).__name__}
        overall_ready = False

    return {
        "status": "ready" if overall_ready else "not_ready",
        "app": settings.APP_NAME,
        "checks": checks,
    }


@app.get("/health/live")
async def liveness_check():
    return {"status": "alive", "app": settings.APP_NAME}


@app.get("/health/ready")
async def readiness_check():
    payload = _check_readiness()
    status_code = status.HTTP_200_OK if payload["status"] == "ready" else status.HTTP_503_SERVICE_UNAVAILABLE
    return JSONResponse(status_code=status_code, content=payload)


@app.get("/health")
async def health_check():
    payload = _check_readiness()
    status_code = status.HTTP_200_OK if payload["status"] == "ready" else status.HTTP_503_SERVICE_UNAVAILABLE
    return JSONResponse(status_code=status_code, content=payload)


@app.get("/")
async def root():
    """Root endpoint"""
    return {
        "message": f"Welcome to {settings.APP_NAME}",
        "version": settings.APP_VERSION,
        "docs": "/docs"
    }


if __name__ == "__main__":
    import uvicorn
    uvicorn.run(
        "main:app",
        host="0.0.0.0",
        port=8000,
        reload=settings.DEBUG
    )
