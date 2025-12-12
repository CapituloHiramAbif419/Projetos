from sqlalchemy.orm import Session
from sqlalchemy import func
import models, schemas
import csv
from io import StringIO
from datetime import datetime

# =========================================================================
# 1. FUNÇÕES DE CONVIDADOS
# =========================================================================

def get_convidado(db: Session, convidado_id: int):
    return db.query(models.DBConvidado).filter(models.DBConvidado.id == convidado_id).first()

def get_convidado_by_num_convite(db: Session, num_convite: str):
    return db.query(models.DBConvidado).filter(models.DBConvidado.num_convite == num_convite).first()

def get_convidados(db: Session, skip: int = 0, limit: int = 1000):
    return db.query(models.DBConvidado).offset(skip).limit(limit).all()

def create_convidado(db: Session, convidado: schemas.ConvidadoBase):
    db_convidado = models.DBConvidado(
        nome=convidado.nome,
        num_convite=convidado.num_convite,
        status_pagamento=convidado.status_pagamento,
        forma_pagamento=convidado.forma_pagamento,
        valor_pago=convidado.valor_pago
    )
    db.add(db_convidado)
    db.commit()
    db.refresh(db_convidado)
    return db_convidado

def update_convidado(db: Session, convidado_id: int, convidado_data: schemas.ConvidadoBase):
    db_convidado = get_convidado(db, convidado_id)
    if not db_convidado:
        return None
    
    db_convidado.nome = convidado_data.nome
    db_convidado.num_convite = convidado_data.num_convite
    db_convidado.status_pagamento = convidado_data.status_pagamento
    db_convidado.forma_pagamento = convidado_data.forma_pagamento
    db_convidado.valor_pago = convidado_data.valor_pago
    
    db.commit()
    db.refresh(db_convidado)
    return db_convidado

def check_in_convidado(db: Session, num_convite: str):
    db_convidado = get_convidado_by_num_convite(db, num_convite)
    if not db_convidado:
        return False # Não encontrado
    
    if db_convidado.checked_in:
        return None # Já fez check-in
        
    db_convidado.checked_in = True
    db.commit()
    db.refresh(db_convidado)
    return db_convidado

# =========================================================================
# 2. FUNÇÕES DE PRODUTOS (ESTOQUE)
# =========================================================================

def get_produto_by_id(db: Session, produto_id: int):
    return db.query(models.DBProduto).filter(models.DBProduto.id == produto_id).first()

def get_produtos(db: Session, skip: int = 0, limit: int = 100):
    return db.query(models.DBProduto).offset(skip).limit(limit).all()

def create_produto(db: Session, produto: schemas.ProdutoBase):
    db_produto = models.DBProduto(
        nome=produto.nome,
        custo=produto.custo,
        preco_venda=produto.preco_venda,
        estoque_inicial=produto.estoque_inicial, 
        estoque_atual=produto.estoque_inicial,
        categoria=produto.categoria
    )
    db.add(db_produto)
    db.commit()
    db.refresh(db_produto)
    return db_produto

def update_estoque_venda(db: Session, produto_id: int, quantidade_vendida: int):
    db_produto = get_produto_by_id(db, produto_id)
    if db_produto and db_produto.estoque_atual >= quantidade_vendida:
        db_produto.estoque_atual -= quantidade_vendida
        db.commit()
        db.refresh(db_produto)
        return db_produto
    return None

# =========================================================================
# 3. FUNÇÕES DE ATUALIZAR (PDV/ESTOQUE)
# =========================================================================

def processar_venda(db: Session, venda: schemas.VendaRequest):
    itens_vendidos = []
    
    for item in venda.itens:
        db_produto = update_estoque_venda(db, item.produto_id, item.quantidade)
        
        if not db_produto:
            db.rollback() 
            produto_info = get_produto_by_id(db, item.produto_id)
            if not produto_info:
                raise ValueError(f"Produto com ID {item.produto_id} não encontrado.")
            else:
                raise ValueError(
                    f"Estoque insuficiente para {produto_info.nome}. Disponível: {produto_info.estoque_atual}"
                )
        
        itens_vendidos.append({
            "nome": db_produto.nome,
            "quantidade": item.quantidade,
            "preco_unitario": db_produto.preco_venda,
            "subtotal": item.quantidade * db_produto.preco_venda,
        })

    total_geral = sum(item['subtotal'] for item in itens_vendidos)

    return {
        "status": "Venda concluída",
        "itens": itens_vendidos,
        "total_geral": total_geral,
        "forma_pagamento": venda.forma_pagamento
    }
    
# =========================================================================
# 4. FUNÇÕES DE DESPESAS (CÁLCULOS)
# =========================================================================

def create_despesa(db: Session, despesa: schemas.DespesaBase):
    db_despesa = models.DBDespesa(
        descricao=despesa.descricao,
        valor=despesa.valor,
        categoria=despesa.categoria,
        data=datetime.now().isoformat()
    )
    db.add(db_despesa)
    db.commit()
    db.refresh(db_despesa)
    return db_despesa

def get_despesas(db: Session):
    return db.query(models.DBDespesa).all()

def delete_despesa(db: Session, despesa_id: int):
    db_despesa = db.query(models.DBDespesa).filter(models.DBDespesa.id == despesa_id).first()
    if db_despesa:
        db.delete(db_despesa)
        db.commit()
        return True
    return False
    
# =========================================================================
# 5. FUNÇÕES DE Relatórios (PDV/ESTOQUE + FINANCEIRO)
# =========================================================================

def get_relatorio_produtos_vendidos(db: Session):
    """Gera um relatório de resumo de estoque, vendas e lucro, TRATANDO NULOS."""
    
    # 1. Dados de Produtos
    produtos = db.query(models.DBProduto).all()
    
    total_receita_produtos = 0.0
    total_custo_produtos = 0.0
    detalhes_estoque = []

    for p in produtos:
        estoque_inicial = float(p.estoque_inicial or 0.0)
        estoque_atual = float(p.estoque_atual or 0.0)
        preco_venda = float(p.preco_venda or 0.0)
        custo = float(p.custo or 0.0)
        
        vendidos = estoque_inicial - estoque_atual 
        if vendidos < 0: vendidos = 0 

        total_receita_produtos += (vendidos * preco_venda)
        total_custo_produtos += (vendidos * custo)

        detalhes_estoque.append({
            "nome": p.nome,
            "vendido": vendidos,
            "restante": estoque_atual,
            "receita_item": vendidos * preco_venda
        })

    # 2. Dados de Ingressos (Receita)
    convidados = db.query(models.DBConvidado).all()
    receita_ingressos = sum(float(c.valor_pago or 0.0) for c in convidados)

    # 3. Dados de Despesas (Operacionais)
    despesas = db.query(models.DBDespesa).all()
    total_despesas = sum(float(d.valor or 0.0) for d in despesas)

    # 4. Cálculos Finais
    lucro_bruto_produtos = total_receita_produtos - total_custo_produtos
    
    lucro_liquido = (lucro_bruto_produtos + receita_ingressos) - total_despesas

    # 5. Info Comandas (Extra)
    comandas = db.query(models.DBComanda).all()
    total_comandas_abertas = 0.0
    total_comandas_quitadas = 0.0
    
    itens_comanda = db.query(models.DBItemComanda).all()
    map_comanda_status = {c.id: c.status for c in comandas}
    
    for item in itens_comanda:
        status = map_comanda_status.get(item.comanda_id, "Aberta")
        valor = item.quantidade * item.valor_unitario
        if status == "Quitada":
            total_comandas_quitadas += valor
        else:
            total_comandas_abertas += valor

    relatorio = {
        "receita_vendas_estimada": total_receita_produtos,
        "custo_mercadoria_vendida": total_custo_produtos,
        "lucro_bruto_produtos": lucro_bruto_produtos,
        "detalhe_estoque": detalhes_estoque,
        "receita_ingressos": receita_ingressos,
        "total_despesas": total_despesas,
        "lucro_liquido": lucro_liquido,
        "info_comandas": {
            "abertas": total_comandas_abertas,
            "quitadas": total_comandas_quitadas
        }
    }
    
    return relatorio

# =========================================================================
# 6. FUNÇÕES DE IMPORTAÇÃO (MASSA)
# =========================================================================

def importar_convidados_em_massa(db: Session, csv_data: str):
    csv_file = StringIO(csv_data)
    reader = csv.DictReader(csv_file)
    
    contagem = 0
    db.begin()
    
    try:
        for i, row in enumerate(reader):
            num_convite = row.get('Nr Convite', f"TEMP_{i + 1}").strip()
            valor_str = row.get('Valor', '0').replace('R$', '').replace(',', '.').strip()
            try:
                valor_pago = float(valor_str)
            except:
                valor_pago = 0.0

            convidado_data = schemas.ConvidadoBase(
                nome=row.get('Nome', f"Convidado {i+1}").strip(),
                num_convite=num_convite, 
                status_pagamento=row.get('Sts. Pagamento', 'Aguardando Pagamento').strip(),
                forma_pagamento=row.get('Forma de Pagamento', 'Não Informado').strip(),
                valor_pago=valor_pago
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

# =========================================================================
# 7. FUNÇÕES DE COMANDAS (NOVO)
# =========================================================================

def create_comanda(db: Session, comanda: schemas.ComandaCreate):
    db_comanda = models.DBComanda(
        nome_responsavel=comanda.nome_responsavel,
        tipo=comanda.tipo,
        convidado_id=comanda.convidado_id,
        status="Aberta"
    )
    db.add(db_comanda)
    db.commit()
    db.refresh(db_comanda)
    return db_comanda

def get_comandas(db: Session, skip: int = 0, limit: int = 100):
    comandas_db = db.query(models.DBComanda).offset(skip).limit(limit).all()
    resultado = []
    
    for c in comandas_db:
        itens_db = db.query(models.DBItemComanda).filter(models.DBItemComanda.comanda_id == c.id).all()
        
        itens_schema = []
        total = 0.0
        for i in itens_db:
            prod = get_produto_by_id(db, i.produto_id)
            nome_prod = prod.nome if prod else "Produto Removido"
            
            item_schema = schemas.ItemComanda(
                id=i.id,
                comanda_id=i.comanda_id,
                produto_id=i.produto_id,
                quantidade=i.quantidade,
                valor_unitario=i.valor_unitario,
                nome_produto=nome_prod
            )
            itens_schema.append(item_schema)
            total += (i.quantidade * i.valor_unitario)
            
        comanda_schema = schemas.Comanda(
            id=c.id,
            nome_responsavel=c.nome_responsavel,
            tipo=c.tipo,
            convidado_id=c.convidado_id,
            status=c.status,
            forma_pagamento=c.forma_pagamento,
            itens=itens_schema,
            total=total
        )
        resultado.append(comanda_schema)
        
    return resultado

def add_item_comanda(db: Session, comanda_id: int, item: schemas.ItemComandaCreate):
    comanda = db.query(models.DBComanda).filter(models.DBComanda.id == comanda_id).first()
    if not comanda:
        raise ValueError("Comanda não encontrada.")
    if comanda.status == "Quitada":
        raise ValueError("Não é possível adicionar itens a uma comanda quitada.")

    db_produto = update_estoque_venda(db, item.produto_id, item.quantidade)
    if not db_produto:
        raise ValueError("Produto não encontrado ou estoque insuficiente.")
        
    db_item = models.DBItemComanda(
        comanda_id=comanda_id,
        produto_id=item.produto_id,
        quantidade=item.quantidade,
        valor_unitario=db_produto.preco_venda
    )
    db.add(db_item)
    db.commit()
    db.refresh(db_item)
    return db_item

def pagar_comanda(db: Session, comanda_id: int, forma_pagamento: str):
    comanda = db.query(models.DBComanda).filter(models.DBComanda.id == comanda_id).first()
    if not comanda:
        return None
        
    comanda.status = "Quitada"
    comanda.forma_pagamento = forma_pagamento
    db.commit()
    db.refresh(comanda)
    return comanda

# =========================================================================
# 8. FUNÇÕES DE CONFIGURAÇÃO (APP CONFIG)
# =========================================================================

def get_config(db: Session, key: str):
    config = db.query(models.DBConfig).filter(models.DBConfig.key == key).first()
    return config.value if config else None

def set_config(db: Session, key: str, value: str):
    config = db.query(models.DBConfig).filter(models.DBConfig.key == key).first()
    if config:
        config.value = value
    else:
        config = models.DBConfig(key=key, value=value)
        db.add(config)
    
    db.commit()
    db.refresh(config)
    return config