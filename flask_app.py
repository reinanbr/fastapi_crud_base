from flask import Flask, request, jsonify
import sqlite3
import hashlib
import json
from datetime import datetime

app = Flask(__name__)

# Inicializar banco SQLite
def init_db():
    conn = sqlite3.connect('flask_crud.db')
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

@app.route('/')
def root():
    return jsonify({"message": "Flask CRUD API is running!"})

@app.route('/health')
def health_check():
    return jsonify({"status": "healthy"})

@app.route('/register', methods=['POST'])
def register():
    """Registra um novo usuário"""
    data = request.get_json()
    
    if not data or 'username' not in data or 'password' not in data:
        return jsonify({"error": "Username and password required"}), 400
    
    username = data['username']
    password = data['password']
    
    conn = sqlite3.connect('flask_crud.db')
    cursor = conn.cursor()
    
    try:
        # Verifica se usuário já existe
        cursor.execute("SELECT username FROM users WHERE username = ?", (username,))
        if cursor.fetchone():
            return jsonify({"error": "Username already registered"}), 400
        
        # Hash da senha
        password_hash = hashlib.sha256(password.encode()).hexdigest()
        
        # Insere novo usuário
        cursor.execute(
            "INSERT INTO users (username, password_hash, balance) VALUES (?, ?, 1000.0)",
            (username, password_hash)
        )
        
        user_id = cursor.lastrowid
        conn.commit()
        
        return jsonify({
            "id": user_id,
            "username": username,
            "balance": 1000.0
        }), 201
        
    except sqlite3.IntegrityError:
        return jsonify({"error": "Username already exists"}), 400
    finally:
        conn.close()

@app.route('/login', methods=['POST'])
def login():
    """Autentica o usuário"""
    data = request.get_json()
    
    if not data or 'username' not in data or 'password' not in data:
        return jsonify({"error": "Username and password required"}), 400
    
    username = data['username']
    password = data['password']
    
    conn = sqlite3.connect('flask_crud.db')
    cursor = conn.cursor()
    
    try:
        password_hash = hashlib.sha256(password.encode()).hexdigest()
        cursor.execute(
            "SELECT id, username, balance FROM users WHERE username = ? AND password_hash = ?",
            (username, password_hash)
        )
        
        result = cursor.fetchone()
        if not result:
            return jsonify({"error": "Invalid credentials"}), 401
        
        return jsonify({
            "message": "Login successful",
            "user_id": result[0],
            "username": result[1],
            "balance": result[2]
        })
        
    finally:
        conn.close()

@app.route('/users/<int:user_id>/balance', methods=['GET'])
def get_balance(user_id):
    """Retorna o saldo do usuário"""
    conn = sqlite3.connect('flask_crud.db')
    cursor = conn.cursor()
    
    try:
        cursor.execute("SELECT balance FROM users WHERE id = ?", (user_id,))
        result = cursor.fetchone()
        
        if not result:
            return jsonify({"error": "User not found"}), 404
        
        return jsonify({"balance": result[0]})
        
    finally:
        conn.close()

@app.route('/users/<int:user_id>/buy', methods=['POST'])
def buy(user_id):
    """Registra uma compra"""
    data = request.get_json()
    
    if not data or 'amount' not in data:
        return jsonify({"error": "Amount required"}), 400
    
    amount = data['amount']
    
    if amount <= 0:
        return jsonify({"error": "Amount must be positive"}), 400
    
    conn = sqlite3.connect('flask_crud.db')
    cursor = conn.cursor()
    
    try:
        # Verifica saldo atual
        cursor.execute("SELECT balance FROM users WHERE id = ?", (user_id,))
        result = cursor.fetchone()
        
        if not result:
            return jsonify({"error": "User not found"}), 404
        
        current_balance = result[0]
        if current_balance < amount:
            return jsonify({"error": "Insufficient balance"}), 400
        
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
        
        return jsonify({
            "message": "Purchase successful",
            "transaction_id": cursor.lastrowid,
            "amount": amount,
            "new_balance": new_balance
        })
        
    finally:
        conn.close()

@app.route('/users/<int:user_id>/sell', methods=['POST'])
def sell(user_id):
    """Registra uma venda"""
    data = request.get_json()
    
    if not data or 'amount' not in data:
        return jsonify({"error": "Amount required"}), 400
    
    amount = data['amount']
    
    if amount <= 0:
        return jsonify({"error": "Amount must be positive"}), 400
    
    conn = sqlite3.connect('flask_crud.db')
    cursor = conn.cursor()
    
    try:
        # Verifica se usuário existe
        cursor.execute("SELECT balance FROM users WHERE id = ?", (user_id,))
        result = cursor.fetchone()
        
        if not result:
            return jsonify({"error": "User not found"}), 404
        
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
        
        return jsonify({
            "message": "Sale successful",
            "transaction_id": cursor.lastrowid,
            "amount": amount,
            "new_balance": new_balance
        })
        
    finally:
        conn.close()

if __name__ == "__main__":
    app.run(host="0.0.0.0", port=8000, debug=True)
