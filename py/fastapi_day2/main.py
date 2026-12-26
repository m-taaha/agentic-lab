from sqlalchemy import create_engine
from sqlalchemy.engine import URL
from fastapi import FastAPI, HTTPException, Depends, BackgroundTasks, Query, Request
from pydantic import BaseModel, EmailStr, Field
from pydantic_settings import BaseSettings, SettingsConfigDict
from pathlib import Path
from pwdlib import PasswordHash
import jwt
from fastapi.security import HTTPBearer, HTTPAuthorizationCredentials
from datetime import datetime, timedelta, timezone
from sqlalchemy import String, Text, text, select, func
from sqlalchemy.orm import DeclarativeBase, Mapped, mapped_column, sessionmaker, Session
import logging
from fastapi.responses import JSONResponse


# logger helps us record application and events and errors
logger = logging.getLogger(__name__)

app = FastAPI()

# global exception handling
@app.exception_handler(Exception)
async def global_exception_handler(
    request: Request,
    exc: Exception
):
    logger.error(
        f"Unhandled error on {request.method} {request.url.path}",
        exc_info=(type(exc), exc, exc.__traceback__)
    )
    
    return JSONResponse(
        status_code=500,
        content={
            "detail": "An unexpected error occurred."
        }
    )

@app.get("/debug-error")
def debug_error():
    raise RuntimeError("Testing global exception handler")

class Settings(BaseSettings):
    model_config = SettingsConfigDict(
        env_file=Path(__file__).resolve().parents[2] / ".env",
        extra="ignore"
    )
    JWT_SECRET_KEY: str
    POSTGRES_DB: str
    POSTGRES_USER: str
    POSTGRES_PASSWORD: str

 
settings = Settings()
database_url = URL.create(
    drivername="postgresql+psycopg",
    username=settings.POSTGRES_USER,
    password=settings.POSTGRES_PASSWORD,
    host="localhost",
    port=5432,
    database=settings.POSTGRES_DB,
)
engine = create_engine(
    database_url,
    pool_pre_ping=True
)

SessionLocal = sessionmaker(
    bind=engine, 
    autoflush=False,
    autocommit=False
)



# Background task 
def send_welcome_notification(email: str):
    print(f"Welcome notification sent to {email}")

def get_db():
    db = SessionLocal()
    
    try:
        yield db
    finally:
        db.close()

bearer_scheme = HTTPBearer()

class Base(DeclarativeBase):
    pass

# models----
# user model 
class User(Base):
    __tablename__ = "users"
    id: Mapped[int] = mapped_column(primary_key=True, autoincrement=True)
    name: Mapped[str] = mapped_column(String(100), nullable=False)
    email: Mapped[str] = mapped_column(String(255), unique=True, nullable=False)
    hashed_password: Mapped[str] = mapped_column(Text, nullable=False)
    
# CRUD
class userUpdate(BaseModel):
    name: str = Field(min_length=2, max_length=100)

class UserPageResponse(BaseModel):
    items: list[UserResponse]
    page: int
    page_size: int
    total: int
    total_pages: int



# functions----
# access token 
def create_access_token(payload) -> str:
   token = jwt.encode(
       payload,
       settings.JWT_SECRET_KEY,
       algorithm="HS256")
   return token

# verify access token
def verify_access_token(token: str) -> dict:
    try: 
        payload = jwt.decode(
            token, 
            settings.JWT_SECRET_KEY,
            algorithms=["HS256"]
        )
        return payload
    
    except jwt.InvalidTokenError:
        raise HTTPException(
            status_code=401,
            detail="Invalid or expired token"
        )

class UserRegister(BaseModel):
    name: str
    email: EmailStr
    password: str = Field(min_length=8)
    
class UserResponse(BaseModel):
    id: int
    name: str
    email: EmailStr
    
class UserLogin(BaseModel):
    email: EmailStr
    password: str
    
    
# password hashing setup 
password_hash = PasswordHash.recommended()

def get_password_hash(password: str) -> str:
    return password_hash.hash(password)

def verify_password(plain_password: str, hashed_password: str) -> bool:
    return password_hash.verify(plain_password, hashed_password)


# temporary in-momory user store
users = {}


@app.get("/home")
def home():
    return "hello"

# get current user
def get_current_user(
    credentials: HTTPAuthorizationCredentials = Depends(bearer_scheme),
    db: Session = Depends(get_db)
):
    # get token
    token = credentials.credentials
    
    # verify token 
    payload = verify_access_token(token)
    
    # extract the user's email from sub
    email = payload.get("sub")
    
    if not email: 
        raise HTTPException(
            status_code=401,
            detail="Invalid token payload"
        )
    
    # find the user in PostgrSQL
    db_user = db.scalar(
        select(User).where(User.email == email)
    )
    
    if not db_user:
        raise HTTPException(
            status_code=401,
            detail="User not found"
        )
    
    # return their profile
    return db_user
    
@app.get("/me", response_model=UserResponse)
def get_me(current_user: dict = Depends(get_current_user)):
    return UserResponse(
        id=current_user.id,
        name=current_user.name,
        email=current_user.email
    )

# temporary session check
@app.get("/db-session-check")
def db_session_check(db: Session = Depends(get_db)):
    db.execute(text("SELECT 1"))
    
    return {
        "message": "Databse session is working!"
    }
    
    
# get users
@app.get("/db-users", response_model=UserPageResponse)
def get_db_users(
    page: int = Query(1, ge=1),
    page_size: int = Query(10, ge=1, le=100),
    db: Session = Depends(get_db)
    ):
    
    offset = (page - 1) * page_size
    
    # count all users
    total = db.scalar(
        select(func.count()).select_from(User)
    ) or 0
    
    # retrieve only the requested page
    users = db.scalars(
        select(User)
        .order_by(User.id)
        .offset(offset)
        .limit(page_size)
    ).all()
    
    total_pages = (total + page_size - 1) // page_size
    
    return {
        "items": [
            UserResponse(
                id=user.id,
                name=user.name,
                email=user.email
            )
            for user in users
        ],
        "page": page,
        "page_size": page_size,
        "total": total,
        "total_pages": total_pages
    }
  
    
# db-regiter of user
@app.post("/db-register", response_model=UserResponse, status_code=201)
def register_user_db(user: UserRegister, background_tasks: BackgroundTasks , db: Session = Depends(get_db)):
    # check wheatehr email exists or not
    existing_user = db.scalar(
        select(User).where(User.email == user.email)
    )
    
    if existing_user:
        raise HTTPException(
            status_code=409,
            detail="User already registered"
        )
    
    # hash password
    hashed_password = get_password_hash(user.password)
    
    # create a sqlAlechemy user object
    new_user = User(
        name=user.name,
        email=user.email,
        hashed_password=hashed_password
    )

    
    # add the object to teh session and commit 
    db.add(new_user)
    db.commit()
    db.refresh(new_user)
    
    # background task
    background_tasks.add_task(
        send_welcome_notification,
        new_user.email
    )
    
    # return the user's public information
    return UserResponse(
        id=new_user.id,
        name=new_user.name,
        email=new_user.email
    )
    
    
@app.post("/db-login")
def login_user_db(user: UserLogin, db: Session = Depends(get_db)):
    # find user by email
    db_user = db.scalar(
        select(User).where(User.email == user.email)
    )
    
    # if user does not exist
    if not db_user or not verify_password(
        user.password,
        db_user.hashed_password
    ):
        raise HTTPException (
            status_code=401,
            detail="Invalid email or password"
        )
    
    # create jwt payload
    payload = {
        "sub": db_user.email,
        "exp": datetime.now(timezone.utc) + timedelta(minutes=30)
    }
    
    access_token = create_access_token(payload)
    
    # return token 
    return {
        "access_token": access_token,
        "token_type": "bearer",
        "message": "Login successful",
        "user_id": db_user.id,
        "name": db_user.name,
        "email": db_user.email
    }
    

# PATCH
@app.patch("/me", response_model=UserResponse)
def update_me(
    user_data: userUpdate, 
    current_user: User = Depends(get_current_user),
    db: Session = Depends(get_db)
    ):
    
    current_user.name = user_data.name
    
    db.commit()
    db.refresh(current_user)
    
    return UserResponse(
        id=current_user.id,
        name=current_user.name,
        email=current_user.email
    )
    

# DELETE
@app.delete("/me")
def delete_me(
    current_user: User = Depends(get_current_user),
    db: Session = Depends(get_db)
):
    db.delete(current_user)
    db.commit()
    
    return {
        "message": "Account deleted permanently"
    }