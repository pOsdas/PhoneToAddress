"""CRUD пользователей"""
from typing import Annotated

from fastapi import (
    APIRouter,
    HTTPException,
    Depends,
    Body,
)
from sqlalchemy.ext.asyncio import AsyncSession
from sqlalchemy.exc import SQLAlchemyError
from sqlalchemy.future import select

from app.core.models.db_helper import db_helper
from app.core.models.user import User
from app.api.api_v1.schemas.user import CreateUser, ReadUser, UserSchema, UserUpdateSchema
from .crud import get_user, get_all_users, get_user_by_email

router = APIRouter(
    prefix="/users", tags=["Users"],
)


@router.post("/create_user/", response_model=ReadUser)
async def create_user(
        session: Annotated[
            AsyncSession,
            Depends(db_helper.session_getter),
        ],
        user_create: CreateUser,

):
    """Создать пользователя"""
    exiting_user = await get_user_by_email(
        session,
        user_create.email
    )
    if exiting_user:
        raise HTTPException(
            status_code=409, detail="User with such email already exists"
        )

    else:
        user = await create_user(
            session=session,
            user_create=user_create,
        )
        return user


@router.get("/get_users/", response_model=list[ReadUser])
async def get_users(
        session: Annotated[
            AsyncSession,
            Depends(db_helper.session_getter),
        ],
):
    """Получить пользователей"""
    users = await get_all_users(session=session)
    return users


@router.get("/{user_id}/", response_model=UserSchema)
async def get_user(
        user_id: int,
        session: Annotated[
            AsyncSession,
            Depends(db_helper.session_getter),
        ],
):
    """Получить пользователя по id"""
    user = await get_user(user_id=user_id, session=session)
    if not user:
        raise HTTPException(status_code=404, detail="User not found")
    return user


@router.get("/username/{username}/", response_model=UserSchema)
async def get_user_by_username(
        username: str,
        session: Annotated[
            AsyncSession,
            Depends(db_helper.session_getter),
        ],
):
    """Получить пользователя по username"""
    result = await session.execute(select(User).where(User.username == username))
    user = result.scalar_one_or_none()

    if not user:
        raise HTTPException(status_code=404, detail="User not found")

    return user


@router.patch("/change_user/{user_id}/", response_model=UserSchema)
async def update_user(
        user_id: int,
        data: Annotated[
            UserUpdateSchema,
            Body()
        ],
        session: Annotated[
            AsyncSession,
            Depends(db_helper.session_getter),
        ],
):
    """Обновить информацию пользователя"""
    user = await get_user(session=session, user_id=user_id)
    if not user:
        raise HTTPException(status_code=404, detail="User not found")

    updated = False

    if data.new_name:
        user.username = data.new_name
        updated = True
    if data.email:
        user.email = data.email
        updated = True
    if data.is_active:
        user.is_active = data.is_active
        updated = True

    if not updated:
        raise HTTPException(status_code=400, detail="No data provided for update")

    try:
        session.add(user)
        await session.commit()
        await session.refresh(user)
    except SQLAlchemyError as e:
        await session.rollback()
        print(f"Database error: {e}")
        raise HTTPException(status_code=500, detail="Internal Server Error")

    return user


@router.delete("/{user_id}/")
async def delete_user(
        user_id: int,
        session: Annotated[
            AsyncSession,
            Depends(db_helper.session_getter),
        ],

):
    """Удалить пользователя"""
    user = await get_user(session=session, user_id=user_id)
    if not user:
        raise HTTPException(status_code=404, detail="User not found")

    # Пользователь найден
    await delete_user(user.user_id, session)

    try:
        await session.delete(user)
        await session.commit()
    except SQLAlchemyError as e:
        await session.rollback()
        print(f"Database error: {e}")
        raise HTTPException(
            status_code=500,
            detail="Internal server error")

    return user
