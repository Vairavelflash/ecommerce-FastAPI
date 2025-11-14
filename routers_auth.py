# routers_auth.py
from fastapi import APIRouter, Depends, HTTPException, status
from sqlalchemy.ext.asyncio import AsyncSession
from database import get_async_db
from models import User
from schemas import UserCreate, UserOut, Token,UserLogin
from auth import hash_password, verify_password, create_access_token, decode_token
from sqlalchemy import select
from fastapi import Header

router = APIRouter(prefix="/auth", tags=["auth"])



@router.post("/signup")
async def signup(payload: UserCreate, db: AsyncSession = Depends(get_async_db)):
    q = await db.execute(select(User).filter(User.email == payload.email))
    existing_user = q.scalars().first()
    if existing_user:
        raise HTTPException(status_code=400, detail="Email already registered")
    user = User(name=payload.name, email=payload.email, password=hash_password(payload.password))
    db.add(user)
    await db.commit()
    await db.refresh(user)
    token = create_access_token(user)
    return {"user":UserOut.model_validate(user),"token": token}

@router.post("/login")
async def login(payload: UserLogin, db: AsyncSession = Depends(get_async_db)):
    q = await db.execute(select(User).filter(User.email == payload.email))
    user = q.scalars().first()
    if not user or not verify_password(payload.password, user.password):
        raise HTTPException(status_code=401, detail="Invalid credentials")
    token = create_access_token(user)

    return {"user":UserOut.model_validate(user),"token":token }

# optional helper to get current user from token
@router.get("/me")
async def me(authorization: str = Header(None), db: AsyncSession = Depends(get_async_db)):
    if not authorization:
        raise HTTPException(status_code=401, detail="Missing authorization header")
    scheme, _, token = authorization.partition(" ")
    print(scheme,_,token)
    if scheme.lower() != "bearer" or not token:
        raise HTTPException(status_code=401, detail="Invalid auth header")
    payload = decode_token(token)
    if not payload:
        raise HTTPException(status_code=401, detail="Invalid token")
    print(payload)
    user_id = payload.get("id")
    q = await db.execute(select(User).filter(User.id == user_id))
    user = q.scalars().first()
    if not user:
        raise HTTPException(status_code=404, detail="User not found")
    return user
