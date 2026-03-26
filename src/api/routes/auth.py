from fastapi import APIRouter, Depends, HTTPException, status, Request
from sqlalchemy.orm import Session
from logincore.schemas import UserCreate, UserLogin, TokenResponse, UserResponse
from logincore.service import LoginService, UserService
from logincore.exceptions import LoginCoreError
from logincore.models import User
from logincore.config import get_settings
from sqlalchemy import create_engine
from sqlalchemy.orm import sessionmaker
from api.limiter import get_client_ip
from api.middleware import get_current_user, get_db

router = APIRouter(prefix="/auth", tags=["Authentication"])

settings = get_settings()
engine = create_engine("sqlite:///./logincore.db")
SessionLocal = sessionmaker(bind=engine)

@router.post("/register", response_model=UserResponse, status_code=status.HTTP_201_CREATED)
async def register(user_data: UserCreate, db: Session = Depends(get_db)):
    from logincore.exceptions import DuplicateUserError
    service = UserService(db)
    try:
        user = service.register(username=user_data.username, email=user_data.email, password=user_data.password, full_name=user_data.full_name)
        return UserResponse.model_validate(user)
    except DuplicateUserError as e:
        raise HTTPException(status_code=status.HTTP_401_UNAUTHORIZED, detail=str(e))

@router.post("/login", response_model=TokenResponse)
async def login(login_data: UserLogin, request: Request, db: Session = Depends(get_db)):
    service = LoginService(db)
    ip = get_client_ip(request)
    try:
        return service.login(username_or_email=login_data.username_or_email, password=login_data.password, ip_address=ip)
    except LoginCoreError as e:
        raise HTTPException(status_code=status.HTTP_401_UNAUTHORIZED, detail=str(e))

@router.post("/logout")
async def logout(request: Request, user_id: int = Depends(get_current_user), db: Session = Depends(get_db)):
    service = LoginService(db)
    service.logout(user_id, ip_address=get_client_ip(request))
    return {"message": "Logged out successfully"}
