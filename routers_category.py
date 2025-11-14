from fastapi import APIRouter,Depends,HTTPException
from database import get_async_db
from sqlalchemy.ext.asyncio import AsyncSession
from sqlalchemy import select,update,delete
from models import Category
from schemas import CategoryIn


router = APIRouter(prefix="/categories",tags=["category"])



@router.get("")
async def list_category(db:AsyncSession=Depends(get_async_db)):
    result = await db.execute(select(Category).order_by(Category.created_at.desc()))
    return result.scalars().all()

@router.post("")
async def create_category(category:CategoryIn,db:AsyncSession=Depends(get_async_db)):
    c = Category(**category.model_dump())
    db.add(c)
    await db.commit()
    await db.refresh(c)

    return c



# [category_id]
@router.get("/{category_id}")
async def get_product(category_id:str,db:AsyncSession=Depends(get_async_db)):
    result = await db.execute(select(Category).filter(Category.id == category_id))
    category = result.scalar_one_or_none()
    if not category:
        raise HTTPException(detail="Category not found",status_code=404)
    return [category]

@router.put("/{category_id}")
async def update_category(category_id:str,payload:CategoryIn,db:AsyncSession=Depends(get_async_db)):
    result = await db.execute(update(Category).where(Category.id == category_id).values(payload.model_dump()).returning(Category))
    p = result.scalars().first()
    if not p:
        raise HTTPException(detail="Product not found",status_code=404)
    await db.commit()

    return p

@router.delete("/{category_id}")
async def delete_category(category_id:str,db:AsyncSession=Depends(get_async_db)):
    result = await db.execute(select(Category).filter(Category.id == category_id))
    p = result.scalars().first()
    if not p:
        raise HTTPException(detail="Not Found",status_code=404)
    await db.delete(p)
    await db.commit()
    return {"message":"deleted"}