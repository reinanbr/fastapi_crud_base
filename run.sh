#!/bin/bash

# Script para executar a aplicação FastAPI
echo "Starting FastAPI CRUD Application..."

# Verificar se o ambiente virtual existe
if [ ! -d "venv" ]; then
    echo "Creating virtual environment..."
    python3 -m venv venv
fi

# Ativar ambiente virtual
echo "Activating virtual environment..."
source venv/bin/activate

# Instalar dependências
echo "Installing dependencies..."
pip install -r requirements.txt

# Executar aplicação
echo "Starting FastAPI server..."
echo "API will be available at: http://localhost:8000"
echo "API Documentation: http://localhost:8000/docs"
echo "Press Ctrl+C to stop the server"
echo ""

uvicorn app.main:app --host 0.0.0.0 --port 8000 --reload
