from fastapi import FastAPI, Depends, HTTPException, status
from sqlalchemy.orm import Session

from db import Base, engine, get_db, UserDB
from user import User, UserCreate, UserLogin
from security import get_password_hash, verify_password

Base.metadata.create_all(bind=engine)

app = FastAPI()

def get_user(db: Session, username: str) -> UserDB | None:
    return db.query(UserDB).filter(UserDB.username == username).first()

@app.post("/register", response_model=User)
def register(body: UserCreate, db: Session = Depends(get_db)):
    if get_user(db, body.username):
        raise HTTPException(status.HTTP_409_CONFLICT, "username taken")
    u = UserDB(
        username=body.username,
        email=body.email,
        full_name=body.full_name,
        hashed_password=get_password_hash(body.password),   # hash on write
    )
    db.add(u); db.commit(); db.refresh(u)
    return u

@app.post("/login", response_model=User)
def login(body: UserLogin, db: Session = Depends(get_db)):
    user = get_user(db, body.username)
    if not user or not verify_password(body.password, user.hashed_password):
        raise HTTPException(status.HTTP_401_UNAUTHORIZED, "Incorrect username or password")
    return user




if __name__ == "__main__":
    import uvicorn
    uvicorn.run("main:app", host="127.0.0.1", port=8000, reload=True)