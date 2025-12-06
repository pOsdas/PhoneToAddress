import json
import time
from typing import Optional
from .redis_client import redis_client

PHONE_KEY_PREFIX = "phone:"


def _key(phone: str) -> str:
    return f"{PHONE_KEY_PREFIX}{phone}"


async def get_phone(phone: str) -> Optional[dict]:
    r = redis_client
    raw = await r.get(_key(phone))
    if not raw:
        return None
    return json.loads(raw)


async def create_phone(phone: str, address: str) -> dict | None:
    """
    Создать запись, если уже есть — не перезаписываем;
    Вернем созданную структуру
    """
    r = redis_client
    payload = {"phone": phone, "address": address, "created_at": time.time()}
    ok = await r.set(_key(phone), json.dumps(payload), nx=True)
    if not ok:
        return None
    return payload


async def update_phone(phone: str, address: str) -> Optional[dict]:
    r = redis_client
    # проверим наличие
    exists = await r.exists(_key(phone))
    if not exists:
        return None
    raw = await r.get(_key(phone))
    payload = json.loads(raw)
    payload["address"] = address
    payload["updated_at"] = time.time()
    await r.set(_key(phone), json.dumps(payload))
    return payload


async def delete_phone(phone: str) -> bool:
    r = redis_client
    deleted = await r.delete(_key(phone))
    return deleted == 1
