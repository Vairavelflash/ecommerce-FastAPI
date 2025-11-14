from sqlalchemy import Column,String,Text,TIMESTAMP,text,Integer,DECIMAL,ForeignKey
from database import Base
from sqlalchemy.dialects.postgresql import UUID
from sqlalchemy.orm import relationship
import uuid
from datetime import datetime
def now():
    return datetime.utcnow()

# --- Model ---
class User(Base):
    __tablename__ = "users"

    id =Column(UUID(as_uuid=True),primary_key=True,default=uuid.uuid4)
    name=Column(String(100),nullable=False)
    email=Column(String(150),unique=True,nullable=False)
    password=Column(String(500),nullable=False)
    role=Column(String(20),default="user")
    created_at=Column(TIMESTAMP,server_default=text("CURRENT_TIMESTAMP"))
    updated_at=Column(TIMESTAMP,server_default=text("CURRENT_TIMESTAMP"),onupdate=datetime.utcnow)

    carts = relationship("Cart", back_populates="user")
    orders = relationship("Order", back_populates="user")


class Category(Base):
    __tablename__ = "categories"

    id= Column(UUID(as_uuid=True),primary_key=True,default=uuid.uuid4)
    name=Column(String(100),unique=True,nullable=False)
    description=Column(Text)
    created_at=Column(TIMESTAMP,server_default=text("CURRENT_TIMESTAMP"))
    updated_at=Column(TIMESTAMP,server_default=text("CURRENT_TIMESTAMP"),onupdate=datetime.utcnow)

    products = relationship("Product",back_populates="categories")


class Product(Base):
    __tablename__="products"

    id=Column(UUID(as_uuid=True),primary_key=True,default=uuid.uuid4)
    category_id=Column(UUID(as_uuid=True),ForeignKey("categories.id",ondelete="SET NULL"),nullable=True)
    name=Column(String(150),nullable=False)
    description=Column(Text)
    price=Column(DECIMAL(10,2),nullable=False)
    stock=Column(Integer,default=0)
    image_url=Column(Text)
    created_at=Column(TIMESTAMP,server_default=text("CURRENT_TIMESTAMP"))
    updated_at=Column(TIMESTAMP,server_default=text("CURRENT_TIMESTAMP"),onupdate=datetime.utcnow)

    categories = relationship("Category",back_populates="products")



class Cart(Base):
    __tablename__ = "carts"
    id = Column(UUID(as_uuid=True), primary_key=True, default=uuid.uuid4)
    user_id = Column(UUID(as_uuid=True), ForeignKey("users.id", ondelete="CASCADE"), nullable=True)
    created_at = Column(TIMESTAMP, default=now, nullable=False)
    updated_at = Column(TIMESTAMP, default=now, onupdate=now, nullable=False)

    user = relationship("User", back_populates="carts")
    items = relationship("CartItem", back_populates="cart", cascade="all, delete-orphan")

class CartItem(Base):
    __tablename__ = "cart_items"
    id = Column(UUID(as_uuid=True), primary_key=True, default=uuid.uuid4)
    cart_id = Column(UUID(as_uuid=True), ForeignKey("carts.id", ondelete="CASCADE"), nullable=False)
    product_id = Column(UUID(as_uuid=True), ForeignKey("products.id", ondelete="CASCADE"), nullable=False)
    quantity = Column(Integer, nullable=False, default=1)
    created_at = Column(TIMESTAMP, default=now, nullable=False)
    updated_at = Column(TIMESTAMP, default=now, onupdate=now, nullable=False)

    cart = relationship("Cart", back_populates="items")

class Order(Base):
    __tablename__ = "orders"
    id = Column(UUID(as_uuid=True), primary_key=True, default=uuid.uuid4)
    user_id = Column(UUID(as_uuid=True), ForeignKey("users.id", ondelete="CASCADE"), nullable=True)
    total = Column(DECIMAL(10,2), nullable=False)
    status = Column(String(20), nullable=False, default="pending")
    created_at = Column(TIMESTAMP, default=now, nullable=False)
    updated_at = Column(TIMESTAMP, default=now, onupdate=now, nullable=False)

    user = relationship("User", back_populates="orders")
    items = relationship("OrderItem", back_populates="order", cascade="all, delete-orphan")

class OrderItem(Base):
    __tablename__ = "order_items"
    id = Column(UUID(as_uuid=True), primary_key=True, default=uuid.uuid4)
    order_id = Column(UUID(as_uuid=True), ForeignKey("orders.id", ondelete="CASCADE"), nullable=False)
    product_id = Column(UUID(as_uuid=True), nullable=True)
    quantity = Column(Integer, nullable=False)
    price = Column(DECIMAL(10,2), nullable=False)
    created_at = Column(TIMESTAMP, default=now, nullable=False)
    updated_at = Column(TIMESTAMP, default=now, onupdate=now, nullable=False)

    order = relationship("Order", back_populates="items")


