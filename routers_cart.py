from fastapi import APIRouter,Depends,HTTPException,Header
from sqlalchemy.ext.asyncio import AsyncSession
from database import get_async_db
from models import Cart,Product,CartItem
from schemas import CartItemIn,CartItemOut
from sqlalchemy import select,update,delete,insert,func
from auth import get_user_from_header
from datetime import datetime
from typing import Any

router = APIRouter(prefix="/cart/db",tags=["cart"])

@router.get("")
async def get_cart(authorization:str|None = Header(None),db:AsyncSession=Depends(get_async_db)):
    user_id = await get_user_from_header(authorization)
    if not user_id:
        raise HTTPException(401,"Authorization required")
    q = await db.execute(select(Cart).where(Cart.user_id == user_id))
    cart = q.scalars().all()
    if not cart:
        return {"message":"cart is empty"}
    return  {"cart":cart[0]}



@router.post("")
async def create_cart(authorization:str|None=Header(None),db:AsyncSession=Depends(get_async_db)):
    user_id = await get_user_from_header(authorization)
    if not user_id:
        raise HTTPException(401,"Authorization required")
    q = await db.execute(select(Cart).where(Cart.user_id == user_id))
    old_cart = q.scalars().first() 
    #latest cart
    if old_cart:
        return {"cart":old_cart}
    
    # create new cart
    new_cart = insert(Cart).values(user_id =user_id).returning(Cart)
    result = await db.execute(new_cart)
    new_cart = result.scalar_one()
    await db.commit()
    await db.refresh(new_cart)

    return {"cart":new_cart}



#  Cart ID
@router.get("/{cart_id}")
async def get_cart_items(cart_id:str,db:AsyncSession=Depends(get_async_db)):
    cartq =await db.execute(select(Cart).where(Cart.id == cart_id))
    cart = cartq.scalars().first()
    if not cart:
        raise HTTPException(404,"Cart not found")
    
    # cart items with producr details
    item_result = await db.execute(
        select(
            CartItem.id.label("item_id"),
            CartItem.quantity,
            Product.id.label("product_id"),
            Product.name,
            Product.price,
            Product.stock,
            Product.image_url
        ).join(Product,Product.id == CartItem.product_id).where(CartItem.cart_id == cart_id)
    )

    items_data = item_result.all()

    # 3. Transform + calculate subtotal
    items = []
    total = 0.0

    for item in items_data:
        price = float(item.price)
        quantity = item.quantity
        subtotal = price * quantity
        total += subtotal

        items.append(
            CartItemOut(
                item_id=item.item_id,
                product_id=item.product_id,
                name=item.name,
                price=price,
                quantity=quantity,
                subtotal=subtotal,
                stock=item.stock,
                image_url=item.image_url,
            )
        )

    return {"cart":cart,"items":items,"total":total}
    
# @router.delete("/{cart_id}")
# async def delete_cart_items(cart_id:str,db:AsyncSession=Depends(get_async_db)):
#     q = await db.execute(select(CartItem).where(CartItem.cart_id == cart_id))
#     item = q.scalars().first()
#     if not item:
#         raise HTTPException(404,"Item not found")
#     await db.commit()
#     await db.refresh(item)
#     return {"message":"deleted"}


# Bug in delete
@router.delete("/{cart_id}")
async def delete_cart_items(cart_id:str,db:AsyncSession=Depends(get_async_db)):
    # Delete cart Item
    await db.execute(delete(CartItem).where(CartItem.cart_id == cart_id))

    # Delete Cart
    result = await db.execute(delete(Cart).where(Cart.id == cart_id))
    print(result)
    if result.rowcount == 0:
        raise HTTPException(404,"Cart not found")
    
    await db.commit()
    return {"message":"Cart deleted"}



# Items
async def get_product(db:AsyncSession,product_id:int):
    result = await db.execute(select(Product.id,Product.stock,Product.price,Product.name).where(Product.id == product_id))
    return result.first()

@router.post("/items")
async def add_to_cart(payload:CartItemIn,db:AsyncSession=Depends(get_async_db)):
    # Check quantity
    if payload.quantity <=0:
        raise HTTPException(400,"Quantity must be positive")
    
    #  Fetch product
    product = await get_product(db,payload.product_id)
    if not product:
        raise HTTPException(404,"Product not Found")
    
    _id,stock,price,name = product

    # check stock
    if stock < payload.quantity:
        raise HTTPException(400,"Not enough stock")
    
    # check cart exists
    cart = await db.get(Cart,payload.cart_id)
    if not cart:
        raise HTTPException(404,"Cart not Found")
    
    # Check if item already in cart
    result = await db.execute(select(CartItem).where(CartItem.cart_id==payload.cart_id,CartItem.product_id == payload.product_id))
    existing_item = result.scalars().first()

    if existing_item:
        # update quantity
        new_quantity = min(stock,existing_item.quantity+payload.quantity)
        stmt = (update(CartItem).where(CartItem.id == existing_item.id).values(quantity=new_quantity,updated_at=datetime.utcnow()).returning(CartItem))
        result = await db.execute(stmt)
        updated_item = result.scalar_one()
    else:
        # Insert new item
        stmt = (
            insert(CartItem)
            .values(
                cart_id=payload.cart_id,
                product_id=payload.product_id,
                quantity=payload.quantity
            )
            .returning(CartItem)
        )
        result = await db.execute(stmt)
        updated_item = result.scalar_one()

    await db.commit()
    await db.refresh(updated_item)

    return updated_item

    

    

