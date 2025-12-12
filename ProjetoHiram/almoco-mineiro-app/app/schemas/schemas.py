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

class ConvidadoUpdate(BaseModel):
    """Modelo para atualização parcial de um convidado."""
    nome: Optional[str] = None
    num_convite: Optional[str] = None
    status_pagamento: Optional[str] = None
    forma_pagamento: Optional[str] = None

class Convidado(ConvidadoBase):
    """Estrutura completa para exibição."""
    id: int
    checked_in: Optional[bool] 
    # ... (outros campos)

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
