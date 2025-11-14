from fastapi import APIRouter,Depends,HTTPException,Header
from auth import decode_token,get_user_from_header
from sqlalchemy.ext.asyncio import AsyncSession
from database import get_async_db
from sqlalchemy import select,update,delete
from models import Order,Cart
from schemas import OrderCreateFromCart
import httpx

router = APIRouter(prefix="/orders",tags=["orders"])



@router.get("")
async def list_orders(authorization:str|None = Header(None,alias="Authorization"),db:AsyncSession=Depends(get_async_db)):

    if not authorization:
        return None
    scheme, _, token = authorization.partition(" ")
    decoded = decode_token(token)
    user_id = await get_user_from_header(authorization)

    if not user_id:
        raise HTTPException(401,"Authorization required")
    if decoded["role"] == "admin":
        q = await db.execute(select(Order).order_by(Order.created_at.desc()))
        result_orders = q.scalars().all()
        return {"orders":result_orders}
    
    q = await db.execute(select(Order).where(Order.user_id == user_id))
    result_orders = q.scalars().all()
    return  {"orders":result_orders}

@router.post("")
async def check_orders(payload:OrderCreateFromCart,authorization:str|None= Header(None),db:AsyncSession=Depends(get_async_db)):
    user_id = await get_user_from_header(authorization)

    if not user_id:
        raise HTTPException(401,"Authorization required")

    # Fetch Cart
    # cart_q = await db.execute(select(Cart).where(Cart.id == payload.cart_id))
    # cart_r = cart_q.scalars().first()
    # if not cart_r:
    #     raise HTTPException(404,"Cart not found")
    
    # return {"message":cart_r}

    url = "http://localhost:3000/api/orders"
    data ={"cart_id":payload.cart_id} #JSON body
    #  headers (Authorization)
    headers = {
        "Content-Type": "application/json",
        "Authorization": authorization 
    }
    async with httpx.AsyncClient() as client:
        r = await client.post(url,json=data,headers=headers,timeout=10)
        res = r.json()
        return res


# Bug
@router.put("")
async def change_order_status(payload:OrderCreateFromCart,authorization:str|None= Header(None),db:AsyncSession=Depends(get_async_db)):
    user_id = await get_user_from_header(authorization)

    if not user_id:
        raise HTTPException(401,"Authorization required")


    url = "http://localhost:3000/api/orders"
    data ={"cart_id":payload.cart_id} #JSON body
    #  headers (Authorization)
    headers = {
        "Content-Type": "application/json",
        "Authorization": authorization 
    }
    async with httpx.AsyncClient() as client:
        r = await client.put(url,json=data,headers=headers,timeout=10)
        res = r.json()
        return res

   




@router.get("/{order_id}")
async def get_order(order_id:str,authorization:str |None =Header(None),db:AsyncSession=Depends(get_async_db)):
    user_id = await get_user_from_header(authorization)
    q = await db.execute(select(Order).where(Order.id == order_id))
    order = q.scalars().first()
    if not order:
        raise HTTPException(404,"Order not found")
    return order