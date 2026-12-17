from pydantic import BaseModel, ConfigDict, Field
from pydantic_extra_types.payment import PaymentCardNumber


from typing import Optional

class User(BaseModel):
    username: str
    email: Optional[str] = None
    full_name: Optional[str] = None
    balance: int = 0
    hasSoul: bool = True
    card: Optional[PaymentCardNumber] = None      # ← default None is required
    model_config = ConfigDict(from_attributes=True)


class UserCreate(BaseModel):
    username: str
    password: str
    email: Optional[str] = None
    full_name: Optional[str] = None
    hasSoul: Optional[bool] = True

class UserLogin(BaseModel):
    username: str
    password: str


class BetIn(BaseModel):
    game: str
    stake: int = Field(ge=0)          # ge=0, not gt=0 — your soul bet uses stake=0
    params: dict = Field(default_factory=dict)