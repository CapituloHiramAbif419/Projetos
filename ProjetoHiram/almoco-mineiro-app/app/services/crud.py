from sqlalchemy.orm import Session
from app.models import models
from app.schemas import schemas
import csv
from io import StringIO

# =========================================================================
# 1. FUNÇÕES DE CONVIDADOS (CHECK-IN)
# =========================================================================

def get_convidado_by_num_convite(db: Session, num_convite: str):
    """Busca um convidado pelo número do convite."""
    return db.query(models.DBConvidado).filter(models.DBConvidado.num_convite == num_convite).first()

def get_convidados(db: Session, skip: int = 0, limit: int = 100):
    """Busca a lista de todos os convidados."""
    return db.query(models.DBConvidado).offset(skip).limit(limit).all()

def create_convidado(db: Session, convidado: schemas.ConvidadoBase):
    """Cria um novo convidado (Admin - para popular a lista mestra)."""
    db_convidado = models.DBConvidado(
        nome=convidado.nome,
        num_convite=convidado.num_convite,
        status_pagamento=convidado.status_pagamento,
        forma_pagamento=convidado.forma_pagamento
    )
    db.add(db_convidado)
    db.commit()
    db.refresh(db_convidado)
    return db_convidado

def check_in_convidado(db: Session, num_convite: str):
    """Atualiza o status de check-in de um convidado."""
    db_convidado = get_convidado_by_num_convite(db, num_convite)
    if db_convidado:
        if db_convidado.checked_in:
            return None # Já fez check-in

        db_convidado.checked_in = True
        db.commit()
        db.refresh(db_convidado)
        return db_convidado
    return False # Convidado não encontrado


# =========================================================================
# 2. FUNÇÕES DE PRODUTOS (PDV/ESTOQUE)
# =========================================================================

def get_produtos(db: Session, skip: int = 0, limit: int = 100):
    """Busca a lista de todos os produtos."""
    return db.query(models.DBProduto).offset(skip).limit(limit).all()

def get_produto_by_id(db: Session, produto_id: int):
    """Busca um produto pelo ID."""
    return db.query(models.DBProduto).filter(models.DBProduto.id == produto_id).first()

def create_produto(db: Session, produto: schemas.ProdutoBase):
    """Cria um novo produto no estoque, COPIANDO o inicial para o atual."""
    
    db_produto = models.DBProduto(
        nome=produto.nome,
        custo=produto.custo,
        preco_venda=produto.preco_venda,
        
        # GARANTIA: Copia o valor de entrada para o estoque_inicial e estoque_atual
        estoque_inicial=produto.estoque_inicial, 
        estoque_atual=produto.estoque_inicial, # Estoque atual é igual ao inicial no cadastro
        
        categoria=produto.categoria
    )
    db.add(db_produto)
    db.commit() # ESTE COMMIT DEVE ESTAR AQUI!
    db.refresh(db_produto)
    return db_produto

def update_estoque_venda(db: Session, produto_id: int, quantidade_vendida: int):
    """Atualiza o estoque após uma venda (SEM COMMIT)."""
    db_produto = get_produto_by_id(db, produto_id)
    
    # Garante que estoque_atual é um número
    estoque_atual = db_produto.estoque_atual if db_produto and db_produto.estoque_atual is not None else 0
    
    if db_produto and estoque_atual >= quantidade_vendida:
        db_produto.estoque_atual = estoque_atual - quantidade_vendida
        # db.commit() -> REMOVIDO para garantir transação atômica no processar_venda
        # db.refresh(db_produto) -> Não necessário aqui se não comitamos
        return db_produto
    return None # Produto não encontrado ou estoque insuficiente

# =========================================================================
# 3. FUNÇÕES DE ATUALIZAR (PDV/ESTOQUE)
# =========================================================================

def processar_venda(db: Session, venda: schemas.VendaRequest):
    """Processa uma venda completa, garantindo que o estoque seja decrementado atomicamente."""
    itens_vendidos = []
    
    try:
        for item in venda.itens:
            # 1. Tenta atualizar o estoque (apenas na sessão)
            db_produto = update_estoque_venda(db, item.produto_id, item.quantidade)
            
            if not db_produto:
                # Se falhar, levanta erro que causará rollback no except
                produto_info = get_produto_by_id(db, item.produto_id)
                
                if not produto_info:
                    raise ValueError(f"Produto com ID {item.produto_id} não encontrado.")
                else:
                    raise ValueError(
                        f"Estoque insuficiente para {produto_info.nome}. Disponível: {produto_info.estoque_atual}"
                    )
            
            # 2. Registra o item vendido para o resumo
            itens_vendidos.append({
                "nome": db_produto.nome,
                "quantidade": item.quantidade,
                "preco_unitario": db_produto.preco_venda,
                "subtotal": item.quantidade * db_produto.preco_venda,
            })

        # Se chegou até aqui, todos os itens têm estoque.
        # Agora salvamos tudo de uma vez.
        db.commit()
        
        total_geral = sum(item['subtotal'] for item in itens_vendidos)

        return {
            "status": "Venda concluída",
            "itens": itens_vendidos,
            "total_geral": total_geral,
            "forma_pagamento": venda.forma_pagamento
        }

    except Exception as e:
        db.rollback() # Desfaz qualquer alteração no estoque feita no loop
        raise e
    
# =========================================================================
# 4. FUNÇÕES DE Relatórios (PDV/ESTOQUE)
# =========================================================================

def get_relatorio_produtos_vendidos(db: Session):
    """Gera um relatório de resumo de estoque, vendas e lucro, TRATANDO NULOS."""
    
    produtos = db.query(models.DBProduto).all()
    
    total_receita_potencial = 0.0
    total_custo_inicial = 0.0
    detalhes_relatorio = []

    for p in produtos:
        # GARANTIA MÁXIMA CONTRA None: Use o OR 0.0 para garantir que é um número.
        estoque_inicial = float(p.estoque_inicial or 0.0)
        estoque_atual = float(p.estoque_atual or 0.0)
        preco_venda = float(p.preco_venda or 0.0)
        custo = float(p.custo or 0.0)
        
        vendidos = estoque_inicial - estoque_atual 
        
        # Só calcula se a venda for positiva (ou seja, não pode ter estoque negativo)
        if vendidos < 0:
            vendidos = 0 # Previne erros de cálculo com estoque negativo

        total_receita_potencial += (vendidos * preco_venda)
        total_custo_inicial += (vendidos * custo)

        detalhes_relatorio.append({
            "nome": p.nome,
            "vendido": vendidos,
            "restante": estoque_atual,
            "receita_item": vendidos * preco_venda
        })

    relatorio = {
        "receita_vendas_estimada": total_receita_potencial,
        "custo_mercadoria_vendida": total_custo_inicial,
        "lucro_bruto_estimado": total_receita_potencial - total_custo_inicial,
        "detalhe_estoque": detalhes_relatorio
    }
    
    return relatorio

# =========================================================================
# 5. FUNÇÕES DE IMPORTAÇÃO (MASSA)
# =========================================================================

def importar_convidados_em_massa(db: Session, file_contents: bytes, filename: str):
    """Lê dados de CSV ou Excel usando Pandas e importa para o DB."""
    import pandas as pd
    import io

    try:
        if filename.endswith('.csv'):
            df = pd.read_csv(io.BytesIO(file_contents))
        elif filename.endswith(('.xls', '.xlsx')):
            df = pd.read_excel(io.BytesIO(file_contents))
        else:
            raise ValueError("Formato de arquivo não suportado. Use CSV ou Excel.")
            
        # Normalização de colunas (remove espaços e converte para minúsculas para facilitar)
        # Mas vamos tentar mapear direto pelos nomes esperados
        
        contagem = 0
        db.begin()
        
        for index, row in df.iterrows():
            # Tenta encontrar as colunas por nomes prováveis
            # Nr Convite, Nome, Sts. Pagamento, Forma de Pagamento
            
            # Helper para buscar valor independente de case ou espaços extras
            def get_val(possible_names, default):
                for col in df.columns:
                    if col.strip() in possible_names:
                        val = row[col]
                        return str(val).strip() if pd.notna(val) else default
                return default

            num_convite = get_val(['Nr Convite', 'Numero Convite', 'Convite'], f"TEMP_{index}")
            nome = get_val(['Nome', 'Nome Convidado'], f"Convidado {index}")
            status_pag = get_val(['Sts. Pagamento', 'Status', 'Status Pagamento'], 'Aguardando')
            forma_pag = get_val(['Forma de Pagamento', 'Pagamento'], 'Não Informado')

            convidado_data = schemas.ConvidadoBase(
                nome=nome,
                num_convite=num_convite,
                status_pagamento=status_pag,
                forma_pagamento=forma_pag
            )
            
            existing = get_convidado_by_num_convite(db, convidado_data.num_convite)
            
            if not existing:
                create_convidado(db, convidado_data)
                contagem += 1
        
        db.commit()
        return contagem

    except Exception as e:
        db.rollback()
        raise e
