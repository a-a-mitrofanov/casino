from fastapi import FastAPI, Depends, HTTPException, status, Header
from sqlalchemy.orm import Session

from db import Base, engine, get_db, UserDB
from user import User, UserCreate, UserLogin, BetIn
from security import get_password_hash, verify_password


from pydantic import BaseModel, Field
from pydantic_extra_types.payment import PaymentCardNumber
from sqlalchemy import update

import games



'''
Это хорошая версия


Регистрация и вход работают


Дальше по версиям будет хуже
'''

Base.metadata.create_all(bind=engine)

app = FastAPI()

def get_user(db: Session, username: str) -> UserDB | None:
    return db.query(UserDB).filter(UserDB.username == username).first()

def get_current_user(
    username: str = Header(..., alias="X-User"),
    db: Session = Depends(get_db),
) -> UserDB:
    u = get_user(db, username)
    if not u:
        raise HTTPException(status.HTTP_401_UNAUTHORIZED, "unknown user")
    return u

@app.get("/games")
def list_games():
    return games.all_games()

@app.get("/users/me", response_model=User)
def read_users_me(user: UserDB = Depends(get_current_user)):
    return user

@app.post("/bets")
def place_bet(body: BetIn,
              user: UserDB = Depends(get_current_user),
              db: Session = Depends(get_db)):
    g = games.get(body.game)
    if not g: 
        raise HTTPException(400, "unknown game")
    try:
        g.validate(body.params)
    except ValueError as e:
        raise HTTPException(400, str(e))
    if user.balance < body.stake:
        raise HTTPException(400, "Дружочек, не хватает у тебя средств играть в эту игру")
    if g.name == "coinflip" and body.stake == 0 and not user.hasSoul:
        raise HTTPException(400, "Похоже, вы хотите сыграть в игру с дьяволом, поставив вашу душу, но свою душу вы уже проиграли")
    payout, outcome = g.resolve(body.params, body.stake)
    user.balance = user.balance + payout - body.stake
    if g.name == "coinflip" and body.stake == 0:
        if payout == 0:
            user.hasSoul = False
    db.commit()
    return {"Ваш выигрыш": payout, "В игре выпало": outcome, "Ваш баланс": user.balance}

@app.post("/register", response_model=User)
def register(body: UserCreate, db: Session = Depends(get_db)):
    if get_user(db, body.username):
        raise HTTPException(status.HTTP_409_CONFLICT, "Пользователь с таким именем уже существует")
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
        raise HTTPException(status.HTTP_401_UNAUTHORIZED, "Неправильный логин или пароль")
    return user

class Bankomat(BaseModel):
    # Пополнить баланс. Отрицательное число -- снять деньги
    amount: int = Field(gt=-50_000, le=1_000_000)
    card: PaymentCardNumber

@app.post("/users/bankomat")
def topup(body: Bankomat,
          user: UserDB = Depends(get_current_user),
          db: Session = Depends(get_db)):

    if body.amount == 0:
        raise HTTPException(400, 'Значение не можеть быть равно нулю')
    if body.amount<0 and abs(body.amount) > user.balance:
        raise HTTPException(400, 'Нельзя снять больше денег, чем есть на счету')
    # здесь пополняем/снимаем с карты, в случае успеха продолжаем
    db.execute(
        update(UserDB)
        .where(UserDB.id == user.id)
        .values(balance=UserDB.balance + body.amount)
    )
    db.commit()
    db.refresh(user)
    return {"Пополнение"*(body.amount>0) + "Снятие"*(body.amount<0): abs(body.amount), "balance": user.balance}


if __name__ == "__main__":
    import uvicorn
    uvicorn.run("main:app", host="127.0.0.1", port=8000, reload=True)