from pydantic import BaseModel, ConfigDict
from .models import StatusChoicer
from datetime import date

class UserOutSchema(BaseModel):
    id: int
    first_name: str
    last_name: str
    username: str
    email: str
    password: str
    phone_number: str
    age: int
    status: StatusChoicer
    registered_date: date




class UserInputSchema(BaseModel):
    first_name: str
    last_name: str
    username: str
    email: str
    password: str
    phone_number: str
    age: int




class RegisterUserOutSchema(BaseModel):
    first_name: str
    last_name: str
    username: str
    email: str
    password: str
    phone_number: str
    age: int
    status: StatusChoicer






class LoginUserSchema(BaseModel):
    username: str
    password: str





class CurrentUserSchema(BaseModel):
    model_config = ConfigDict(from_attributes=True)

    id: int
    username: str
    status: StatusChoicer



