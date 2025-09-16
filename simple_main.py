from fastapi import FastAPI, HTTPException
from pydantic import BaseModel
import sqlite3
import hashlib
import json
from datetime import datetime

app = FastAPI(title="Simple FastAPI CRUD API", version="1.0.0")

# Modelos Pydantic
class UserCreate(BaseModel):
    username: str
    password: str

class UserResponse(BaseModel):
    id: int
    username: str
    balance: float

# Inicializar banco SQLite
def init_db():
    conn = sqlite3.connect('simple_crud.db')
    cursor = conn.cursor()
    
    cursor.execute('''
        CREATE TABLE IF NOT EXISTS users (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            username TEXT UNIQUE NOT NULL,
            password_hash TEXT NOT NULL,
            balance REAL DEFAULT 1000.0
        )
    ''')
    
    cursor.execute('''
        CREATE TABLE IF NOT EXISTS transactions (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            user_id INTEGER NOT NULL,
            type TEXT NOT NULL,
            amount REAL NOT NULL,
            timestamp TEXT NOT NULL,
            FOREIGN KEY (user_id) REFERENCES users (id)
        )
    ''')
    
    conn.commit()
    conn.close()

# Inicializar banco na startup
init_db()

@app.get("/")
async def root():
    return {"message": "Simple FastAPI CRUD API is running!"}

@app.get("/health")
async def health_check():
    return {"status": "healthy"}

@app.post("/register", response_model=UserResponse)
async def register(user: UserCreate):
    """Registra um novo usuário"""
    conn = sqlite3.connect('simple_crud.db')
    cursor = conn.cursor()
    
    try:
        # Verifica se usuário já existe
        cursor.execute("SELECT username FROM users WHERE username = ?", (user.username,))
        if cursor.fetchone():
            raise HTTPException(status_code=400, detail="Username already registered")
        
        # Hash da senha
        password_hash = hashlib.sha256(user.password.encode()).hexdigest()
        
        # Insere novo usuário
        cursor.execute(
            "INSERT INTO users (username, password_hash, balance) VALUES (?, ?, 1000.0)",
            (user.username, password_hash)
        )
        
        user_id = cursor.lastrowid
        conn.commit()
        
        return UserResponse(id=user_id, username=user.username, balance=1000.0)
        
    except sqlite3.IntegrityError:
        raise HTTPException(status_code=400, detail="Username already exists")
    finally:
        conn.close()

@app.post("/login")
async def login(user: UserCreate):
    """Autentica o usuário"""
    conn = sqlite3.connect('simple_crud.db')
    cursor = conn.cursor()
    
    try:
        password_hash = hashlib.sha256(user.password.encode()).hexdigest()
        cursor.execute(
            "SELECT id, username, balance FROM users WHERE username = ? AND password_hash = ?",
            (user.username, password_hash)
        )
        
        result = cursor.fetchone()
        if not result:
            raise HTTPException(status_code=401, detail="Invalid credentials")
        
        return {
            "message": "Login successful",
            "user_id": result[0],
            "username": result[1],
            "balance": result[2]
        }
        
    finally:
        conn.close()

@app.get("/users/{user_id}/balance")
async def get_balance(user_id: int):
    """Retorna o saldo do usuário"""
    conn = sqlite3.connect('simple_crud.db')
    cursor = conn.cursor()
    
    try:
        cursor.execute("SELECT balance FROM users WHERE id = ?", (user_id,))
        result = cursor.fetchone()
        
        if not result:
            raise HTTPException(status_code=404, detail="User not found")
        
        return {"balance": result[0]}
        
    finally:
        conn.close()

@app.post("/users/{user_id}/buy")
async def buy(user_id: int, amount: float):
    """Registra uma compra"""
    if amount <= 0:
        raise HTTPException(status_code=400, detail="Amount must be positive")
    
    conn = sqlite3.connect('simple_crud.db')
    cursor = conn.cursor()
    
    try:
        # Verifica saldo atual
        cursor.execute("SELECT balance FROM users WHERE id = ?", (user_id,))
        result = cursor.fetchone()
        
        if not result:
            raise HTTPException(status_code=404, detail="User not found")
        
        current_balance = result[0]
        if current_balance < amount:
            raise HTTPException(status_code=400, detail="Insufficient balance")
        
        # Atualiza saldo
        new_balance = current_balance - amount
        cursor.execute("UPDATE users SET balance = ? WHERE id = ?", (new_balance, user_id))
        
        # Registra transação
        timestamp = datetime.now().isoformat()
        cursor.execute(
            "INSERT INTO transactions (user_id, type, amount, timestamp) VALUES (?, 'buy', ?, ?)",
            (user_id, amount, timestamp)
        )
        
        conn.commit()
        
        return {
            "message": "Purchase successful",
            "transaction_id": cursor.lastrowid,
            "amount": amount,
            "new_balance": new_balance
        }
        
    finally:
        conn.close()

@app.post("/users/{user_id}/sell")
async def sell(user_id: int, amount: float):
    """Registra uma venda"""
    if amount <= 0:
        raise HTTPException(status_code=400, detail="Amount must be positive")
    
    conn = sqlite3.connect('simple_crud.db')
    cursor = conn.cursor()
    
    try:
        # Verifica se usuário existe
        cursor.execute("SELECT balance FROM users WHERE id = ?", (user_id,))
        result = cursor.fetchone()
        
        if not result:
            raise HTTPException(status_code=404, detail="User not found")
        
        # Atualiza saldo
        current_balance = result[0]
        new_balance = current_balance + amount
        cursor.execute("UPDATE users SET balance = ? WHERE id = ?", (new_balance, user_id))
        
        # Registra transação
        timestamp = datetime.now().isoformat()
        cursor.execute(
            "INSERT INTO transactions (user_id, type, amount, timestamp) VALUES (?, 'sell', ?, ?)",
            (user_id, amount, timestamp)
        )
        
        conn.commit()
        
        return {
            "message": "Sale successful",
            "transaction_id": cursor.lastrowid,
            "amount": amount,
            "new_balance": new_balance
        }
        
    finally:
        conn.close()

if __name__ == "__main__":
    import uvicorn
    uvicorn.run(app, host="0.0.0.0", port=8000)
