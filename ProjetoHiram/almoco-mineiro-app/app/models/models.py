from sqlalchemy import Column, Integer, String, Float, Boolean, ForeignKey
from sqlalchemy.orm import relationship
from pydantic import BaseModel, Field

from app.database import Base # Importa a Base que definimos em database.py

# =========================================================================
# 1. MODELO DE CONVIDADOS (Tabela de Check-in)
# =========================================================================


class DBConvidado(Base):
    """Modelo para a lista mestra de convites."""
    __tablename__ = "convidados"

    id = Column(Integer, primary_key=True, index=True)
    nome = Column(String, index=True)
    num_convite = Column(String, unique=True, index=True) # Para sorteio
    status_pagamento = Column(String) # Pago, Aguardando, Isento
    forma_pagamento = Column(String) # Digital, Cédula, Isento
    checked_in = Column(Boolean, default=False) # Se a pessoa já entrou no evento


# =========================================================================
# 2. MODELO DE PRODUTOS (Tabela de Estoque)
# =========================================================================

class DBProduto(Base):
    """Modelo para as bebidas e doces (Estoque/PDV)."""
    __tablename__ = "produtos"

    id = Column(Integer, primary_key=True, index=True)
    nome = Column(String, unique=True, index=True)
    custo = Column(Float)
    preco_venda = Column(Float)
    
    # GARANTIR QUE ESTOQUE É INTEIRO!
    estoque_inicial = Column(Integer) 
    estoque_atual = Column(Integer)
    
    categoria = Column(String)
