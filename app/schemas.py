from pydantic import BaseModel, EmailStr
from typing import Optional


class UserCreate(BaseModel):
    name: str
    email: EmailStr
    password: str


class UserOut(BaseModel):
    id: int
    name: str
    email: EmailStr

    class Config:
        orm_mode = True


class Token(BaseModel):
    access_token: str
    token_type: str = "bearer"


class Login(BaseModel):
    email: EmailStr
    password: str


class PreferenceIn(BaseModel):
    city: Optional[str]
    temp_min: Optional[float]
    temp_max: Optional[float]
    humidity: Optional[float]
    rain_alert: Optional[bool] = True
    storm_alert: Optional[bool] = True


class AlertOut(BaseModel):
    id: int
    message: str
    sent: bool

    class Config:
        orm_mode = True
