from fastapi import APIRouter,Depends,HTTPException
from database import get_async_db
from models import Product
from sqlalchemy.ext.asyncio import AsyncSession
from sqlalchemy import select,update,delete
from schemas import ProductIn

router = APIRouter(prefix="/products",tags=["products"])

@router.get("")
async def list_products(db:AsyncSession=Depends(get_async_db)):
    q = await db.execute(select(Product).order_by(Product.created_at.desc()))
    return q.scalars().all()




@router.post("")
async def create_product(payload:ProductIn,db:AsyncSession=Depends(get_async_db)):
    p = Product(**payload.dict())
    db.add(p)
    await db.commit()
    await db.refresh(p)
    return p


# Product Id
@router.get("/{product_id}")
async def get_product(product_id:str,db:AsyncSession=Depends(get_async_db)):
    q = await db.execute(select(Product).where(Product.id == product_id))
    p = q.scalars().first()
    if not p:
        raise HTTPException(detail="Product not Found",status_code=404)
    return p

@router.put("/{product_id}")
async def update_product(product_id:str,payload:ProductIn,db:AsyncSession=Depends(get_async_db)):
    q = await db.execute(update(Product).where(Product.id == product_id).values(**payload.model_dump()).returning(Product))
    p = q.scalar_one_or_none()

    if not p:
        raise HTTPException(404, "Product not found")
    await db.commit()
    return p


@router.delete("/{product_id}")
async def delete_product(product_id: str, db: AsyncSession = Depends(get_async_db)):
    q = await db.execute(select(Product).filter(Product.id == product_id))
    p = q.scalars().first()
    if not p:
        raise HTTPException(404, "Product not found")
    await db.delete(p)
    await db.commit()
    return {"message": "deleted"}