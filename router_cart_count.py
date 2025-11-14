from fastapi import APIRouter,Depends,HTTPException,Header
from sqlalchemy.ext.asyncio import AsyncSession
from database import get_async_db
from models import Cart,Product,CartItem
from typing import Any
from sqlalchemy import select,update,delete,insert,func


router = APIRouter(prefix="/cart-items",tags=["cart-items"])


# Cart Count
@router.get("")
async def get_cart_count(cart_id:Any,db:AsyncSession=Depends(get_async_db)):
    if not cart_id:
        raise HTTPException(404,"Cart id not given")
    q = await db.execute(select(func.count()).select_from(CartItem).where(CartItem.cart_id == cart_id))
    count = q.scalar()
    return {"count":count}