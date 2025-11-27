from fastapi import FastAPI, Depends, HTTPException
from fastapi.staticfiles import StaticFiles
from sqlalchemy.orm import Session
from .database import engine, Base, get_db
from . import auth, crud, models, schemas
from .auth import router as auth_router
from .deps import get_current_user

Base.metadata.create_all(bind=engine)

app = FastAPI(title="Weather Alert System")
app.include_router(auth_router, prefix="/api/auth", tags=["auth"])


@app.get("/api/me")
def me(current_user: models.User = Depends(get_current_user)):
    return {"id": current_user.id, "email": current_user.email, "name": current_user.name}


@app.get("/api/preferences")
def get_preferences(current_user: models.User = Depends(get_current_user), db: Session = Depends(get_db)):
    pref = crud.get_preferences(db, current_user.id)
    if not pref:
        raise HTTPException(status_code=404, detail="Preferences not found")
    return pref


@app.post("/api/preferences")
def set_preferences(pref_in: schemas.PreferenceIn, current_user: models.User = Depends(get_current_user), db: Session = Depends(get_db)):
    pref = crud.update_preferences(db, current_user.id, **pref_in.dict())
    return pref


@app.get("/api/alerts")
def list_alerts(current_user: models.User = Depends(get_current_user), db: Session = Depends(get_db)):
    return current_user.alerts


# Serve static frontend
app.mount("/", StaticFiles(directory="static", html=True), name="static")
