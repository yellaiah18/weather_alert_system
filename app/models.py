from sqlalchemy import Column, Integer, String, Boolean, Float, DateTime, ForeignKey, func
from sqlalchemy.orm import relationship
from .database import Base


class User(Base):
    __tablename__ = "users"
    id = Column(Integer, primary_key=True, index=True)
    name = Column(String, nullable=False)
    email = Column(String, unique=True, index=True, nullable=False)
    hashed_password = Column(String, nullable=False)
    is_active = Column(Boolean, default=True)
    preferences = relationship("Preference", back_populates="user", uselist=False)
    alerts = relationship("Alert", back_populates="user")


class Preference(Base):
    __tablename__ = "preferences"
    id = Column(Integer, primary_key=True, index=True)
    user_id = Column(Integer, ForeignKey("users.id"), nullable=False)
    city = Column(String, default="")
    temp_min = Column(Float, nullable=True)
    temp_max = Column(Float, nullable=True)
    humidity = Column(Float, nullable=True)
    rain_alert = Column(Boolean, default=True)
    storm_alert = Column(Boolean, default=True)
    user = relationship("User", back_populates="preferences")


class Alert(Base):
    __tablename__ = "alerts"
    id = Column(Integer, primary_key=True, index=True)
    user_id = Column(Integer, ForeignKey("users.id"), nullable=False)
    created_at = Column(DateTime(timezone=True), server_default=func.now())
    message = Column(String)
    sent = Column(Boolean, default=False)
    user = relationship("User", back_populates="alerts")
