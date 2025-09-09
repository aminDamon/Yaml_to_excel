from fastapi import FastAPI, Depends
from fastapi_users import FastAPIUsers, schemas, models
from fastapi_users.authentication import JWTStrategy, AuthenticationBackend
from fastapi_users.db import SQLAlchemyUserDatabase
from sqlalchemy.ext.asyncio import create_async_engine, AsyncSession
from sqlalchemy.orm import sessionmaker, declarative_base
from fastapi_users.db import SQLAlchemyBaseUserTable
import uuid

DATABASE_URL = "sqlite+aiosqlite:///./test.db"
SECRET = "SECRET_KEY_CHANGE_ME"

Base = declarative_base()

class UserTable(Base, SQLAlchemyBaseUserTable[uuid.UUID]):
    pass

class User(models.BaseUser[uuid.UUID]):
    pass

class UserCreate(schemas.BaseUserCreate):
    pass

class UserUpdate(schemas.BaseUserUpdate):
    pass

class UserDB(User, models.BaseUserDB[uuid.UUID]):
    pass

engine = create_async_engine(DATABASE_URL)
async_session_maker = sessionmaker(engine, class_=AsyncSession, expire_on_commit=False)

async def get_user_db():
    async with async_session_maker() as session:
        yield SQLAlchemyUserDatabase(UserDB, session, UserTable)

def get_jwt_strategy() -> JWTStrategy:
    return JWTStrategy(secret=SECRET, lifetime_seconds=3600)

auth_backend = AuthenticationBackend(
    name="jwt",
    transport=None,
    get_strategy=get_jwt_strategy,
)

fastapi_users = FastAPIUsers[User, uuid.UUID](
    get_user_db,
    [auth_backend],
    User,
    UserCreate,
    UserUpdate,
    UserDB,
)

app = FastAPI()

@app.on_event("startup")
async def on_startup():
    async with engine.begin() as conn:
        await conn.run_sync(Base.metadata.create_all)

app.include_router(
    fastapi_users.get_auth_router(auth_backend), prefix="/auth/jwt", tags=["auth"]
)
app.include_router(
    fastapi_users.get_register_router(), prefix="/auth", tags=["auth"]
)
app.include_router(
    fastapi_users.get_users_router(), prefix="/users", tags=["users"]
)

# نمونه endpoint محافظت‌شده
@app.get("/protected")
async def protected(user=Depends(fastapi_users.current_user())):
    return {"message": f"سلام {user.email}!"} 