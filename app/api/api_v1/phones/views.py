from fastapi import (
    APIRouter,
    Depends,
    HTTPException,
    status
)

from app.api.api_v1.schemas.phone import PhoneCreate, PhoneUpdate, PhoneOut
from app.core.phone_storage import create_phone, get_phone, update_phone, delete_phone

router = APIRouter(
    prefix="/phones", tags=["Phones"])


@router.get(
    "/{phone}/",
    response_model=PhoneOut,
    responses={404: {"description": "Not found"}}
)
async def read_phone(phone: str):
    item = await get_phone(phone)
    if not item:
        raise HTTPException(status_code=status.HTTP_404_NOT_FOUND, detail="Phone not found")
    return item


@router.post(
    "/",
    status_code=status.HTTP_201_CREATED,
    response_model=PhoneOut,
    responses={409: {"description": "Conflict"}}
)
async def create_phone_endpoint(payload: PhoneCreate):
    created = await create_phone(payload.phone, payload.address)
    if not created:
        raise HTTPException(status_code=status.HTTP_409_CONFLICT, detail="Phone already exists")
    return created


@router.put(
    "/{phone}/",
    response_model=PhoneOut,
    responses={404: {"description": "Not found"}}
)
async def update_phone_endpoint(phone: str, payload: PhoneUpdate):
    updated = await update_phone(phone, payload.address)
    if not updated:
        raise HTTPException(status_code=status.HTTP_404_NOT_FOUND, detail="Phone not found")
    return updated


@router.delete(
    "/{phone}/",
    status_code=status.HTTP_204_NO_CONTENT,
    responses={404: {"description": "Not found"}}
)
async def delete_phone_endpoint(phone: str):
    ok = await delete_phone(phone)
    if not ok:
        raise HTTPException(status_code=status.HTTP_404_NOT_FOUND, detail="Phone not found")
    return
