from fastapi import APIRouter,Depends,HTTPException,Query
from database import get_async_db
from sqlalchemy.ext.asyncio import AsyncSession 
from models import User,Product
from sqlalchemy import select,func
import math

router = APIRouter(prefix="/search",tags=["Product Search"])

@router.get("/")
async def get_Products(db:AsyncSession =Depends(get_async_db),q:str|None =None):


    base_query = select(Product)
    if q:
        base_query = base_query.where(Product.name.ilike(f"%{q}%"))

    query = await db.execute(base_query)
    result = query.scalars().all()

    return result
