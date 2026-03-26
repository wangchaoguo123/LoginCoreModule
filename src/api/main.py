from fastapi import FastAPI, Request, Response
from fastapi.responses import JSONResponse
from sqlalchemy import create_engine
from sqlalchemy.orm import sessionmaker, Session
from logincore.models import Base
from logincore.config import get_settings
from api.middleware import RateLimitMiddleware, AuditMiddleware
from api.limiter import RateLimiter
from fastapi import status
from fastapi.middleware.cors import CORSMiddleware

settings = get_settings()

app = FastAPI(
    title=settings.api_title,
    description=settings.api_description,
    version=settings.api_version
)

engine = create_engine(
    settings.database_url,
    pool_size=settings.database_pool_size,
    max_overflow=settings.database_max_overflow,
    pool_timeout=settings.database_pool_timeout,
    echo=settings.database_echo
)
SessionLocal = sessionmaker(bind=engine)

limiter = RateLimiter(max_requests=settings.rate_limit_requests, period=settings.rate_limit_period)
app.add_middleware(RateLimitMiddleware, limiter=limiter)
app.add_middleware(AuditMiddleware)

app.add_middleware(
    CORSMiddleware,
    allow_origins=settings.cors_origins,
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)

@app.on_event("startup")
def startup():
    Base.metadata.create_all(bind=engine)

@app.get("/")
async def root():
    return {
        "message": settings.api_title,
        "version": settings.api_version,
        "docs": "/docs",
        "api_version": settings.api_version
    }

@app.get("/health")
async def health_check():
    return {
        "status": "healthy",
        "service": "login-core",
        "version": settings.api_version
    }

from api.routes.auth import router as auth_router
from api.routes.users import router as users_router

app.include_router(auth_router, prefix="/api/v1")
app.include_router(users_router, prefix="/api/v1")

@app.exception_handler(Exception)
async def global_exception_handler(request: Request, exc: Exception):
    return JSONResponse(
        status_code=500,
        content={"detail": "Internal server error", "message": str(exc)}
    )
