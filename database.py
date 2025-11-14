from sqlalchemy.ext.asyncio import create_async_engine,async_sessionmaker,AsyncSession
from sqlalchemy.orm import declarative_base

# DATABASE_URL = "postgresql+asyncpg://postgres:admin@localhost:5432/test"
# Database setup
engine = create_async_engine(DATABASE_URL, echo=True,future=True)
async_session = async_sessionmaker(engine,class_=AsyncSession,expire_on_commit=False)
Base = declarative_base()


def get_db():
    """Dependency to get database session"""
    db=async_session()
    try:
        yield db
    finally:
        db.close()

async def get_async_db():
    """Dependency to get async database session"""
    async with async_session() as session:
        yield session
