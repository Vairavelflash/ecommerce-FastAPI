# schemas.py
from pydantic import BaseModel, EmailStr, Field
from typing import Optional, List,Any
from uuid import UUID
from decimal import Decimal
from datetime import datetime

class UserCreate(BaseModel):
    name: str
    email: Any
    password: str
    role:str="user"

class UserLogin(BaseModel):
    email:str
    password:str

class UserOut(BaseModel):
    id: Any
    name: str
    email: Any
    role: str
    created_at: datetime
    updated_at:datetime

    class Config:
        orm_mode = True
        from_attributes = True # Allows ORM mode

class Token(BaseModel):
    access_token: str
    token_type: str = "bearer"

class CategoryIn(BaseModel):
    name: str
    description: Optional[str] = None

class ProductIn(BaseModel):
    name: str
    price: Decimal
    stock: int = 0
    category_id: Optional[UUID] = None
    image_url: Optional[str] = None
    description: Optional[str] = None

class ProductOut(BaseModel):
    id: Any
    name: str
    price: Decimal
    stock: int
    category_id: Optional[UUID]
    image_url: Optional[str]
    description: Optional[str]

    class Config:
        orm_mode = True

class CartCreate(BaseModel):
    user_id: Optional[UUID] = None

class CartItemIn(BaseModel):
    cart_id: Any
    product_id: Any
    quantity: int = 1

class CartItemOut(BaseModel):
    item_id: Any
    product_id: Any
    name: str
    price: float
    quantity: int
    subtotal: float
    stock: int
    image_url: str | None = None

    class Config:
        orm_mode = True

class CartDetailResponse(BaseModel):
    cart: Any
    items: List[CartItemOut]
    total: float

class OrderCreateFromCart(BaseModel):
    cart_id: Any
    class Config:
        orm_mode = True
        from_attributes = True # Allows ORM mode

class OrderOut(BaseModel):
    id: Any
    user_id: Optional[UUID]
    total: Decimal
    status: str
    created_at: datetime

    class Config:
        orm_mode = True

class OrderItemOut(BaseModel):
    id: Any
    order_id: Any
    product_id: Optional[UUID]
    quantity: int
    price: Decimal

    class Config:
        orm_mode = True
