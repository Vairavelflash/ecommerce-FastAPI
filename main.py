
from fastapi import FastAPI,HTTPException,Depends
from sqlalchemy.ext.asyncio import create_async_engine,async_sessionmaker,AsyncSession
from sqlalchemy import text,Column,Integer,String,TIMESTAMP,select,update,delete
from models import User
from database import get_async_db,engine,Base,async_session
from routers_auth import router as auth_router
from routers_products import router as products_router
from routers_category import router as category_router
from routers_cart import router as cart_router
from routers_orders import router as order_router
from router_cart_count import router as cart_count_router
from admin.routers_summary import router as admin_summary_router
from fastapi.middleware.cors import CORSMiddleware
from search import router as search_router

# --- FastAPI App ---
app = FastAPI(title="Ecom FastAPI Backend")

origins =["http://localhost:3000"]

app.add_middleware(
    CORSMiddleware,
    allow_origins=origins,
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"]
)

# router
app.include_router(auth_router)
app.include_router(category_router)
app.include_router(products_router)
app.include_router(cart_router)
app.include_router(order_router)
app.include_router(cart_count_router)

app.include_router(admin_summary_router)

app.include_router(search_router)

# @app.on_event("startup")
# async def on_startup():
#     # Create tables
#     async with engine.begin() as conn:
#         await conn.run_sync(Base.metadata.create_all)

#     # Insert sample data if not exists
#     async with async_session() as session:
#         result = await session.execute(text("SELECT COUNT(*) FROM users"))
#         count = result.scalar()
#         if count == 0:
#             sample_user = User(name="John Doe", email="john@example.com")
#             session.add(sample_user)
#             await session.commit()
#             print("✅ Sample user added")

@app.get("/")
async def root():
    return {"message": "FastAPI PostgreSQL test running!"}

# Get all Users
@app.get("/users")
async def get_users(session: AsyncSession = Depends(get_async_db)):
    result = await session.execute(select(User))
    users = result.scalars().all()
    return users

@app.get("/test-db")
async def test_db_connection():
    try:
        async with engine.connect() as conn:
            result = await conn.execute(text("SELECT NOW()"))
            current_time = result.scalar()
        return {"status": "success", "db_time": str(current_time)}
    except Exception as e:
        return {"status": "error", "details": str(e)}
