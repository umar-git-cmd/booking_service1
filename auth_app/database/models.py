from .db import Base
from sqlalchemy.orm import Mapped, mapped_column, relationship
from sqlalchemy import String, Integer, ForeignKey, Enum, Date, DateTime
from enum import Enum as PyEnum
from datetime import datetime, date
from typing import List


class StatusChoicer(str, PyEnum):
    simple_user = 'simple_user'
    hotel_owner = 'hotel_owner'


class UserProfile(Base):
    __tablename__ = 'profile'

    id: Mapped[int] = mapped_column(Integer, primary_key=True, autoincrement=True)
    first_name: Mapped[str] = mapped_column(String(50))
    last_name: Mapped[str] = mapped_column(String(50))
    username: Mapped[str] = mapped_column(String, unique=True)
    email: Mapped[str] = mapped_column(String, unique=True)
    password: Mapped[str] = mapped_column(String)
    phone_number: Mapped[str] = mapped_column(String)
    age: Mapped[int] = mapped_column(Integer)
    status: Mapped[StatusChoicer] = mapped_column(Enum(StatusChoicer), default=StatusChoicer.simple_user)
    registered_date: Mapped[date] = mapped_column(Date, default=date.today)

    user_token: Mapped[List['RefreshToken']] = relationship(back_populates='token_user', cascade='all, delete-orphan')




class RefreshToken(Base):
    __tablename__ = 'refresh'

    id: Mapped[int] = mapped_column(Integer, primary_key=True, autoincrement=True)
    refresh_token: Mapped[str] = mapped_column(String)
    user_id: Mapped[int] = mapped_column(ForeignKey('profile.id'))
    created_date: Mapped[datetime] = mapped_column(DateTime, default=datetime.utcnow)

    token_user: Mapped[UserProfile] = relationship(back_populates='user_token')


