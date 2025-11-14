from fastapi import APIRouter,Depends,HTTPException
from sqlalchemy.ext.asyncio import AsyncSession
from database import get_async_db
from sqlalchemy import select,func
from models import User,Product,Order

router = APIRouter(prefix="/admin",tags=["admin dashboard"])


@router.get("/summary")
async def get_admin_summary(db:AsyncSession=Depends(get_async_db)):
    users = await db.execute(select(func.count()).select_from(User))
    users_count = users.scalar()
    products = await db.execute(select(func.count()).select_from(Product))
    product_count = products.scalar()
    orders = await db.execute(select(func.count()).select_from(Order))
    order_count = orders.scalar()
    sales = await db.execute(select(func.coalesce(func.sum(Order.total), 0)).select_from(Order))
    sales_count = sales.scalar()

    return{"total_users":users_count,"total_products":product_count,"total_orders":order_count,"total_sales":sales_count}


@router.get("/users")
async def get_users_list(db:AsyncSession=Depends(get_async_db)):
    q = await db.execute(select(User))
    r = q.scalars().all()
    return r

@router.get("/sales")
async def get_sales(db:AsyncSession=Depends(get_async_db)):
    return []

@router.get("/stock-alerts")
async def get_stock_alert(db:AsyncSession=Depends(get_async_db)):
    q = await db.execute(select(Product).where(Product.stock < 500).order_by(Product.stock.asc()).limit(10))
    r = q.scalars().all()
    return r

