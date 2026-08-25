from fastapi import APIRouter, HTTPException, Depends
from sqlalchemy.orm import Session
from auth_app.database.db import SessionLocal
from auth_app.database.models import UserProfile
from auth_app.database.schema import UserOutSchema, UserInputSchema
from typing import List


user_router = APIRouter(prefix='/users', tags=['USER'])


async def get_db():
    db = SessionLocal()
    try:
        yield db
    finally:
        db.close()


@user_router.get('/', response_model=List[UserOutSchema])
async def list_user(db: Session = Depends(get_db)):
    return db.query(UserProfile).all()


@user_router.get('/{user_id}/', response_model=UserOutSchema)
async def detail_user(user_id: int, db: Session = Depends(get_db)):
    user_db =  db.query(UserProfile).filter(UserProfile.id==user_id).first()
    if not user_db:
        raise HTTPException(status_code=404, detail='user not found')

    return user_db


@user_router.put('/{user_id}/', response_model=dict)
async def detail_user(user_id: int, user: UserInputSchema,  db: Session = Depends(get_db)):
    user_db = db.query(UserProfile).filter(UserProfile.id == user_id).first()
    if not user_db:
        raise HTTPException(status_code=404, detail='user not found')

    for user_key, user_value in user.dict().items():
        setattr(user_db, user_key, user_value)

    return {'message': 'success updated'}


@user_router.delete('/{user_id}/', response_model=dict)
async def delete_user(user_id: int, user: UserInputSchema,  db: Session = Depends(get_db)):
    user_db = db.query(UserProfile).filter(UserProfile.id == user_id).first()
    if not user_db:
        raise HTTPException(status_code=404, detail='user not found')

    db.delete(user_db)
    db.commit()
    return {'message': 'success deleted'}
