from fastapi import APIRouter, Depends, HTTPException, status, Request
from sqlalchemy.orm import Session
from logincore.schemas import UserProfileUpdate, UserResponse, PasswordReset
from logincore.service import UserService
from logincore.exceptions import LoginCoreError
from api.routes.auth import get_current_user, get_db

router = APIRouter(prefix="/users", tags=["Users"])

@router.get("/me", response_model=UserResponse)
async def get_current_user_profile(user_id: int = Depends(get_current_user), db: Session = Depends(get_db)):
    service = UserService(db)
    user = service.get_profile(user_id)
    return UserResponse.model_validate(user)

@router.patch("/me", response_model=UserResponse)
async def update_profile(update_data: UserProfileUpdate, user_id: int = Depends(get_current_user), db: Session = Depends(get_db)):
    service = UserService(db)
    user = service.update_profile(user_id, **update_data.model_dump(exclude_unset=True))
    return UserResponse.model_validate(user)

@router.post("/password/reset/request")
async def request_password_reset(email: str, db: Session = Depends(get_db)):
    service = UserService(db)
    token = service.request_password_reset(email)
    return {"message": "Password reset token sent" if token else "User not found"}

@router.post("/password/reset")
async def reset_password(reset_data: PasswordReset, db: Session = Depends(get_db)):
    service = UserService(db)
    if service.reset_password(reset_data.token, reset_data.new_password):
        return {"message": "Password reset successfully"}
    raise HTTPException(status_code=400, detail="Invalid or expired token")
