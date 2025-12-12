from fastapi import FastAPI
from fastapi.responses import HTMLResponse

# 1. Configuração Inicial
app = FastAPI(
    title="PDV Almoço Mineiro",
    version="1.0.0",
    description="Sistema de Vendas e Check-in para Evento."
)

# 2. Rota de Teste
@app.get("/", response_class=HTMLResponse)
async def home_page():
    """Rota inicial para verificar se o servidor está funcionando."""
    return "<h1>Sistema PDV e Check-in Almoço Mineiro Rodando! Acesse /docs para a documentação.</h1>"