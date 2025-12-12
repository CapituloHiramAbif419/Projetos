from pydantic import BaseModel, Field
from typing import List, Optional

# =========================================================================
# 1. MODELOS DE CONVIDADOS (Check-in)
# =========================================================================

class ConvidadoBase(BaseModel):
    """Estrutura base para receber dados de um novo convidado."""
    nome: str
    num_convite: str = Field(..., max_length=10)
    status_pagamento: str # Ex: "Pago", "Aguardando"
    forma_pagamento: str # Ex: "Digital", "Cédula", "Isento"
    valor_pago: float = 0.0 # Novo campo

class Convidado(ConvidadoBase):
    """Estrutura completa para exibição."""
    id: int
    checked_in: Optional[bool] 
    
    class Config:
        from_attributes = True

class CheckInRequest(BaseModel):
    """Modelo usado para validar a entrada na rota de Check-in."""
    num_convite: str = Field(..., max_length=10)


# =========================================================================
# 2. MODELOS DE PRODUTOS (PDV e Estoque)
# =========================================================================

class ProdutoBase(BaseModel):
    """Estrutura base para criar um novo produto no DB."""
    nome: str = Field(..., min_length=2)
    custo: float = Field(..., gt=0)
    preco_venda: float = Field(..., gt=0)
    
    # GARANTIR QUE ESTOQUE É INTEIRO!
    estoque_inicial: int = Field(..., ge=0)
    
    categoria: str

class Produto(ProdutoBase):
    """Estrutura completa para exibição."""
    id: int

    # O CAMPO QUE ESTAVA FALTANDO NA RESPOSTA DA API
    estoque_atual: int
    
    class Config:
        from_attributes = True

class VendaItem(BaseModel):
    """Modelo para registrar um item vendido no PDV."""
    produto_id: int
    quantidade: int = Field(..., gt=0)

class VendaRequest(BaseModel):
    """Modelo para registrar uma transação completa no PDV."""
    itens: List[VendaItem]
    forma_pagamento: str = Field(..., max_length=50) # Ex: "Dinheiro", "Pix"


# =========================================================================
# 3. MODELOS DE DESPESAS (Cálculos)
# =========================================================================

class DespesaBase(BaseModel):
    """Estrutura base para criar uma nova despesa."""
    descricao: str
    valor: float = Field(..., ge=0) # Alterado de gt=0 para ge=0 para aceitar 0.0
    categoria: str # Ex: "Bebidas", "Convites", "Perda", "Cozinheiro"

class Despesa(DespesaBase):
    """Estrutura completa para exibição."""
    id: int
    descricao: Optional[str] = "Sem descrição" # Robustez
    categoria: Optional[str] = "Outros" # Robustez
    data: Optional[str] = None # Default None para evitar erro se nulo
    valor: Optional[float] = 0.0 # Robustez contra NULL no DB

    class Config:
        from_attributes = True


# =========================================================================
# 4. SCHEMAS DE COMANDAS
# =========================================================================

class ItemComandaBase(BaseModel):
    produto_id: int
    quantidade: int

class ItemComandaCreate(ItemComandaBase):
    pass

class ItemComanda(ItemComandaBase):
    id: int
    comanda_id: int
    valor_unitario: float
    nome_produto: str = None # Para facilitar exibição no front

    class Config:
        from_attributes = True

class ComandaBase(BaseModel):
    nome_responsavel: str
    tipo: str # 'Capitulo' ou 'Convidado'
    convidado_id: Optional[int] = None

class ComandaCreate(ComandaBase):
    pass

class Comanda(ComandaBase):
    id: int
    status: str
    forma_pagamento: Optional[str] = None
    itens: List[ItemComanda] = []
    total: float = 0.0

    class Config:
        from_attributes = True

# =========================================================================
# 5. SCHEMAS DE CONFIGURAÇÃO (APP CONFIG)
from pydantic import BaseModel, Field
from typing import List, Optional

# =========================================================================
# 1. MODELOS DE CONVIDADOS (Check-in)
# =========================================================================

class ConvidadoBase(BaseModel):
    """Estrutura base para receber dados de um novo convidado."""
    nome: str
    num_convite: str = Field(..., max_length=10)
    status_pagamento: str # Ex: "Pago", "Aguardando"
    forma_pagamento: str # Ex: "Digital", "Cédula", "Isento"
    valor_pago: float = 0.0 # Novo campo

class Convidado(ConvidadoBase):
    """Estrutura completa para exibição."""
    id: int
    checked_in: Optional[bool] 
    
    class Config:
        from_attributes = True

class CheckInRequest(BaseModel):
    """Modelo usado para validar a entrada na rota de Check-in."""
    num_convite: str = Field(..., max_length=10)


# =========================================================================
# 2. MODELOS DE PRODUTOS (PDV e Estoque)
# =========================================================================

class ProdutoBase(BaseModel):
    """Estrutura base para criar um novo produto no DB."""
    nome: str = Field(..., min_length=2)
    custo: float = Field(..., gt=0)
    preco_venda: float = Field(..., gt=0)
    
    # GARANTIR QUE ESTOQUE É INTEIRO!
    estoque_inicial: int = Field(..., ge=0)
    
    categoria: str

class Produto(ProdutoBase):
    """Estrutura completa para exibição."""
    id: int

    # O CAMPO QUE ESTAVA FALTANDO NA RESPOSTA DA API
    estoque_atual: int
    
    class Config:
        from_attributes = True

class VendaItem(BaseModel):
    """Modelo para registrar um item vendido no PDV."""
    produto_id: int
    quantidade: int = Field(..., gt=0)

class VendaRequest(BaseModel):
    """Modelo para registrar uma transação completa no PDV."""
    itens: List[VendaItem]
    forma_pagamento: str = Field(..., max_length=50) # Ex: "Dinheiro", "Pix"


# =========================================================================
# 3. MODELOS DE DESPESAS (Cálculos)
# =========================================================================

class DespesaBase(BaseModel):
    """Estrutura base para criar uma nova despesa."""
    descricao: str
    valor: float = Field(..., ge=0) # Alterado de gt=0 para ge=0 para aceitar 0.0
    categoria: str # Ex: "Bebidas", "Convites", "Perda", "Cozinheiro"

class Despesa(DespesaBase):
    """Estrutura completa para exibição."""
    id: int
    descricao: Optional[str] = "Sem descrição" # Robustez
    categoria: Optional[str] = "Outros" # Robustez
    data: Optional[str] = None # Default None para evitar erro se nulo
    valor: Optional[float] = 0.0 # Robustez contra NULL no DB

    class Config:
        from_attributes = True


# =========================================================================
# 4. SCHEMAS DE COMANDAS
# =========================================================================

class ItemComandaBase(BaseModel):
    produto_id: int
    quantidade: int

class ItemComandaCreate(ItemComandaBase):
    pass

class ItemComanda(ItemComandaBase):
    id: int
    comanda_id: int
    valor_unitario: float
    nome_produto: str = None # Para facilitar exibição no front

    class Config:
        from_attributes = True

class ComandaBase(BaseModel):
    nome_responsavel: str
    tipo: str # 'Capitulo' ou 'Convidado'
    convidado_id: Optional[int] = None

class ComandaCreate(ComandaBase):
    pass

class Comanda(ComandaBase):
    id: int
    status: str
    forma_pagamento: Optional[str] = None
    itens: List[ItemComanda] = []
    total: float = 0.0

    class Config:
        from_attributes = True

# =========================================================================
# 5. SCHEMAS DE CONFIGURAÇÃO (APP CONFIG)
# =========================================================================

class ConfigBase(BaseModel):
    key: str
    value: str

class Config(ConfigBase):
    class Config:
        from_attributes = True

class ComandaPagamento(BaseModel):
    forma_pagamento: str