from sqlalchemy.orm import Session
from . import models
from passlib.context import CryptContext
from typing import Optional

pwd_context = CryptContext(schemes=["bcrypt"], deprecated="auto")


def get_password_hash(password: str) -> str:
    return pwd_context.hash(password)


def verify_password(plain: str, hashed: str) -> bool:
    return pwd_context.verify(plain, hashed)


def get_user_by_email(db: Session, email: str) -> Optional[models.User]:
    return db.query(models.User).filter(models.User.email == email).first()


def get_user_by_id(db: Session, user_id: int) -> Optional[models.User]:
    return db.query(models.User).filter(models.User.id == user_id).first()


def create_user(db: Session, name: str, email: str, password: str) -> models.User:
    hashed = get_password_hash(password)
    user = models.User(name=name, email=email, hashed_password=hashed)
    db.add(user)
    db.commit()
    db.refresh(user)
    # create default preferences
    pref = models.Preference(user_id=user.id, city="", rain_alert=True, storm_alert=True)
    db.add(pref)
    db.commit()
    return user


def authenticate_user(db: Session, email: str, password: str) -> Optional[models.User]:
    user = get_user_by_email(db, email)
    if not user:
        return None
    if not verify_password(password, user.hashed_password):
        return None
    return user


def get_preferences(db: Session, user_id: int) -> Optional[models.Preference]:
    return db.query(models.Preference).filter(models.Preference.user_id == user_id).first()


def update_preferences(db: Session, user_id: int, **data) -> models.Preference:
    pref = get_preferences(db, user_id)
    for k, v in data.items():
        if hasattr(pref, k) and v is not None:
            setattr(pref, k, v)
    db.add(pref)
    db.commit()
    db.refresh(pref)
    return pref


def create_alert(db: Session, user_id: int, message: str) -> models.Alert:
    a = models.Alert(user_id=user_id, message=message, sent=False)
    db.add(a)
    db.commit()
    db.refresh(a)
    return a


def get_unsent_alerts(db: Session):
    return db.query(models.Alert).filter(models.Alert.sent == False).all()


def mark_alert_sent(db: Session, alert: models.Alert):
    alert.sent = True
    db.add(alert)
    db.commit()
