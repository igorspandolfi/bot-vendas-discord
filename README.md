# Bot de Vendas Discord 🤖

Um bot Discord completo de e-commerce que permite vender produtos, gerenciar cupons, processar pedidos e coletar avaliações de clientes, tudo dentro do Discord.

## ✨ Características

- 🛍️ **Catálogo de Produtos** - Adicionar, editar e listar produtos
- 🎟️ **Sistema de Cupons** - Criar e gerenciar códigos de desconto com validade e limite de usos
- 🛒 **Compras Interativas** - Interface amigável para clientes selecionarem produtos
- 📦 **Gerenciamento de Pedidos** - Rastrear status de pedidos (pendente, processando, enviado, entregue)
- ⭐ **Sistema de Avaliações** - Clientes podem avaliar e comentar sobre compras
- 🛠️ **Painel Administrativo** - Interface centralizada para gerenciamento
- 🔐 **Autenticação** - Apenas admins podem gerenciar produtos e cupons
- 💾 **Persistência de Dados** - Todas as informações são salvas em arquivo JSON

## 🚀 Instalação

### Requisitos
- Python 3.9+
- pip (gerenciador de pacotes Python)
- Conta Discord Developer

### Passo 1: Clonar ou Baixar o Projeto
```bash
git clone https://seu-repo.git
cd "Bot Vendas Discord"
```

### Passo 2: Instalar Dependências
```bash
pip install -r requirements.txt
```

### Passo 3: Configurar Variáveis de Ambiente

Crie um arquivo `.env` na raiz do projeto:
```
DISCORD_TOKEN=seu_token_discord_aqui
```

### Passo 4: Executar o Bot
```bash
python app.py
```

Você deverá ver:
```
✅ Bot conectado como NomeDoBot
✅ Comandos sincronizados com sucesso
```

## 📖 Guia de Comandos

### Comandos de Produtos (Admin)

**`/adicionar_produto`**
- Adiciona um novo produto ao catálogo
- Parâmetros: nome, preço, descrição, estoque

**`/listar_produtos`**
- Lista todos os produtos disponíveis
- Mostra preço, descrição e estoque

**`/editar_produto`**
- Edita informações de um produto existente
- Parâmetros: ID, nome (opcional), preço (opcional), estoque (opcional)

**`/deletar_produto`**
- Remove um produto do catálogo permanentemente
- Parâmetro: ID do produto

### Comandos de Cupons (Admin)

**`/criar_cupom`**
- Cria um novo cupom de desconto
- Parâmetros: código, desconto (%), uso_máximo, dias_validade

**`/listar_cupons`**
- Exibe todos os cupons ativos
- Mostra código, desconto, status e usos

### Comandos de Compra

**`/comprar`**
- Inicia o fluxo de compra interativa
- Apresenta lista de produtos como botões selecionáveis

### Comandos de Pedidos

**`/meus_pedidos`**
- Visualiza todos os pedidos do usuário
- Mostra ID, valor, status e data

**`/pedidos_admin`** (Admin)
- Lista todos os pedidos do servidor
- Útil para rastrear vendas totais

**`/atualizar_pedido`** (Admin)
- Altera status de um pedido
- Status válidos: pendente, processando, enviado, entregue, cancelado

### Comandos de Avaliações

**`/avaliar`**
- Permite avaliar um pedido (1-5 estrelas)
- Pode incluir comentário opcional
- Um pedido = uma avaliação por usuário

**`/avaliacoes`**
- Exibe avaliações dos clientes
- Mostra média geral de estrelas

### Painel Administrativo

**`/painel_admin`** (Admin)
- Abre interface visual com opções de gerenciamento
- Acesso rápido a todos as funcionalidades de admin

## 📊 Estrutura de Dados

### vendas_data.json
```json
{
  "produtos": {
    "ID_UNICO": {
      "id": "ID_UNICO",
      "nome": "Nome do Produto",
      "preco": 99.99,
      "descricao": "Descrição",
      "estoque": 10,
      "criado_em": "2026-02-09T22:30:47.167024"
    }
  },
  "cupons": {
    "CODIGO": {
      "codigo": "CODIGO",
      "desconto": 10,
      "uso_maximo": 100,
      "usos_atuais": 5,
      "validade": "2026-03-11T22:30:47.167024",
      "criado_em": "2026-02-09T22:30:47.167024"
    }
  },
  "pedidos": {
    "ID_PEDIDO": {
      "id": "ID_PEDIDO",
      "usuario_id": "123456789",
      "usuario_nome": "NomeUsuario",
      "produtos": [...],
      "subtotal": 99.99,
      "desconto": 10.00,
      "total": 89.99,
      "cupom_usado": "CODIGO",
      "tipo_entrega": "automática",
      "status": "enviado",
      "data_pedido": "2026-02-09T22:30:47.167024"
    }
  },
  "usuarios": {},
  "avaliacoes": [
    {
      "id": "ID_AVALIACAO",
      "pedido_id": "ID_PEDIDO",
      "usuario_id": "123456789",
      "usuario_nome": "NomeUsuario",
      "estrelas": 5,
      "comentario": "Ótimo produto!",
      "data": "2026-02-09T22:30:47.167024"
    }
  ]
}
```

## 🔑 Configuração Discord Developer

1. Acesse [discord.com/developers/applications](https://discord.com/developers/applications)
2. Clique em "New Application"
3. Vá para a aba "Bot" e clique "Add Bot"
4. Copie o TOKEN
5. Ative os "Privileged Gateway Intents":
   - Message Content Intent
   - Server Members Intent
6. Vá para "OAuth2" → "URL Generator"
7. Selecione escopos: `bot`
8. Selecione permissões: `administrator`
9. Copie a URL e abra no navegador para adicionar o bot ao seu servidor

## 📁 Estrutura do Projeto

```
Bot Vendas Discord/
├── app.py                   # Arquivo principal do bot
├── requirements.txt         # Dependências do projeto
├── .env                     # Variáveis de ambiente (não add ao git)
├── .gitignore              # Arquivos a ignorar no git
├── vendas_data.json        # Banco de dados (gerado automaticamente)
└── README.md               # Este arquivo
```

## 🛠️ Desenvolvimento e Personalização

### Adicionar Novo Comando

```python
@bot.tree.command(name="seu_comando", description="Descrição")
async def seu_comando(interaction: discord.Interaction):
    """Documentação do comando"""
    await interaction.response.send_message("Resposta")
```

### Adicionar Nova View (Componentes UI)

```python
class SuaView(discord.ui.View):
    @discord.ui.button(label="Botão")
    async def botao(self, interaction: discord.Interaction, button: discord.ui.Button):
        # Lógica do botão
        pass
```

## 📝 Notas Importantes

- **Token**: Nunca compartilhe seu token Discord. Adicione `.env` ao `.gitignore`
- **Admin**: Apenas usuários com permissão de administrador podem gerenciar produtos e cupons
- **IDs**: IDs são gerados baseados em timestamp (em milissegundos)
- **Entrega Automática**: Marca pedido como enviado imediatamente
- **Entrega Manual**: Requer ação de moderadores/admins

## 🐛 Troubleshooting

### "Comandos não aparecem"
- Reinicie o bot (`Ctrl + C` e execute novamente)
- Feche e reabra o Discord
- Verifique se o bot tem permissão de usar comandos

### "Token inválido"
- Verifique se o token está correto no arquivo `.env`
- Regenere o token no Discord Developer Portal se necessário

### "Erro ao salvar dados"
- Verifique se o arquivo `vendas_data.json` tem permissão de escrita
- Não abra o arquivo JSON enquanto o bot está rodando

## 📄 Licença

Este projeto é fornecido como está para fins educacionais e comerciais.

## 👨‍💻 Autor

Desenvolvido como sistema de vendas via Discord.
Para dúvidas ou sugestões, entre em contato.

---

**Versão**: 1.0.0  
**Data**: Fevereiro 2026  
**Python**: 3.9+
