from pydantic import BaseModel
from datetime import datetime
from typing import Optional

# Esquemas para User
class UserCreate(BaseModel):
    username: str
    password: str

class UserLogin(BaseModel):
    username: str
    password: str

class UserResponse(BaseModel):
    id: int
    username: str
    balance: float
    
    class Config:
        orm_mode = True

# Esquemas para Transaction
class TransactionCreate(BaseModel):
    amount: float

class TransactionResponse(BaseModel):
    id: int
    user_id: int
    type: str
    amount: float
    timestamp: datetime
    
    class Config:
        orm_mode = True

# Esquemas para responses
class Token(BaseModel):
    access_token: str
    token_type: str

class TokenData(BaseModel):
    username: Optional[str] = None

class BalanceResponse(BaseModel):
    balance: float

class Message(BaseModel):
    message: str
