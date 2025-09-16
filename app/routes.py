from datetime import timedelta
from fastapi import APIRouter, Depends, HTTPException, status
from sqlalchemy.orm import Session
from . import auth, schemas, models
from .database import get_db

router = APIRouter()

@router.post("/register", response_model=schemas.UserResponse, status_code=status.HTTP_201_CREATED)
async def register(user: schemas.UserCreate, db: Session = Depends(get_db)):
    """Registra um novo usuário"""
    # Verifica se o usuário já existe
    db_user = auth.get_user_by_username(db, username=user.username)
    if db_user:
        raise HTTPException(
            status_code=status.HTTP_400_BAD_REQUEST,
            detail="Username already registered"
        )
    
    # Cria hash da senha
    hashed_password = auth.get_password_hash(user.password)
    
    # Cria novo usuário
    db_user = models.User(
        username=user.username,
        password_hash=hashed_password,
        balance=1000.0  # Saldo inicial de 1000
    )
    
    db.add(db_user)
    db.commit()
    db.refresh(db_user)
    
    return db_user

@router.post("/login", response_model=schemas.Token)
async def login(user: schemas.UserLogin, db: Session = Depends(get_db)):
    """Autentica o usuário e retorna token JWT"""
    authenticated_user = auth.authenticate_user(db, user.username, user.password)
    if not authenticated_user:
        raise HTTPException(
            status_code=status.HTTP_401_UNAUTHORIZED,
            detail="Incorrect username or password",
            headers={"WWW-Authenticate": "Bearer"},
        )
    
    access_token_expires = timedelta(minutes=auth.ACCESS_TOKEN_EXPIRE_MINUTES)
    access_token = auth.create_access_token(
        data={"sub": authenticated_user.username}, expires_delta=access_token_expires
    )
    
    return {"access_token": access_token, "token_type": "bearer"}

@router.get("/balance", response_model=schemas.BalanceResponse)
async def get_balance(current_user: models.User = Depends(auth.get_current_user)):
    """Retorna o saldo do usuário autenticado"""
    return {"balance": current_user.balance}

@router.post("/buy", response_model=schemas.TransactionResponse)
async def buy(
    transaction: schemas.TransactionCreate,
    current_user: models.User = Depends(auth.get_current_user),
    db: Session = Depends(get_db)
):
    """Registra uma compra (débito do saldo)"""
    if transaction.amount <= 0:
        raise HTTPException(
            status_code=status.HTTP_400_BAD_REQUEST,
            detail="Amount must be positive"
        )
    
    if current_user.balance < transaction.amount:
        raise HTTPException(
            status_code=status.HTTP_400_BAD_REQUEST,
            detail="Insufficient balance"
        )
    
    # Operação atômica: debita saldo e cria transação
    try:
        current_user.balance -= transaction.amount
        
        db_transaction = models.Transaction(
            user_id=current_user.id,
            type="buy",
            amount=transaction.amount
        )
        
        db.add(db_transaction)
        db.commit()
        db.refresh(db_transaction)
        
        return db_transaction
    except Exception as e:
        db.rollback()
        raise HTTPException(
            status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
            detail="Transaction failed"
        )

@router.post("/sell", response_model=schemas.TransactionResponse)
async def sell(
    transaction: schemas.TransactionCreate,
    current_user: models.User = Depends(auth.get_current_user),
    db: Session = Depends(get_db)
):
    """Registra uma venda (crédito no saldo)"""
    if transaction.amount <= 0:
        raise HTTPException(
            status_code=status.HTTP_400_BAD_REQUEST,
            detail="Amount must be positive"
        )
    
    # Operação atômica: credita saldo e cria transação
    try:
        current_user.balance += transaction.amount
        
        db_transaction = models.Transaction(
            user_id=current_user.id,
            type="sell",
            amount=transaction.amount
        )
        
        db.add(db_transaction)
        db.commit()
        db.refresh(db_transaction)
        
        return db_transaction
    except Exception as e:
        db.rollback()
        raise HTTPException(
            status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
            detail="Transaction failed"
        )
