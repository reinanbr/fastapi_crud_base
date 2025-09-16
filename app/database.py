from sqlalchemy import create_engine
from sqlalchemy.orm import sessionmaker
from .models import Base

# Configuração do banco SQLite
DATABASE_URL = "sqlite:///./fastapi_crud.db"

# Criação do engine
engine = create_engine(
    DATABASE_URL, 
    connect_args={"check_same_thread": False}  # Necessário para SQLite
)

# Session maker
SessionLocal = sessionmaker(autocommit=False, autoflush=False, bind=engine)

# Criar as tabelas
def create_tables():
    Base.metadata.create_all(bind=engine)

# Dependency para obter sessão do banco
def get_db():
    db = SessionLocal()
    try:
        yield db
    finally:
        db.close()
