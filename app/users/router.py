from fastapi import APIRouter, Depends

from app.auth.dependencies import get_current_user, require_role
from app.models import User, UserRole
from app.schemas import Message, UserRead


router = APIRouter(tags=["users"])


@router.get("/users/me", response_model=UserRead)
async def read_current_user(current_user: User = Depends(get_current_user)) -> User:
    return current_user


@router.get("/admin/test", response_model=Message, tags=["admin"])
async def admin_test(_: User = Depends(require_role(UserRole.admin))) -> Message:
    return Message(message="Admin access granted")
