from fastapi import FastAPI, Request, Depends, HTTPException, UploadFile, File
from fastapi.responses import HTMLResponse
from fastapi.staticfiles import StaticFiles
from fastapi.templating import Jinja2Templates
from sqlalchemy.orm import Session
from database import engine, Base, get_db
import models
import crud, schemas
import shutil

# 2. CONFIGURAÇÃO BASE
app = FastAPI(title="PDV Almoço Mineiro", version="1.0.0")

# Configuração de CORS (Permitir acesso de celulares/outros IPs)
from fastapi.middleware.cors import CORSMiddleware
app.add_middleware(
    CORSMiddleware,
    allow_origins=["*"],  # Permite qualquer origem (seguro para rede local fechada)
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)

# Configuração de Templates
app.mount("/static", StaticFiles(directory="app/static"), name="static")
templates = Jinja2Templates(directory="app/templates")

@app.on_event("startup")
def startup_event():
    # Cria as tabelas no banco de dados
    Base.metadata.create_all(bind=engine)
    
    # Inicializa Configuração Padrão
    db = next(get_db())
    if not crud.get_config(db, "nome_evento"):
        crud.set_config(db, "nome_evento", "Almoço Mineiro")

# =========================================================================
# ROTAS DE PÁGINAS (HTML)
# =========================================================================

@app.get("/", response_class=HTMLResponse)
async def dashboard_page(request: Request, db: Session = Depends(get_db)):
    """Rota principal (Dashboard) que lista as funções do sistema."""
    try:
        context = {
            "request": request, 
            "title": "Dashboard - Almoço Mineiro",
            "nome_evento": crud.get_config(db, "nome_evento") or "Almoço Mineiro"
        }
        return templates.TemplateResponse("dashboard.html", context)
    except Exception as e:
        import traceback
        error_msg = traceback.format_exc()
        with open("error.log", "w") as f:
            f.write(error_msg)
        return HTMLResponse(content=f"<h1>Erro Interno</h1><pre>{error_msg}</pre>", status_code=500)

@app.get("/checkin/", response_class=HTMLResponse)
async def checkin_page(request: Request, db: Session = Depends(get_db)):
    """Retorna a página de Check-in."""
    try:
        convidados_db = crud.get_convidados(db)
        # Convertendo para dicionários para evitar erro de serialização JSON no template
        convidados = [schemas.Convidado.from_orm(c).dict() for c in convidados_db]
        
        context = {
            "request": request,
            "title": "Check-in de Convidados",
            "convidados": convidados,
            "nome_evento": crud.get_config(db, "nome_evento") or "Almoço Mineiro"
        }
        return templates.TemplateResponse("checkin.html", context)
    except Exception as e:
        import traceback
        error_msg = traceback.format_exc()
        with open("error.log", "w") as f:
            f.write(error_msg)
        return HTMLResponse(content=f"<h1>Erro Interno</h1><pre>{error_msg}</pre>", status_code=500)

@app.get("/pdv/", response_class=HTMLResponse)
async def pdv_page(request: Request, db: Session = Depends(get_db)):
    """Retorna a página de interface do Ponto de Venda."""
    produtos = crud.get_produtos(db)
    context = {
        "request": request,
        "title": "Ponto de Venda",
        "produtos": produtos,
        "nome_evento": crud.get_config(db, "nome_evento") or "Almoço Mineiro"
    }
    return templates.TemplateResponse("pdv.html", context)

@app.get("/comandas/", response_class=HTMLResponse)
async def comandas_page(request: Request, db: Session = Depends(get_db)):
    """Retorna a página de gestão de comandas."""
    comandas_db = crud.get_comandas(db)
    comandas_schema = [schemas.Comanda.from_orm(c).dict() for c in comandas_db]
    
    produtos_db = crud.get_produtos(db)
    produtos_schema = [schemas.Produto.from_orm(p).dict() for p in produtos_db]

    convidados_db = crud.get_convidados(db)
    convidados_schema = [schemas.Convidado.from_orm(c).dict() for c in convidados_db]

    context = {
        "request": request,
        "title": "Gestão de Comandas",
        "comandas": comandas_schema,
        "produtos": produtos_schema,
        "convidados": convidados_schema,
        "nome_evento": crud.get_config(db, "nome_evento") or "Almoço Mineiro"
    }
    return templates.TemplateResponse("comandas.html", context)

@app.get("/admin/produtos/", response_class=HTMLResponse)
async def admin_produtos_page(request: Request, db: Session = Depends(get_db)):
    """Retorna a página de administração de produtos (Estoque)."""
    produtos = crud.get_produtos(db)
    context = {
        "request": request,
        "title": "Gerenciar Produtos",
        "produtos": produtos,
        "nome_evento": crud.get_config(db, "nome_evento") or "Almoço Mineiro"
    }
    return templates.TemplateResponse("admin_produtos.html", context)

@app.get("/calculos/", response_class=HTMLResponse)
async def calculos_page(request: Request, db: Session = Depends(get_db)):
    """Retorna a página de cálculos de despesas."""
    try:
        despesas_db = crud.get_despesas(db)
        despesas_schemas = [schemas.Despesa.from_orm(d).dict() for d in despesas_db]

        context = {
            "request": request,
            "title": "Cálculos e Despesas",
            "despesas": despesas_schemas,
            "nome_evento": crud.get_config(db, "nome_evento") or "Almoço Mineiro"
        }
        return templates.TemplateResponse("calculos.html", context)
    except Exception as e:
        import traceback
        error_msg = traceback.format_exc()
        with open("error.log", "w") as f:
            f.write(error_msg)
        return HTMLResponse(content=f"<h1>Erro Interno</h1><pre>{error_msg}</pre>", status_code=500)

@app.get("/relatorios/", response_class=HTMLResponse)
async def relatorios_page(request: Request, db: Session = Depends(get_db)):
    """Retorna a página de relatórios financeiros."""
    context = {
        "request": request, 
        "title": "Relatórios Financeiros",
        "nome_evento": crud.get_config(db, "nome_evento") or "Almoço Mineiro"
    }
    return templates.TemplateResponse("relatorios.html", context)

# =========================================================================
# API ENDPOINTS
# =========================================================================

# --- CONFIGURAÇÃO ---
@app.get("/api/v1/config/{key}", response_model=schemas.Config)
def get_config(key: str, db: Session = Depends(get_db)):
    val = crud.get_config(db, key)
    if val is None:
        raise HTTPException(status_code=404, detail="Config not found")
    return schemas.Config(key=key, value=val)

@app.post("/api/v1/config/", response_model=schemas.Config)
def set_config(config: schemas.ConfigBase, db: Session = Depends(get_db)):
    return crud.set_config(db, config.key, config.value)

# --- CONVIDADOS / CHECK-IN ---
@app.post("/api/v1/checkin/")
def checkin_api(request: schemas.CheckInRequest, db: Session = Depends(get_db)):
    result = crud.check_in_convidado(db, request.num_convite)
    if result is False:
        raise HTTPException(status_code=404, detail="Convite não encontrado")
    if result is None:
        raise HTTPException(status_code=400, detail="Convite já utilizado")
    return {"message": f"Check-in realizado com sucesso para {result.nome}"}

@app.get("/api/v1/convidados/", response_model=list[schemas.Convidado])
def read_convidados(skip: int = 0, limit: int = 1000, db: Session = Depends(get_db)):
    return crud.get_convidados(db, skip=skip, limit=limit)

@app.post("/api/v1/convidados/", response_model=schemas.Convidado)
def create_convidado_api(convidado: schemas.ConvidadoBase, db: Session = Depends(get_db)):
    db_convidado = crud.get_convidado_by_num_convite(db, num_convite=convidado.num_convite)
    if db_convidado:
        raise HTTPException(status_code=400, detail="Número de convite já registrado")
    return crud.create_convidado(db=db, convidado=convidado)

@app.put("/api/v1/convidados/{convidado_id}", response_model=schemas.Convidado)
def update_convidado_api(convidado_id: int, convidado: schemas.ConvidadoBase, db: Session = Depends(get_db)):
    db_convidado = crud.update_convidado(db, convidado_id, convidado)
    if not db_convidado:
        raise HTTPException(status_code=404, detail="Convidado não encontrado")
    return db_convidado

@app.post("/api/v1/convidados/importar")
async def importar_convidados(file: UploadFile = File(...), db: Session = Depends(get_db)):
    content = await file.read()
    try:
        decoded_content = content.decode('utf-8')
        count = crud.importar_convidados_em_massa(db, decoded_content)
        return {"message": f"{count} convidados importados com sucesso."}
    except Exception as e:
        raise HTTPException(status_code=400, detail=f"Erro ao processar arquivo: {str(e)}")

# --- PRODUTOS ---
@app.get("/api/v1/produtos/", response_model=list[schemas.Produto])
def read_produtos(skip: int = 0, limit: int = 100, db: Session = Depends(get_db)):
    return crud.get_produtos(db, skip=skip, limit=limit)

@app.post("/api/v1/produtos/", response_model=schemas.Produto)
def create_produto_api(produto: schemas.ProdutoBase, db: Session = Depends(get_db)):
    return crud.create_produto(db=db, produto=produto)

# --- VENDAS (PDV) ---
@app.post("/api/v1/venda/")
def realizar_venda(venda: schemas.VendaRequest, db: Session = Depends(get_db)):
    try:
        resultado = crud.processar_venda(db, venda)
        return resultado
    except ValueError as e:
        raise HTTPException(status_code=400, detail=str(e))
    except Exception as e:
        raise HTTPException(status_code=500, detail="Erro interno ao processar venda")

# --- DESPESAS ---
@app.post("/api/v1/despesas/", response_model=schemas.Despesa)
def create_despesa_api(despesa: schemas.DespesaBase, db: Session = Depends(get_db)):
    return crud.create_despesa(db=db, despesa=despesa)

@app.delete("/api/v1/despesas/{despesa_id}")
def delete_despesa_api(despesa_id: int, db: Session = Depends(get_db)):
    success = crud.delete_despesa(db, despesa_id)
    if not success:
        raise HTTPException(status_code=404, detail="Despesa não encontrada")
    return {"message": "Despesa removida com sucesso"}

# --- RELATÓRIOS ---
@app.get("/api/v1/relatorios/produtos")
def relatorio_produtos(db: Session = Depends(get_db)):
    return crud.get_relatorio_produtos_vendidos(db)

# --- COMANDAS ---
@app.post("/api/v1/comandas/", response_model=schemas.Comanda)
def create_comanda_api(comanda: schemas.ComandaCreate, db: Session = Depends(get_db)):
    return crud.create_comanda(db, comanda)

@app.post("/api/v1/comandas/{comanda_id}/itens", response_model=schemas.ItemComanda)
def add_item_comanda_api(comanda_id: int, item: schemas.ItemComandaCreate, db: Session = Depends(get_db)):
    try:
        return crud.add_item_comanda(db, comanda_id, item)
    except ValueError as e:
        raise HTTPException(status_code=400, detail=str(e))

@app.post("/api/v1/comandas/{comanda_id}/pagar", response_model=schemas.Comanda)
def pagar_comanda_api(comanda_id: int, pagamento: schemas.ComandaPagamento, db: Session = Depends(get_db)):
    comanda = crud.pagar_comanda(db, comanda_id, pagamento.forma_pagamento)
    if not comanda:
        raise HTTPException(status_code=404, detail="Comanda não encontrada")
    return comanda