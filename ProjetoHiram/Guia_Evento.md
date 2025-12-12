# Guia de Operação do Sistema - Almoço Mineiro

Este guia descreve como iniciar, operar e gerenciar o evento "Almoço Mineiro" utilizando o sistema digital de controle.

## 1. Inicialização do Sistema

### No Computador Central (Servidor)
1. Conecte o computador à rede Wi-Fi do local.
2. Navegue até a pasta do projeto.
3. Dê dois cliques no arquivo **`run_network.bat`**.
   - O sistema irá verificar se o Python está instalado.
   - Irá detectar automaticamente o IP da máquina na rede.
   - **IMPORTANTE:** Uma janela preta (terminal) ficará aberta. **NÃO FECHE ESSA JANELA**, pois ela é o servidor rodando.

### Nos Celulares e Tablets (Garçons/Recepção)
1. Olhe para a janela preta no computador. Ela mostrará uma mensagem assim:
   ```
   ACESSE PELO CELULAR EM:
   http://192.168.X.X:8000
   ```
2. Digite esse endereço exatamente igual no navegador (Chrome/Safari) dos celulares.
3. Todos os dispositivos devem estar conectados na **mesma rede Wi-Fi** do computador.

---

## 2. Módulos do Sistema

### 📋 Dashboard (Tela Inicial)
Ao acessar o sistema, você verá o painel principal com atalhos para todas as funções.

### ✅ Check-in (Recepção)
Use esta tela na entrada do evento.
- **Lista de Convidados:** Mostra todos os convites comprados.
- **Importar Lista:** No rodapé, você pode carregar um arquivo `.csv` com a lista atualizada de convidados.
- **Busca:** Digite o nome ou número do convite.
- **Dar Baixa:** Clique em "Check-in" quando o convidado chegar. O sistema impede que o mesmo convite seja usado duas vezes.

### 🍽️ Gestão de Comandas (Mesas)
Ideal para garçons e gerenciamento de mesas.
- **Nova Comanda:** Crie uma comanda associando um **Número da Mesa** e (opcionalmente) o nome do cliente.
- **Adicionar Pedidos:** Clique na comanda aberta e adicione produtos (bebidas, porções extras, sobremesas).
- **Fechar Conta:** Ao final, clique em "Pagar/Fechar". Selecione a forma de pagamento (Dinheiro, PIX, Cartão). A comanda ficará marcada como "PAGA".

### 🛒 Ponto de Venda (PDV Rápido)
Use para vendas diretas no balcão (Bar), onde não é necessário abrir conta/mesa.
- Selecione os produtos e a quantidade.
- Escolha a forma de pagamento e finalize a venda na hora.

### 📦 Estoque / Produtos
Acesse através do menu ou `/admin/produtos/`.
- Cadastre as bebidas e itens extras que serão vendidos.
- Defina o preço e a categoria.

### 💰 Financeiro e Relatórios
- **Cálculos:** Lance despesas do evento (gelo, carvão, decoração) para abater do lucro.
- **Relatórios:** Veja quanto vendeu de cada produto e o balanço final (Vendas - Despesas).

---

## 3. Resolução de Problemas

**O celular não conecta?**
1. Verifique se o celular e o computador estão na **mesma Wi-Fi**.
2. Confirme se o endereço IP digitado está correto (veja na janela preta do computador).
3. Se o firewall do Windows perguntar, clique em "Permitir Acesso".

**O sistema parou?**
1. Vá até o computador central.
2. Se a janela preta sumiu, abra novamente o arquivo `run_network.bat`.

**Preciso cadastrar convidados na hora?**
1. Vá na tela de Check-in.
2. Use o botão de cadastro manual (se disponível) ou adicione na lista CSV e importe novamente.
