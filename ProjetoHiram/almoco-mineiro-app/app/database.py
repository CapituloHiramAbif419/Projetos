from sqlalchemy import create_engine
from sqlalchemy.orm import sessionmaker
from sqlalchemy.ext.declarative import declarative_base

# 1. Configuração do Banco de Dados SQLite
# O arquivo será criado na raiz do projeto (ex: ./almoco_mineiro.db)
SQLALCHEMY_DATABASE_URL = "sqlite:///./almoco_mineiro.db"

# engine é o ponto de conexão principal do SQLAlchemy
engine = create_engine(
    SQLALCHEMY_DATABASE_URL, connect_args={"check_same_thread": False}
)

# SessionLocal será usado para criar sessões de banco de dados
SessionLocal = sessionmaker(autocommit=False, autoflush=False, bind=engine)

# Base é a classe base para os modelos de dados
Base = declarative_base()

# Função auxiliar para obter a sessão do DB (será usada nas rotas do FastAPI)
def get_db():
    db = SessionLocal()
    try:
        yield db
    finally:
        # Garante que a sessão é fechada para liberar o recurso
        db.close()
