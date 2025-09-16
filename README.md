# FastAPI CRUD Base com Teste de Carga Gatling

Este projeto implementa uma API CRUD completa usando FastAPI (com implementação alternativa em Flask) com autenticação JWT e inclui testes de carga usando Gatling.

**Nota**: Devido a conflitos de compatibilidade entre Python 3.13 e algumas versões do FastAPI/Pydantic, também foi incluída uma implementação funcional usando Flask.

## Estrutura do Projeto

```
fastapi_crud_base/
├── app/
│   ├── __init__.py
│   ├── main.py          # Aplicação principal FastAPI (com problemas de compatibilidade)
│   ├── models.py        # Modelos SQLAlchemy
│   ├── schemas.py       # Esquemas Pydantic
│   ├── database.py      # Configuração do banco de dados
│   ├── auth.py          # Sistema de autenticação JWT
│   └── routes.py        # Endpoints da API
├── gatling/
│   └── simulations/
│       ├── RegisterLoadTest.scala     # Teste de 10k usuários simultâneos
│       ├── FullApiLoadTest.scala      # Teste completo da API
│       └── SimpleRegisterTest.scala   # Teste simplificado para demonstração
├── flask_app.py         # Implementação funcional usando Flask
├── test_api.sh          # Script de teste da API
├── requirements.txt     # Dependências FastAPI
├── flask_requirements.txt # Dependências Flask
├── run.sh              # Script para executar FastAPI
└── README.md           # Este arquivo
```

## Funcionalidades da API

### Modelos de Dados

- **User**: id, username (único), password_hash, balance
- **Transaction**: id, user_id, type ('buy'/'sell'), amount, timestamp

### Endpoints

- `GET /` - Endpoint raiz
- `GET /health` - Health check
- `POST /register` - Cria novo usuário (saldo inicial: 1000.0)
- `POST /login` - Autentica usuário
- `GET /users/{user_id}/balance` - Retorna saldo do usuário
- `POST /users/{user_id}/buy` - Registra compra com validação de saldo
- `POST /users/{user_id}/sell` - Registra venda

## Configuração e Execução

### 1. Pré-requisitos

- Python 3.8+ (testado com 3.13)
- Java 11+ (para Gatling)
- Gatling (última versão)

### 2. Instalação das Dependências Python

```bash
# Criar ambiente virtual (recomendado)
python -m venv .venv
source .venv/bin/activate  # Linux/Mac
# ou
.venv\Scripts\activate     # Windows

# Para Flask (recomendado - funciona):
pip install flask==2.3.2

# Para FastAPI (pode ter problemas de compatibilidade):
pip install -r requirements.txt
```

### 3. Executar a API

#### Usando Flask (Recomendado - Funciona):
```bash
python flask_app.py
```

#### Usando FastAPI (pode ter problemas):
```bash
# Opção 1: Usando uvicorn diretamente
uvicorn app.main:app --host 0.0.0.0 --port 8000 --reload

# Opção 2: Usando o script
./run.sh
```

A API estará disponível em: http://localhost:8000

### 4. Testar a API

```bash
# Executar script de teste
./test_api.sh

# Ou manualmente:
curl -X GET http://localhost:8000/health
curl -X POST http://localhost:8000/register \
  -H "Content-Type: application/json" \
  -d '{"username": "testuser", "password": "password123"}'
```

### 5. Instalar e Configurar Gatling

#### Linux/Mac:
```bash
# Baixar Gatling
wget https://repo1.maven.org/maven2/io/gatling/highcharts/gatling-charts-highcharts-bundle/3.9.5/gatling-charts-highcharts-bundle-3.9.5-bundle.zip
unzip gatling-charts-highcharts-bundle-3.9.5-bundle.zip
cd gatling-charts-highcharts-bundle-3.9.5

# Copiar arquivos de simulação
cp /path/to/projeto/gatling/simulations/*.scala user-files/simulations/
```

### 6. Executar Testes de Carga

**IMPORTANTE**: Certifique-se de que a API está rodando antes de executar os testes!

#### Teste simplificado (100 usuários):
```bash
# No diretório do Gatling
./bin/gatling.sh  # Linux/Mac
# Selecionar: SimpleRegisterTest
```

#### Teste de 10.000 usuários simultâneos:
```bash
# No diretório do Gatling
./bin/gatling.sh  # Linux/Mac
# Selecionar: RegisterLoadTest
```

### 7. Visualizar Relatórios

Após a execução, os relatórios HTML estarão em:
```
gatling-charts-highcharts-bundle-X.X.X/results/
```

## Problemas de Compatibilidade e Soluções

### Problema: FastAPI com Python 3.13
**Erro**: `ValueError: 'not' is not a valid parameter name`

**Solução**: Use a implementação Flask (`flask_app.py`) que é totalmente funcional.

### Problema: Dependências conflitantes
**Solução**: Use o ambiente virtual e as versões específicas fornecidas.

## Características Técnicas

### Implementação Flask
- API REST completa
- SQLite com queries diretas
- Hashing de senhas com SHA-256
- Validação de entrada manual
- Operações atômicas de banco

### Implementação FastAPI (original)
- Autenticação JWT com Bearer tokens
- Hashing de senhas com bcrypt
- Validação de entrada com Pydantic
- SQLAlchemy ORM
- Transações atômicas

## Exemplos de Uso

### Registrar usuário:
```bash
curl -X POST "http://localhost:8000/register" \
     -H "Content-Type: application/json" \
     -d '{"username": "testuser", "password": "password123"}'
```

### Fazer login:
```bash
curl -X POST "http://localhost:8000/login" \
     -H "Content-Type: application/json" \
     -d '{"username": "testuser", "password": "password123"}'
```

### Verificar saldo:
```bash
curl -X GET "http://localhost:8000/users/1/balance"
```

### Fazer uma compra:
```bash
curl -X POST "http://localhost:8000/users/1/buy" \
     -H "Content-Type: application/json" \
     -d '{"amount": 100.0}'
```

## Métricas dos Testes

### SimpleRegisterTest (100 usuários):
- **Objetivo**: 100 registros em 10 segundos
- **Critérios**: Taxa de sucesso > 90%

### RegisterLoadTest (10.000 usuários):
- **Objetivo**: 10.000 registros simultâneos em 30 segundos
- **Critérios**: 
  - Tempo máximo: 5s
  - Tempo médio: 1s
  - 95% das requisições < 2s
  - Taxa de sucesso > 95%

## Arquivos Principais

- `flask_app.py` - **Implementação funcional principal**
- `test_api.sh` - Script de teste da API
- `app/main.py` - Implementação FastAPI (com problemas)
- `gatling/simulations/` - Testes de carga Gatling

## Status do Projeto

✅ **Funcional**: Flask API
✅ **Funcional**: Testes de carga Gatling
⚠️ **Problemas**: FastAPI com Python 3.13

**Recomendação**: Use a implementação Flask para demonstrações e testes funcionais.
