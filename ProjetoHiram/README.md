# 🦅 Projeto Hiram - Sistema de Gestão para Eventos DeMolay

![Banner](https://capsule-render.vercel.app/api?type=waving&color=EE2400&height=220&section=header&text=Projeto%20Hiram&fontSize=80&animation=fadeIn&fontAlignY=35&desc=Gestão%20Profissional%20para%20Seu%20Almoço%20Mineiro&descAlignY=55&descAlign=50)

> **"Para ser útil à sociedade, não basta apenas querer; é preciso saber como."**
> 
> *Um sistema desenvolvido de DeMolay para DeMolay.*

---

## 📋 Sobre o Projeto

O **Projeto Hiram** (Operação Gestão Evento) é uma solução **Open Source** desenvolvida para modernizar e profissionalizar a gestão de eventos em Capítulos da Ordem DeMolay.

Chega de planilhas confusas, comandas de papel perdidas e filas no caixa. Com este sistema, seu Capítulo terá controle total da operação em tempo real, desde a portaria até o balanço financeiro final.

### 🌟 Por que usar?
- **📱 Agilidade:** Garçons lançam pedidos direto pelo celular.
- **✅ Controle:** Check-in digital de convidados para evitar fraudes.
- **💰 Transparência:** Geração automática de relatórios financeiros.
- **🚀 Simplicidade:** Roda em qualquer computador Windows com Wi-Fi.

---

## 🏗️ Arquitetura do Sistema

O sistema funciona em **Rede Local (Wi-Fi)**. Não precisa de internet para operar! Um computador central serve o sistema para todos os celulares conectados à mesma rede.

```mermaid
graph TD
    subgraph "Mesa Administrativa / Caixa"
        SERVER["🖥️ Computador Central<br/>(Servidor FastAPI)"]
    end

    subgraph "Equipe de Campo (Celulares)"
        REC["📱 Recepção<br/>Check-in"]
        GAR["📱 Garçons<br/>Lançamento de Pedidos"]
        BAR["📱 Bar/Cozinha<br/>Monitoramento"]
    end

    ROUTER((📡 Roteador Wi-Fi))

    SERVER <-->|Rede Local| ROUTER
    ROUTER <-->|Acesso Web| REC
    ROUTER <-->|Acesso Web| GAR
    ROUTER <-->|Acesso Web| BAR

    style SERVER fill:#f9f,stroke:#333,stroke-width:2px
    style ROUTER fill:#bbf,stroke:#333,stroke-width:2px
```

---

## 🔄 Fluxo de Operação

Veja como o evento flui suavemente com o Projeto Hiram:

```mermaid
sequenceDiagram
    participant C as Convidado
    participant R as Recepção
    participant G as Garçom
    participant Cx as Caixa
    
    C->>R: Apresenta Convite/Nome
    R->>R: ✅ Faz Check-in no Sistema
    Note over R: Sistema valida convite único
    
    C->>G: Senta na Mesa
    G->>G: 📝 Abre Comanda (Ex: Mesa 10)
    
    loop Durante o Evento
        C->>G: Pede Bebidas/Extras
        G->>G: 📲 Lança na Comanda pelo Celular
    end
    
    C->>Cx: Solicita Fechamento
    Cx->>Cx: 💻 Verifica Total e Recebe Pagamento
    Cx->>Cx: 🔒 Fecha a Comanda
```

---

## 🛠️ Funcionalidades

| Módulo | Descrição | Ícone |
| :--- | :--- | :---: |
| **Check-in** | Controle de entrada com busca rápida e baixa automática. | 🛡️ |
| **Comandas** | Gestão de mesas, adição de itens e fechamento de conta. | 🍽️ |
| **PDV Rápido** | Venda direta no balcão (Bar) sem abrir mesa. | 🛒 |
| **Estoque** | Cadastro de produtos, preços e categorias. | 📦 |
| **Financeiro** | Relatório de vendas, despesas (gelo, carvão) e lucro líquido. | 💸 |

---

## 🚀 Como Rodar (Guia Rápido)

Este sistema foi feito para ser **100% automático**.

1. **Baixe este Projeto:** Clique em `Code > Download ZIP` e extraia a pasta.
2. **Acesse o App no Computador:**
   - Dê dois cliques em **`run_app.bat`**.
   - O sistema abrirá automaticamente no seu navegador.
   - *Se não tiver o Python, o script baixará para você.*
3. **Inicie o Servidor (Para conectar Celulares):**
   - Para conectar outros dispositivos, feche o passo anterior e use o **`run_network.bat`**.
   - A janela preta mostrará o endereço IP (ex: `http://192.168.X.X:8000`).

*(Caso o script falhe em baixar o Python, instale manualmente pelo site [python.org](https://www.python.org/downloads/))*

---

## 💻 Tech Stack

Construído com tecnologias modernas, leves e robustas.

![Python](https://img.shields.io/badge/python-3670A0?style=for-the-badge&logo=python&logoColor=ffdd54)
![FastAPI](https://img.shields.io/badge/FastAPI-005571?style=for-the-badge&logo=fastapi)
![SQLite](https://img.shields.io/badge/sqlite-%2307405e.svg?style=for-the-badge&logo=sqlite&logoColor=white)
![Jinja2](https://img.shields.io/badge/jinja2-%23b41717.svg?style=for-the-badge&logo=jinja&logoColor=white)
![HTML5](https://img.shields.io/badge/html5-%23E34F26.svg?style=for-the-badge&logo=html5&logoColor=white)
![CSS3](https://img.shields.io/badge/css3-%231572B6.svg?style=for-the-badge&logo=css3&logoColor=white)

---

<div align="center">
  <p>Feito com ❤️ e 📐 para a Ordem DeMolay</p>
  <p><i>"Pela pureza de nossos lares, pela defesa de nossas libertades e pela santidade de nossos templos."</i></p>
</div>
