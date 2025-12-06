from datetime import datetime
from pydantic import BaseModel, Field
from typing import Optional


class PhoneCreate(BaseModel):
    phone: str = Field(..., example="+79991234567")
    address: str = Field(..., example="г. Москва, ул. Ленина, д.1")


class PhoneUpdate(BaseModel):
    address: str = Field(..., example="г. Москва, ул. Ленина, д.2")


class PhoneOut(BaseModel):
    phone: str
    address: str
