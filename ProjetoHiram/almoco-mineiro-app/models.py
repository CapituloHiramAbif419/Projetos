from sqlalchemy import Column, Integer, String, Float, Boolean
from database import Base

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
    valor_pago = Column(Float, default=0.0) # Valor pago pelo ingresso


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

# =========================================================================
# 3. MODELO DE DESPESAS (Cálculos Financeiros)
# =========================================================================

class DBDespesa(Base):
    """Modelo para despesas operacionais (Cozinheiro, Perda, etc)."""
    __tablename__ = "despesas"

    id = Column(Integer, primary_key=True, index=True)
    descricao = Column(String)
    valor = Column(Float)
    categoria = Column(String) # Ex: "Bebidas", "Convites", "Perda", "Cozinheiro", "Outros"
    data = Column(String) # Armazenaremos como string ISO ou similar por simplicidade


# =========================================================================
# 4. MODELO DE COMANDAS (Consumo no Evento)
# =========================================================================

class DBComanda(Base):
    """Modelo para as comandas (fichas de consumo)."""
    __tablename__ = "comandas"

    id = Column(Integer, primary_key=True, index=True)
    nome_responsavel = Column(String, index=True) # Nome da pessoa ou "Mesa X"
    convidado_id = Column(Integer, nullable=True) # Opcional: Link com convidado
    tipo = Column(String) # 'Capitulo' ou 'Convidado'
    status = Column(String, default="Aberta") # 'Aberta', 'Quitada'
    forma_pagamento = Column(String, nullable=True) # 'Pix', 'Dinheiro', etc. (só preenche ao quitar)
    
    # Relacionamento com itens (opcional, mas útil se quisermos carregar tudo junto)
    # items = relationship("DBItemComanda", back_populates="comanda")

class DBItemComanda(Base):
    """Itens consumidos em uma comanda."""
    __tablename__ = "itens_comanda"

    id = Column(Integer, primary_key=True, index=True)
    comanda_id = Column(Integer, index=True) # FK manual por simplicidade
    produto_id = Column(Integer)
    quantidade = Column(Integer)
    valor_unitario = Column(Float) # Preço no momento da venda

# =========================================================================
# 5. MODELO DE CONFIGURAÇÃO (App Config)
# =========================================================================

class DBConfig(Base):
    """Modelo para configurações gerais do app (Key-Value)."""
    __tablename__ = "config"

    key = Column(String, primary_key=True, index=True)
    value = Column(String)