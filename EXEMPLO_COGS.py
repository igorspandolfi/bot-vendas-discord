"""
EXEMPLO DE ESTRUTURA COM COGS (Modular)

Este arquivo mostra como refatorar o bot para usar Cogs,
separando os comandos em módulos diferentes.

Para usar isso, crie a pasta 'cogs/' e distribua os comandos
entre vários arquivos.

ESTRUTURA RECOMENDADA:
cogs/
├── __init__.py
├── produtos.py
├── pedidos.py
├── cupons.py
└── admin.py
"""

# ============= EXEMPLO: cogs/produtos.py =============

"""
from discord.ext import commands
from discord import app_commands, Embed, Color
import discord
from app import carregar_dados, salvar_dados, gerar_id, verificar_admin
from datetime import datetime
from typing import Optional

class ProdutosCog(commands.Cog):
    \"\"\"Cog para gerenciar produtos\"\"\"
    
    def __init__(self, bot: commands.Bot):
        self.bot = bot
    
    @app_commands.command(name="adicionar_produto")
    @app_commands.describe(
        nome="Nome do produto",
        preco="Preço do produto",
        descricao="Descrição do produto",
        estoque="Quantidade em estoque"
    )
    async def adicionar_produto(
        self,
        interaction: discord.Interaction,
        nome: str,
        preco: float,
        descricao: str,
        estoque: int
    ) -> None:
        \"\"\"Adiciona um novo produto ao catálogo\"\"\"
        dados = carregar_dados()
        
        if not await verificar_admin(interaction):
            await interaction.response.send_message(
                "❌ Apenas administradores podem adicionar produtos",
                ephemeral=True
            )
            return
        
        produto_id = str(gerar_id())
        dados["produtos"][produto_id] = {
            "id": produto_id,
            "nome": nome,
            "preco": preco,
            "descricao": descricao,
            "estoque": estoque,
            "criado_em": datetime.now().isoformat()
        }
        
        salvar_dados(dados)
        
        embed = Embed(
            title="✅ Produto Adicionado",
            description=f"**{nome}** foi adicionado ao catálogo",
            color=Color.green()
        )
        embed.add_field(name="Preço", value=f"R$ {preco:.2f}", inline=True)
        embed.add_field(name="Estoque", value=str(estoque), inline=True)
        embed.add_field(name="Descrição", value=descricao, inline=False)
        
        await interaction.response.send_message(embed=embed)

async def setup(bot: commands.Bot):
    \"\"\"Carrega o Cog\"\"\"
    await bot.add_cog(ProdutosCog(bot))
"""

# ============= COMO USAR NO app.py PRINCIPAL =============

"""
No app.py, ao invés de ter todos os comandos em um arquivo,
você faria o carregamento automático de Cogs:

import os
import asyncio
from discord.ext import commands

async def load_cogs():
    \"\"\"Carrega todos os Cogs da pasta 'cogs'\"\"\"
    for filename in os.listdir('./cogs'):
        if filename.endswith('.py') and not filename.startswith('_'):
            await bot.load_extension(f'cogs.{filename[:-3]}')
            print(f'✅ Cog carregado: {filename}')

@bot.event
async def on_ready():
    print(f"✅ Bot conectado como {bot.user}")
    await bot.change_presence(activity=discord.Activity(
        type=discord.ActivityType.watching,
        name="vendas no Discord"
    ))
    try:
        await bot.tree.sync()
        print("✅ Comandos sincronizados com sucesso")
    except Exception as e:
        print(f"❌ Erro ao sincronizar comandos: {e}")

# Carregar Cogs
asyncio.run(load_cogs())

if __name__ == "__main__":
    bot.run(TOKEN)
"""

# ============= BENEFÍCIOS DE USAR COGS =============

"""
✅ VANTAGENS:
- Código mais organizado e modular
- Fácil manutenção e escalabilidade
- Cada recurso em seu próprio arquivo
- Facilita testes unitários
- Desenvolvimento paralelo entre equipes

❌ QUANDO NÃO USAR:
- Bot muito pequeno (< 50 comandos)
- Projeto em fase muito inicial
- Dependências grandes entre cada módulo
"""

# ============= ESTRUTURA COMPLETA EXEMPLO =============

"""
Bot-Vendas-Discord/
├── app.py                         # Arquivo principal
├── config.py                      # Configurações
├── cogs/
│   ├── __init__.py               # Arquivo vazio (torna uma package)
│   ├── produtos.py              # Comandos de produtos
│   ├── pedidos.py               # Comandos de pedidos
│   ├── cupons.py                # Comandos de cupons
│   └── admin.py                 # Painel e ferramentas admin
├── views/
│   ├── __init__.py
│   ├── produto_views.py         # Views de produtos
│   └── pedido_views.py          # Views de pedidos
├── utils/
│   ├── __init__.py
│   └── helpers.py               # Funções auxiliares
├── tests/
│   ├── __init__.py
│   ├── test_produtos.py
│   └── test_pedidos.py
├── requirements.txt
├── .env
├── .gitignore
├── README.md
└── DESENVOLVIMENTO.md
"""

# ============= EXEMPLO COMPLETO DE LOAD =============

"""
# cogs/__init__.py (arquivo vazio)

# app.py refatorado:

import discord
from discord.ext import commands
from dotenv import load_dotenv
import os
import asyncio

load_dotenv()

intents = discord.Intents.default()
intents.message_content = True
intents.members = True

bot = commands.Bot(command_prefix="!", intents=intents)

@bot.event
async def on_ready():
    print(f"✅ Bot conectado como {bot.user}")
    # ... resto do evento

async def load_and_sync():
    \"\"\"Carrega Cogs e sincroniza comandos\"\"\"
    # Carregar Cogs
    for filename in os.listdir('./cogs'):
        if filename.endswith('.py') and not filename.startswith('_'):
            try:
                await bot.load_extension(f'cogs.{filename[:-3]}')
                print(f'✅ Cog carregado: {filename}')
            except Exception as e:
                print(f'❌ Erro ao carregar {filename}: {e}')
    
    # Sincronizar comandos
    await bot.tree.sync()

@bot.setup_hook
async def setup_hook():
    \"\"\"Chamado quando o bot inicializa\"\"\"
    await load_and_sync()

TOKEN = os.getenv("DISCORD_TOKEN")
if __name__ == "__main__":
    bot.run(TOKEN)
"""

print(__doc__)
