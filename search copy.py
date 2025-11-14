from fastapi import APIRouter,Depends,HTTPException,Query
from database import get_async_db
from sqlalchemy.ext.asyncio import AsyncSession 
from models import User,Product
from sqlalchemy import select,func
import math

router = APIRouter(prefix="/search",tags=["Product Search"])

@router.get("")
async def get_Products(db:AsyncSession =Depends(get_async_db),skip:int=Query(1,ge=1),limit:int=Query(10,ge=1,le=100),q:str|None =None):
    # q = await db.execute(select(Product))
    # r = q.scalars().all()
    # return {"data":r}

    base_query = select(Product)
    if q:
        base_query = base_query.where(Product.name.ilike(f"%{q}%"))

    # Count total
    total_query = await db.execute(select(func.count()).select_from(base_query.subquery()))
    total = total_query.scalar_one()

    # Fetch Paginated items
    offset = (skip -1) * total
    # query = await db.execute(select(Product).order_by(Product.created_at.desc()).limit(limit).offset(offset))
    # items = query.scalars().all()
    
    query = await db.execute(base_query.order_by(Product.created_at.desc()).limit(limit).offset(offset))
    items = query.scalars().all()

    return {
        "items":items,
        "total":total,
        "page":skip,
        "page_size":limit,
        "total_pages":(math.ceil(total/limit))
    }
