from fastapi import APIRouter, HTTPException, Depends
from rich import status
from sqlalchemy.orm import Session
from auth_app.database.db import SessionLocal
from auth_app.database.models import UserProfile, RefreshToken
from auth_app.database.schema import RegisterUserOutSchema, LoginUserSchema, CurrentUserSchema
from fastapi.security import OAuth2PasswordBearer
from passlib.context import CryptContext
pwd_context = CryptContext(schemes=['sha256_crypt'], deprecated='auto')
oauth2_schema = OAuth2PasswordBearer(tokenUrl='/auth/login/')
from datetime import timedelta, datetime
from auth_app.config import (ALGORITHM, SECRET_KEY, ACCESS_TOKEN_LIFETIME, REFRESH_TOKEN_LIFETIME)
from jose import jwt, JWTError

auth_router = APIRouter(prefix='/auth', tags=['AUTH'])


async def get_db():
    db = SessionLocal()
    try:
        yield db
    finally:
        db.close()


def get_password_hash(password):
    return pwd_context.hash(password)

def verify_password(plain_password, hashed_password):
    return pwd_context.verify(plain_password, hashed_password)



def create_access_token(data: dict, expires_delta: timedelta | None = None):
    to_encode = data.copy()
    if expires_delta:
        expire = datetime.utcnow() + expires_delta
    else:
        expire = datetime.utcnow() + timedelta(minutes=15)
    to_encode.update({"exp": expire})
    encoded_jwt = jwt.encode(to_encode, SECRET_KEY, algorithm=ALGORITHM)
    return encoded_jwt

def create_refresh_token(data: dict):
    return create_access_token(data, expires_delta=timedelta(days=REFRESH_TOKEN_LIFETIME))


def get_token_data(user: UserProfile):
    return {'sub': str(user.id), 'username': user.username, 'status': user.status.value}

credentials_exception = HTTPException(
    status_code=401,
    detail="Could not validate credentials",
    headers={"WWW-Authenticate": "Bearer"},
)


async def get_current_user(token: str = Depends(oauth2_schema), db: Session = Depends(get_db),):

    try:
        payload = jwt.decode(token, SECRET_KEY, algorithms=[ALGORITHM])
        subject = payload.get('sub')
        if subject is None:
            raise credentials_exception

        user_id  = int(subject)

    except (JWTError, ValueError, TypeError):
        raise credentials_exception

    user_db = (db.query(UserProfile).filter(UserProfile.id==user_id).first())
    if not user_db:
        raise credentials_exception
    return user_db



@auth_router.post('/register/', response_model=dict)
async def register(user: RegisterUserOutSchema, db: Session = Depends(get_db)):
    username_db = db.query(UserProfile).filter(UserProfile.username==user.username).first()
    email_db = db.query(UserProfile).filter(UserProfile.email==user.email).first()
    if username_db or email_db:
        raise  HTTPException(status_code=401, detail='email or username is already exist')

    hash_pwd = get_password_hash(user.password)
    user_data = UserProfile(
        first_name=user.first_name,
        last_name=user.last_name,
        username=user.username,
        email=user.email,
        password=hash_pwd,
        phone_number=user.phone_number,
        age=user.age,

    )
    db.add(user_data)
    db.commit()
    db.refresh(user_data)
    return {'message': 'success registered'}



# @auth_router.post('/login/')
# async def login(user: LoginUserSchema, db: Session = Depends(get_db)):
#     user_db = db.query(UserProfile).filter(UserProfile.username == user.username).first()
#     if not user_db or not verify_password(user.password, user_db.password):
#         raise HTTPException(status_code=401, detail='error password or username')
#
#     access_token = create_access_token({'sub': user_db.username})
#     refresh_token = create_refresh_token({'sub': user_db.username})
#
#     new_token = RefreshToken(user_id=user_db.id, refresh_token=refresh_token)
#     db.add(new_token)
#     db.commit()
#
#     return {'create_access': access_token, 'create_refresh': refresh_token, 'token_type': 'Bearer'}
#

@auth_router.post('/logout')
async def logout(refresh_token: str, db: Session = Depends(get_db)):
    stored_token = db.query(RefreshToken).filter(RefreshToken.refresh_token==refresh_token).first()
    if not stored_token:
        raise HTTPException(status_code=404, detail='error info')
    db.delete(stored_token)
    db.commit()
    return {'message': 'success logout'}
#

#
# @auth_router.post('/refresh')
# async def refresh(refresh_token: str, db: Session = Depends(get_db)):
#     stored_token = db.query(RefreshToken).filter(RefreshToken.refresh_token==refresh_token).first()
#     if not stored_token:
#         raise HTTPException(status_code=404, detail='error info')
#
#     access_token = create_access_token()
#     return {'access_token': access_token, 'token_type': 'bearer'}
# #


@auth_router.post('/login/')
async def login(user: LoginUserSchema, db: Session = Depends(get_db)):
    user_db = db.query(UserProfile).filter(UserProfile.username == user.username).first()
    if not user_db or not verify_password(user.password, user_db.password):
        raise HTTPException(status_code=401, detail='error password or username')

    token_data = get_token_data(user_db)

    access_token = create_access_token(token_data)
    refresh_token = create_refresh_token(token_data)

    new_token = RefreshToken(user_id=user_db.id, refresh_token=refresh_token)
    db.add(new_token)
    db.commit()

    return {'create_access': access_token, 'create_refresh': refresh_token, 'token_type': 'Bearer'}


@auth_router.post('/refresh')
async def refresh(refresh_token: str, db: Session = Depends(get_db)):
    stored_token = db.query(RefreshToken).filter(RefreshToken.refresh_token==refresh_token).first()
    if not stored_token:
        raise HTTPException(status_code=404, detail='error info')

    user_db = stored_token.refresh_token
    token_data = get_token_data(user_db)

    access_token = create_access_token(token_data)
    return {'access_token': access_token, 'token_type': 'bearer'}
#

@auth_router.get('/verify/', response_model=CurrentUserSchema)
async def verify_access_token(current_user: UserProfile = Depends(get_current_user)):
    return current_user
