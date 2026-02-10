"""
Bot de Vendas Discord - Sistema Completo de Vendas via Discord

Este módulo implementa um bot Discord para gerenciar vendas, produtos, cupons
e pedidos. Inclui autenticação admin, sistema de carrinho, cupons de desconto,
avaliações de clientes e painel administrativo.

Autor: Bot Vendas
Data: 2026
Versão: 1.0.0
"""

import discord
from discord.ext import commands, tasks
from discord import app_commands, Embed, Color
import json
import os
from dotenv import load_dotenv
from datetime import datetime, timedelta
from typing import Optional, List, Dict, Any
import asyncio

# Carregar variáveis de ambiente
load_dotenv()

# ============= CONFIGURAÇÃO DO BOT =============

"""
Configuração das intenções do Discord bot.
Intenções definem quais eventos o bot receberá.
"""
intents = discord.Intents.default()
intents.message_content = True  # Ler conteúdo de mensagens
intents.members = True  # Gerenciar membros

bot = commands.Bot(command_prefix="!", intents=intents)

# Arquivo de banco de dados JSON
DATA_FILE = "vendas_data.json"

# ============= FUNÇÕES UTILITÁRIAS =============

def carregar_dados() -> Dict[str, Any]:
    """
    Carrega todos os dados do arquivo JSON.
    
    Se o arquivo não existir, retorna um dicionário com estrutura padrão.
    
    Returns:
        Dict[str, Any]: Dicionário com estrutura:
            - produtos: Dicionário com todos os produtos
            - cupons: Dicionário com todos os cupons
            - pedidos: Dicionário com todos os pedidos
            - usuarios: Dicionário com dados dos usuários
            - avaliacoes: Lista com todas as avaliações
    """
    if os.path.exists(DATA_FILE):
        with open(DATA_FILE, "r", encoding="utf-8") as f:
            return json.load(f)
    return {
        "produtos": {},
        "cupons": {},
        "pedidos": {},
        "usuarios": {},
        "avaliacoes": []
    }

def salvar_dados(dados: Dict[str, Any]) -> None:
    """
    Salva todos os dados no arquivo JSON.
    
    Args:
        dados (Dict[str, Any]): Dicionário com todos os dados a salvar
    """
    with open(DATA_FILE, "w", encoding="utf-8") as f:
        json.dump(dados, f, ensure_ascii=False, indent=4)

def gerar_id() -> int:
    """
    Gera um ID único baseado no timestamp atual em milissegundos.
    
    Returns:
        int: ID único baseado no tempo
    """
    return int(datetime.now().timestamp() * 1000)

# ============= EVENTOS DO BOT =============

@bot.event
async def on_ready() -> None:
    """
    Evento disparado quando o bot se conecta ao Discord com sucesso.
    
    Responsabilidades:
    - Exibir informações de conexão
    - Atualizar status do bot
    - Sincronizar comandos com Discord
    """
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


@bot.tree.command(name="sync", description="Força sincronização dos comandos (admin)")
@app_commands.checks.has_permissions(administrator=True)
async def sync(interaction: discord.Interaction) -> None:
    """
    Força a sincronização dos comandos de aplicação com o Discord.
    Apenas administradores podem executar este comando.
    """
    try:
        await bot.tree.sync()
        await interaction.response.send_message("✅ Comandos sincronizados com sucesso", ephemeral=True)
    except Exception as e:
        await interaction.response.send_message(f"❌ Erro ao sincronizar: {e}", ephemeral=True)


# Comando de texto legacy para forçar sincronização rapidamente (!sync)
@bot.command(name="sync")
@commands.has_permissions(administrator=True)
async def sync_text(ctx: commands.Context) -> None:
    """
    Comando de texto para forçar a sincronização dos comandos de aplicação.
    Use em um canal de texto do servidor como administrador: `!sync`
    """
    try:
        await bot.tree.sync()
        await ctx.send("✅ Comandos sincronizados com sucesso (global).")
    except Exception as e:
        await ctx.send(f"❌ Erro ao sincronizar: {e}")

# ============= COMANDOS DE PRODUTOS =============

@bot.tree.command(name="adicionar_produto", description="Adiciona um novo produto ao catálogo")
@app_commands.describe(
    nome="Nome do produto",
    preco="Preço do produto",
    descricao="Descrição do produto",
    estoque="Quantidade em estoque"
)
async def adicionar_produto(
    interaction: discord.Interaction,
    nome: str,
    preco: float,
    descricao: str,
    estoque: int
) -> None:
    """
    Adiciona um novo produto ao catálogo de vendas.
    
    Apenas administradores podem adicionar produtos.
    
    Args:
        interaction: Interação do Discord
        nome: Nome do produto
        preco: Preço unitário em reais
        descricao: Descrição detalhada do produto
        estoque: Quantidade disponível em estoque
    """
    dados = carregar_dados()
    
    if not await verificar_admin(interaction):
        await interaction.response.send_message("❌ Apenas administradores podem adicionar produtos", ephemeral=True)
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

@bot.tree.command(name="listar_produtos", description="Lista todos os produtos disponíveis")
async def listar_produtos(interaction: discord.Interaction) -> None:
    """
    Lista todos os produtos disponíveis no catálogo.
    
    Mostra nome, preço, descrição e status de estoque.
    Limita a exibição a 10 produtos por mensagem.
    
    Args:
        interaction: Interação do Discord
    """
    dados = carregar_dados()
    
    if not dados["produtos"]:
        await interaction.response.send_message("❌ Nenhum produto disponível", ephemeral=True)
        return
    
    embed = Embed(
        title="📦 Catálogo de Produtos",
        color=Color.blue()
    )
    
    for pid, produto in list(dados["produtos"].items())[:10]:
        estoque_status = "✅ Em estoque" if produto["estoque"] > 0 else "❌ Fora de estoque"
        embed.add_field(
            name=f"{produto['nome']} - R$ {produto['preco']:.2f}",
            value=f"{produto['descricao']}\n{estoque_status} ({produto['estoque']} unidades)",
            inline=False
        )
    
    await interaction.response.send_message(embed=embed)

@bot.tree.command(name="editar_produto", description="Edita um produto existente")
@app_commands.describe(
    produto_id="ID do produto",
    nome="Novo nome",
    preco="Novo preço",
    estoque="Novo estoque"
)
async def editar_produto(
    interaction: discord.Interaction,
    produto_id: str,
    nome: Optional[str] = None,
    preco: Optional[float] = None,
    estoque: Optional[int] = None
) -> None:
    """
    Edita as informações de um produto existente.
    
    Apenas administradores podem editar produtos.
    Todos os parâmetros exceto produto_id são opcionais.
    
    Args:
        interaction: Interação do Discord
        produto_id: ID único do produto
        nome: Novo nome (opcional)
        preco: Novo preço (opcional)
        estoque: Novo estoque (opcional)
    """
    if not await verificar_admin(interaction):
        await interaction.response.send_message("❌ Apenas administradores podem editar produtos", ephemeral=True)
        return
    
    dados = carregar_dados()
    
    if produto_id not in dados["produtos"]:
        await interaction.response.send_message("❌ Produto não encontrado", ephemeral=True)
        return
    
    produto = dados["produtos"][produto_id]
    
    if nome:
        produto["nome"] = nome
    if preco:
        produto["preco"] = preco
    if estoque is not None:
        produto["estoque"] = estoque
    
    salvar_dados(dados)
    
    await interaction.response.send_message(f"✅ Produto **{produto['nome']}** atualizado com sucesso")

@bot.tree.command(name="deletar_produto", description="Deleta um produto do catálogo")
@app_commands.describe(produto_id="ID do produto a deletar")
async def deletar_produto(interaction: discord.Interaction, produto_id: str) -> None:
    """
    Remove um produto do catálogo permanentemente.
    
    Apenas administradores podem deletar produtos.
    
    Args:
        interaction: Interação do Discord
        produto_id: ID único do produto a deletar
    """
    if not await verificar_admin(interaction):
        await interaction.response.send_message("❌ Apenas administradores podem deletar produtos", ephemeral=True)
        return
    
    dados = carregar_dados()
    
    if produto_id not in dados["produtos"]:
        await interaction.response.send_message("❌ Produto não encontrado", ephemeral=True)
        return
    
    nome_produto = dados["produtos"][produto_id]["nome"]
    del dados["produtos"][produto_id]
    salvar_dados(dados)
    
    await interaction.response.send_message(f"✅ Produto **{nome_produto}** deletado com sucesso")
# ============= COMANDOS DE EDIÇÃO POR NOME =============

@bot.tree.command(name="editar_por_nome", description="Busca um produto pelo nome e permite editá-lo")
@app_commands.describe(nome="Nome completo ou parcial do produto")
async def editar_por_nome(interaction: discord.Interaction, nome: str) -> None:
    """
    Busca produtos pelo nome (case-insensitive). Se houver um único resultado
    abre diretamente uma modal para edição; se houver múltiplos resultados
    apresenta botões para o usuário escolher qual editar.
    Apenas administradores podem usar este comando.
    """
    if not await verificar_admin(interaction):
        await interaction.response.send_message("❌ Apenas administradores podem editar produtos", ephemeral=True)
        return

    dados = carregar_dados()
    matches = [(pid, p) for pid, p in dados["produtos"].items() if nome.lower() in p.get("nome", "").lower()]

    if not matches:
        await interaction.response.send_message("❌ Nenhum produto encontrado com esse nome", ephemeral=True)
        return

    # Se apenas um produto encontrado, abrir modal de edição
    if len(matches) == 1:
        pid, produto = matches[0]
        modal = EditProductModal(pid, produto)
        await interaction.response.send_modal(modal)
        return

    # Se múltiplos resultados, mostrar opções como botões
    class EditSelectButton(discord.ui.Button):
        def __init__(self, produto_id: str, nome_label: str) -> None:
            label = f"{nome_label[:60]}"
            super().__init__(label=label, style=discord.ButtonStyle.primary)
            self.produto_id = produto_id

        async def callback(self, interaction: discord.Interaction) -> None:
            dados_local = carregar_dados()
            if self.produto_id not in dados_local["produtos"]:
                await interaction.response.send_message("❌ Produto não encontrado", ephemeral=True)
                return
            produto_local = dados_local["produtos"][self.produto_id]
            modal = EditProductModal(self.produto_id, produto_local)
            await interaction.response.send_modal(modal)

    class EditSelectView(discord.ui.View):
        def __init__(self, matches_list):
            super().__init__(timeout=120)
            for pid, prod in matches_list[:10]:
                self.add_item(EditSelectButton(pid, prod.get("nome", "")))

    embed = Embed(
        title="🔎 Produtos encontrados",
        description=f"Foram encontrados {len(matches)} produtos. Selecione qual deseja editar:",
        color=Color.blue()
    )
    for pid, prod in matches[:10]:
        embed.add_field(name=f"{prod.get('nome', '')} (ID: {pid})", value=prod.get("descricao", "-"), inline=False)

    view = EditSelectView(matches)
    await interaction.response.send_message(embed=embed, view=view, ephemeral=True)

# ============= COMANDOS DE CUPONS =============

@bot.tree.command(name="criar_cupom", description="Cria um novo cupom de desconto")
@app_commands.describe(
    codigo="Código do cupom",
    desconto="Percentual de desconto (0-100)",
    uso_maximo="Uso máximo (0 para ilimitado)",
    dias_validade="Dias de validade"
)
async def criar_cupom(
    interaction: discord.Interaction,
    codigo: str,
    desconto: int,
    uso_maximo: int = 0,
    dias_validade: int = 30
) -> None:
    """
    Cria um novo cupom de desconto para os clientes.
    
    Apenas administradores podem criar cupons.
    
    Args:
        interaction: Interação do Discord
        codigo: Código único do cupom (convertido para maiúsculas)
        desconto: Percentual de desconto (0-100)
        uso_maximo: Limite de usos (0 = ilimitado)
        dias_validade: Dias até expiração do cupom
    """
    if not await verificar_admin(interaction):
        await interaction.response.send_message("❌ Apenas administradores podem criar cupons", ephemeral=True)
        return
    
    dados = carregar_dados()
    
    if codigo.upper() in dados["cupons"]:
        await interaction.response.send_message("❌ Cupom já existe", ephemeral=True)
        return
    
    if desconto < 0 or desconto > 100:
        await interaction.response.send_message("❌ Desconto deve ser entre 0 e 100", ephemeral=True)
        return
    
    dados["cupons"][codigo.upper()] = {
        "codigo": codigo.upper(),
        "desconto": desconto,
        "uso_maximo": uso_maximo,
        "usos_atuais": 0,
        "validade": (datetime.now() + timedelta(days=dias_validade)).isoformat(),
        "criado_em": datetime.now().isoformat()
    }
    
    salvar_dados(dados)
    
    embed = Embed(
        title="✅ Cupom Criado",
        description=f"Cupom **{codigo.upper()}** foi criado",
        color=Color.green()
    )
    embed.add_field(name="Desconto", value=f"{desconto}%", inline=True)
    embed.add_field(name="Validade", value=f"{dias_validade} dias", inline=True)
    embed.add_field(name="Uso Máximo", value="Ilimitado" if uso_maximo == 0 else str(uso_maximo), inline=True)
    
    await interaction.response.send_message(embed=embed)

@bot.tree.command(name="listar_cupons", description="Lista todos os cupons ativos")
async def listar_cupons(interaction: discord.Interaction) -> None:
    """
    Lista todos os cupons de desconto criados.
    
    Exibe apenas para administradores.
    Mostra status, desconto e limite de usos.
    
    Args:
        interaction: Interação do Discord
    """
    if not await verificar_admin(interaction):
        await interaction.response.send_message("❌ Apenas administradores podem ver cupons", ephemeral=True)
        return
    
    dados = carregar_dados()
    
    if not dados["cupons"]:
        await interaction.response.send_message("❌ Nenhum cupom criado", ephemeral=True)
        return
    
    embed = Embed(
        title="🎟️ Cupons Ativos",
        color=Color.gold()
    )
    
    for codigo, cupom in dados["cupons"].items():
        validade = datetime.fromisoformat(cupom["validade"])
        status = "✅ Ativo" if validade > datetime.now() else "❌ Expirado"
        
        embed.add_field(
            name=f"{codigo} - {cupom['desconto']}% OFF",
            value=f"{status}\nUsos: {cupom['usos_atuais']}/{cupom['uso_maximo'] if cupom['uso_maximo'] > 0 else '∞'}",
            inline=False
        )
    
    await interaction.response.send_message(embed=embed)

# ============= COMANDOS DE COMPRA =============

@bot.tree.command(name="comprar", description="Inicia o processo de compra")
async def comprar(interaction: discord.Interaction) -> None:
    """
    Inicia o processo de compra interativo.
    
    Cria uma view com botões dos produtos disponíveis
    para que o usuário selecione qual deseja comprar.
    
    Args:
        interaction: Interação do Discord
    """
    dados = carregar_dados()
    
    if not dados["produtos"]:
        await interaction.response.send_message("❌ Nenhum produto disponível no momento", ephemeral=True)
        return
    
    # Criar view de seleção de produtos
    view = SelecaoProdutosView(dados["produtos"])
    
    embed = Embed(
        title="🛒 Sistema de Compra",
        description="Selecione um produto para continuar",
        color=Color.blue()
    )
    
    await interaction.response.send_message(embed=embed, view=view, ephemeral=True)

# ============= COMANDOS DE PEDIDOS =============

@bot.tree.command(name="meus_pedidos", description="Visualiza seus pedidos")
async def meus_pedidos(interaction: discord.Interaction) -> None:
    """
    Exibe todos os pedidos do usuário atual.
    
    Mostra os últimos 10 pedidos com:
    - ID do pedido
    - Valor total
    - Status atual
    - Data do pedido
    
    Args:
        interaction: Interação do Discord
    """
    dados = carregar_dados()
    user_id = str(interaction.user.id)
    
    pedidos_usuario = [p for p in dados["pedidos"].values() if p["usuario_id"] == user_id]
    
    if not pedidos_usuario:
        await interaction.response.send_message("❌ Você não tem pedidos", ephemeral=True)
        return
    
    embed = Embed(
        title="📋 Meus Pedidos",
        color=Color.blue()
    )
    
    for pedido in pedidos_usuario[-10:]:
        status_emoji = {
            "pendente": "⏳",
            "processando": "⚙️",
            "enviado": "📦",
            "entregue": "✅",
            "cancelado": "❌"
        }
        
        emoji = status_emoji.get(pedido["status"], "❓")
        embed.add_field(
            name=f"{emoji} Pedido #{pedido['id'][:8]}",
            value=f"**Valor:** R$ {pedido['total']:.2f}\n**Status:** {pedido['status']}\n**Data:** {pedido['data_pedido'][:10]}",
            inline=False
        )
    
    await interaction.response.send_message(embed=embed, ephemeral=True)

@bot.tree.command(name="pedidos_admin", description="Gerencia todos os pedidos")
async def pedidos_admin(interaction: discord.Interaction) -> None:
    """
    Exibe todos os pedidos do servidor (admin).
    
    Apenas administradores podem usar este comando.
    Mostra os últimos 20 pedidos com informações resumidas.
    
    Args:
        interaction: Interação do Discord
    """
    if not await verificar_admin(interaction):
        await interaction.response.send_message("❌ Apenas administradores", ephemeral=True)
        return
    
    dados = carregar_dados()
    
    if not dados["pedidos"]:
        await interaction.response.send_message("❌ Nenhum pedido ainda", ephemeral=True)
        return
    
    embed = Embed(
        title="📋 Todos os Pedidos",
        color=Color.orange()
    )
    
    for pedido in list(dados["pedidos"].values())[-20:]:
        usuario = bot.get_user(int(pedido["usuario_id"]))
        user_name = usuario.name if usuario else "Desconhecido"
        
        embed.add_field(
            name=f"Pedido #{pedido['id'][:8]} - {user_name}",
            value=f"**Valor:** R$ {pedido['total']:.2f}\n**Status:** {pedido['status']}\n**Entrega:** {pedido['tipo_entrega']}",
            inline=False
        )
    
    await interaction.response.send_message(embed=embed)

@bot.tree.command(name="atualizar_pedido", description="Atualiza status de um pedido")
@app_commands.describe(
    pedido_id="ID do pedido",
    status="Novo status (pendente/processando/enviado/entregue/cancelado)"
)
async def atualizar_pedido(
    interaction: discord.Interaction,
    pedido_id: str,
    status: str
) -> None:
    """
    Atualiza o status de um pedido existente.
    
    Apenas administradores podem atualizar pedidos.
    
    Args:
        interaction: Interação do Discord
        pedido_id: ID parcial do pedido
        status: Novo status (pendente/processando/enviado/entregue/cancelado)
    """
    if not await verificar_admin(interaction):
        await interaction.response.send_message("❌ Apenas administradores", ephemeral=True)
        return
    
    status_validos = ["pendente", "processando", "enviado", "entregue", "cancelado"]
    if status not in status_validos:
        await interaction.response.send_message(f"❌ Status inválido. Use: {', '.join(status_validos)}", ephemeral=True)
        return
    
    dados = carregar_dados()
    
    # Procurar pedido por ID parcial
    pedido_encontrado = None
    for pid, pedido in dados["pedidos"].items():
        if pid.startswith(pedido_id):
            pedido_encontrado = pedido
            break
    
    if not pedido_encontrado:
        await interaction.response.send_message("❌ Pedido não encontrado", ephemeral=True)
        return
    
    pedido_encontrado["status"] = status
    salvar_dados(dados)
    
    await interaction.response.send_message(f"✅ Pedido atualizado para **{status}**")

# ============= COMANDOS DE AVALIAÇÃO =============

@bot.tree.command(name="avaliar", description="Avalia um pedido recebido")
@app_commands.describe(
    pedido_id="ID do pedido",
    estrelas="Nota de 1 a 5",
    comentario="Seu comentário (opcional)"
)
async def avaliar(
    interaction: discord.Interaction,
    pedido_id: str,
    estrelas: int,
    comentario: str = ""
) -> None:
    """
    Permite ao cliente avaliar um pedido recebido.
    
    Cada pedido pode ser avaliado apenas uma vez por usuário.
    
    Args:
        interaction: Interação do Discord
        pedido_id: ID parcial do pedido
        estrelas: Avaliação de 1 a 5 estrelas
        comentario: Comentário opcional sobre a compra
    """
    if estrelas < 1 or estrelas > 5:
        await interaction.response.send_message("❌ Estrelas devem ser entre 1 e 5", ephemeral=True)
        return
    
    dados = carregar_dados()
    user_id = str(interaction.user.id)
    
    # Verificar se pedido existe e pertence ao usuário
    pedido_encontrado = None
    for pid, pedido in dados["pedidos"].items():
        if pid.startswith(pedido_id) and pedido["usuario_id"] == user_id:
            pedido_encontrado = pedido
            break
    
    if not pedido_encontrado:
        await interaction.response.send_message("❌ Pedido não encontrado", ephemeral=True)
        return
    
    # Verificar se já foi avaliado
    if any(a["pedido_id"] == pedido_encontrado["id"] and a["usuario_id"] == user_id for a in dados["avaliacoes"]):
        await interaction.response.send_message("❌ Você já avaliou este pedido", ephemeral=True)
        return
    
    avaliacao = {
        "id": str(gerar_id()),
        "pedido_id": pedido_encontrado["id"],
        "usuario_id": user_id,
        "usuario_nome": interaction.user.name,
        "estrelas": estrelas,
        "comentario": comentario,
        "data": datetime.now().isoformat()
    }
    
    dados["avaliacoes"].append(avaliacao)
    salvar_dados(dados)
    
    estrelas_emoji = "⭐" * estrelas
    embed = Embed(
        title="✅ Avaliação Registrada",
        description=f"{estrelas_emoji} ({estrelas}/5)",
        color=Color.green()
    )
    if comentario:
        embed.add_field(name="Comentário", value=comentario, inline=False)
    
    await interaction.response.send_message(embed=embed, ephemeral=True)

@bot.tree.command(name="avaliacoes", description="Visualiza avaliações dos produtos")
async def avaliacoes(interaction: discord.Interaction) -> None:
    """
    Exibe as avaliações dos clientes.
    
    Mostra a média geral de estrelas e as últimas 5 avaliações.
    
    Args:
        interaction: Interação do Discord
    """
    dados = carregar_dados()
    
    if not dados["avaliacoes"]:
        await interaction.response.send_message("❌ Nenhuma avaliação ainda", ephemeral=True)
        return
    
    embed = Embed(
        title="⭐ Avaliações dos Clientes",
        color=Color.gold()
    )
    
    media_estrelas = sum(a["estrelas"] for a in dados["avaliacoes"]) / len(dados["avaliacoes"])
    embed.add_field(name="Média Geral", value=f"{'⭐' * int(media_estrelas)} ({media_estrelas:.1f}/5)", inline=False)
    
    for avaliacao in list(dados["avaliacoes"])[-5:]:
        estrelas = "⭐" * avaliacao["estrelas"]
        embed.add_field(
            name=f"{avaliacao['usuario_nome']} - {estrelas}",
            value=avaliacao["comentario"] if avaliacao["comentario"] else "Sem comentário",
            inline=False
        )
    
    await interaction.response.send_message(embed=embed)

# ============= PAINEL ADMINISTRATIVO =============

@bot.tree.command(name="painel_admin", description="Abre o painel administrativo")
async def painel_admin(interaction: discord.Interaction) -> None:
    """
    Abre o painel administrativo com opções de gerenciamento.
    
    Apenas administradores podem usar este comando.
    Mostra botões para gerenciar produtos, cupons, pedidos e usuários.
    
    Args:
        interaction: Interação do Discord
    """
    if not await verificar_admin(interaction):
        await interaction.response.send_message("❌ Apenas administradores", ephemeral=True)
        return
    
    embed = Embed(
        title="🛠️ Painel Administrativo",
        description="Selecione uma opção para gerenciar o bot",
        color=Color.red()
    )
    
    view = PainelAdminView()
    await interaction.response.send_message(embed=embed, view=view, ephemeral=True)

# ============= VIEWS (Componentes de Interface) =============

class SelecaoProdutosView(discord.ui.View):
    """
    View que apresenta uma lista de produtos como botões.
    
    Cria um botão para cada produto disponível (máximo 10),
    permitindo que o usuário selecione qual deseja comprar.
    
    Attributes:
        produtos (Dict): Dicionário de produtos disponíveis
        carrinho (List): Lista de itens no carrinho (não utilizado nesta versão)
    """
    
    def __init__(self, produtos: Dict[str, Any]) -> None:
        """
        Inicializa a view com os produtos.
        
        Args:
            produtos: Dicionário com produtos disponíveis
        """
        super().__init__(timeout=300)
        self.produtos = produtos
        self.carrinho = []
        
        # Adicionar botões de produtos
        for pid, produto in list(produtos.items())[:10]:
            if produto["estoque"] > 0:
                self.add_item(BotaoProduto(pid, produto["nome"][:80]))
    
    async def on_timeout(self) -> None:
        """Chamado quando a view expira (5 minutos)."""
        pass

class BotaoProduto(discord.ui.Button):
    """
    Botão representando um produto individual.
    
    Ao ser clicado, mostra detalhes do produto e opções de compra.
    
    Attributes:
        produto_id (str): ID único do produto
    """
    
    def __init__(self, produto_id: str, nome: str) -> None:
        """
        Inicializa o botão do produto.
        
        Args:
            produto_id: ID único do produto
            nome: Nome do produto para exibir no botão
        """
        super().__init__(label=nome[:80], style=discord.ButtonStyle.primary)
        self.produto_id = produto_id
    
    async def callback(self, interaction: discord.Interaction) -> None:
        """
        Callback chamado quando o botão é clicado.
        
        Mostra detalhes do produto e opções de compra.
        
        Args:
            interaction: Interação do Discord
        """
        dados = carregar_dados()
        produto = dados["produtos"][self.produto_id]
        
        view = DialogoProdutoView(self.produto_id, produto)
        
        embed = Embed(
            title=produto["nome"],
            description=produto["descricao"],
            color=Color.blue()
        )
        embed.add_field(name="Preço", value=f"R$ {produto['preco']:.2f}", inline=True)
        embed.add_field(name="Estoque", value=f"{produto['estoque']} unidades", inline=True)
        
        await interaction.response.send_message(embed=embed, view=view, ephemeral=True)

class DialogoProdutoView(discord.ui.View):
    """
    View com opções de ação para um produto selecionado.
    
    Permite ao usuário adicionar o produto ao carrinho ou aplicar cupom.
    
    Attributes:
        produto_id (str): ID do produto
        produto (Dict): Dados do produto
    """
    
    def __init__(self, produto_id: str, produto: Dict[str, Any]) -> None:
        """
        Inicializa o diálogo do produto.
        
        Args:
            produto_id: ID único do produto
            produto: Dicionário com dados do produto
        """
        super().__init__(timeout=300)
        self.produto_id = produto_id
        self.produto = produto
    
    @discord.ui.button(label="Adicionar ao Carrinho", style=discord.ButtonStyle.success)
    async def adicionar_carrinho(
        self,
        interaction: discord.Interaction,
        button: discord.ui.Button
    ) -> None:
        """Permite seleção de quantidade."""
        view = SelecionarQuantidadeView(self.produto_id, self.produto)
        await interaction.response.send_message(
            "Quantas unidades deseja?",
            view=view,
            ephemeral=True
        )
    
    @discord.ui.button(label="Aplicar Cupom", style=discord.ButtonStyle.secondary)
    async def aplicar_cupom(
        self,
        interaction: discord.Interaction,
        button: discord.ui.Button
    ) -> None:
        """Abre modal para inserir código de cupom."""
        modal = ModalCupom()
        await interaction.response.send_modal(modal)

class SelecionarQuantidadeView(discord.ui.View):
    """
    View com botões para seleção de quantidade.
    
    Oferece opções rápidas (1, 2, 3, 5 unidades).
    
    Attributes:
        produto_id (str): ID do produto
        produto (Dict): Dados do produto
    """
    
    def __init__(self, produto_id: str, produto: Dict[str, Any]) -> None:
        """
        Inicializa a view de quantidade.
        
        Args:
            produto_id: ID único do produto
            produto: Dicionário com dados do produto
        """
        super().__init__(timeout=300)
        self.produto_id = produto_id
        self.produto = produto
    
    @discord.ui.button(label="1", style=discord.ButtonStyle.primary)
    async def quantidade_1(
        self,
        interaction: discord.Interaction,
        button: discord.ui.Button
    ) -> None:
        """Seleciona 1 unidade."""
        await self.processar_compra(interaction, 1)
    
    @discord.ui.button(label="2", style=discord.ButtonStyle.primary)
    async def quantidade_2(
        self,
        interaction: discord.Interaction,
        button: discord.ui.Button
    ) -> None:
        """Seleciona 2 unidades."""
        await self.processar_compra(interaction, 2)
    
    @discord.ui.button(label="3", style=discord.ButtonStyle.primary)
    async def quantidade_3(
        self,
        interaction: discord.Interaction,
        button: discord.ui.Button
    ) -> None:
        """Seleciona 3 unidades."""
        await self.processar_compra(interaction, 3)
    
    @discord.ui.button(label="5", style=discord.ButtonStyle.primary)
    async def quantidade_5(
        self,
        interaction: discord.Interaction,
        button: discord.ui.Button
    ) -> None:
        """Seleciona 5 unidades."""
        await self.processar_compra(interaction, 5)
    
    async def processar_compra(
        self,
        interaction: discord.Interaction,
        quantidade: int
    ) -> None:
        """
        Processa a compra com a quantidade selecionada.
        
        Cria um novo pedido, atualiza estoque e apresenta
        opções de tipo de entrega.
        
        Args:
            interaction: Interação do Discord
            quantidade: Quantidade de unidades a comprar
        """
        dados = carregar_dados()
        user_id = str(interaction.user.id)
        
        if quantidade > self.produto["estoque"]:
            await interaction.response.send_message(
                f"❌ Apenas {self.produto['estoque']} em estoque",
                ephemeral=True
            )
            return
        
        # Atualizar estoque
        dados["produtos"][self.produto_id]["estoque"] -= quantidade
        
        # Criar pedido
        pedido_id = str(gerar_id())
        valor_total = self.produto["preco"] * quantidade
        
        pedido = {
            "id": pedido_id,
            "usuario_id": user_id,
            "usuario_nome": interaction.user.name,
            "produtos": [{
                "id": self.produto_id,
                "nome": self.produto["nome"],
                "preco": self.produto["preco"],
                "quantidade": quantidade
            }],
            "subtotal": valor_total,
            "desconto": 0,
            "total": valor_total,
            "cupom_usado": None,
            "tipo_entrega": "manual",
            "status": "pendente",
            "data_pedido": datetime.now().isoformat()
        }
        
        dados["pedidos"][pedido_id] = pedido
        salvar_dados(dados)
        
        # View de tipo de entrega
        view = TipoEntregaView(pedido_id)
        
        embed = Embed(
            title="✅ Produto Adicionado",
            description=f"**{self.produto['nome']}** x{quantidade}",
            color=Color.green()
        )
        embed.add_field(name="Valor", value=f"R$ {valor_total:.2f}", inline=False)
        embed.add_field(
            name="Selecione a forma de entrega:",
            value="Automática ou Manual?",
            inline=False
        )
        
        await interaction.response.send_message(embed=embed, view=view, ephemeral=True)

class TipoEntregaView(discord.ui.View):
    """
    View para seleção do tipo de entrega do pedido.
    
    Oferece opções de entrega automática ou manual.
    
    Attributes:
        pedido_id (str): ID do pedido criado
    """
    
    def __init__(self, pedido_id: str) -> None:
        """
        Inicializa a view de entrega.
        
        Args:
            pedido_id: ID único do pedido
        """
        super().__init__(timeout=300)
        self.pedido_id = pedido_id
    
    @discord.ui.button(label="Entrega Automática", style=discord.ButtonStyle.success)
    async def entrega_automatica(
        self,
        interaction: discord.Interaction,
        button: discord.ui.Button
    ) -> None:
        """
        Seleciona entrega automática.
        
        Pedido é marcado como enviado imediatamente.
        
        Args:
            interaction: Interação do Discord
        """
        dados = carregar_dados()
        dados["pedidos"][self.pedido_id]["tipo_entrega"] = "automática"
        dados["pedidos"][self.pedido_id]["status"] = "enviado"
        salvar_dados(dados)
        
        embed = Embed(
            title="✅ Pedido Confirmado",
            description="Entrega automática ativada",
            color=Color.green()
        )
        embed.add_field(name="ID do Pedido", value=self.pedido_id[:16], inline=False)
        embed.add_field(name="Tipo de Entrega", value="Automática", inline=False)
        
        await interaction.response.send_message(embed=embed, ephemeral=True)
    
    @discord.ui.button(label="Entrega Manual", style=discord.ButtonStyle.secondary)
    async def entrega_manual(
        self,
        interaction: discord.Interaction,
        button: discord.ui.Button
    ) -> None:
        """
        Seleciona entrega manual.
        
        Pedido fica pendente até moderadores processarem.
        
        Args:
            interaction: Interação do Discord
        """
        dados = carregar_dados()
        dados["pedidos"][self.pedido_id]["tipo_entrega"] = "manual"
        salvar_dados(dados)
        
        embed = Embed(
            title="✅ Pedido Confirmado",
            description="Entrega manual - moderadores serão notificados",
            color=Color.green()
        )
        embed.add_field(name="ID do Pedido", value=self.pedido_id[:16], inline=False)
        embed.add_field(name="Tipo de Entrega", value="Manual", inline=False)
        
        await interaction.response.send_message(embed=embed, ephemeral=True)

class PainelAdminView(discord.ui.View):
    """
    View do painel administrativo com opções de gerenciamento.
    
    Oferece botões para acessar diferentes áreas de administração:
    - Produtos
    - Cupons
    - Pedidos
    - Usuários
    """
    
    @discord.ui.button(label="Produtos", style=discord.ButtonStyle.primary)
    async def produtos_btn(
        self,
        interaction: discord.Interaction,
        button: discord.ui.Button
    ) -> None:
        """Mostra comandos relacionados a produtos."""
        await interaction.response.send_message(
            "Use `/listar_produtos`, `/adicionar_produto`, `/editar_produto`, `/deletar_produto`",
            ephemeral=True
        )
    
    @discord.ui.button(label="Cupons", style=discord.ButtonStyle.primary)
    async def cupons_btn(
        self,
        interaction: discord.Interaction,
        button: discord.ui.Button
    ) -> None:
        """Mostra comandos relacionados a cupons."""
        await interaction.response.send_message(
            "Use `/criar_cupom` ou `/listar_cupons`",
            ephemeral=True
        )
    
    @discord.ui.button(label="Pedidos", style=discord.ButtonStyle.primary)
    async def pedidos_btn(
        self,
        interaction: discord.Interaction,
        button: discord.ui.Button
    ) -> None:
        """Mostra comandos relacionados a pedidos."""
        await interaction.response.send_message(
            "Use `/pedidos_admin` ou `/atualizar_pedido`",
            ephemeral=True
        )
    
    @discord.ui.button(label="Usuários", style=discord.ButtonStyle.primary)
    async def usuarios_btn(
        self,
        interaction: discord.Interaction,
        button: discord.ui.Button
    ) -> None:
        """Mostra estatísticas gerais."""
        dados = carregar_dados()
        await interaction.response.send_message(
            f"Total de usuários: {len(dados['usuarios'])}\n"
            f"Total de pedidos: {len(dados['pedidos'])}",
            ephemeral=True
        )

class ModalCupom(discord.ui.Modal, title="Aplicar Cupom"):
    """
    Modal para inserção e validação de código de cupom.
    
    Valida o cupom e aplica desconto ao pedido.
    """
    
    codigo = discord.ui.TextInput(
        label="Código do Cupom",
        placeholder="Digite o código",
        max_length=20
    )
    
    async def on_submit(self, interaction: discord.Interaction) -> None:
        """
        Processa a submissão do código do cupom.
        
        Valida:
        - Existência do cupom
        - Data de validade
        - Limite de usos
        
        Args:
            interaction: Interação do Discord
        """
        dados = carregar_dados()
        codigo = self.codigo.value.upper()
        
        if codigo not in dados["cupons"]:
            await interaction.response.send_message("❌ Cupom inválido", ephemeral=True)
            return
        
        cupom = dados["cupons"][codigo]
        validade = datetime.fromisoformat(cupom["validade"])
        
        if validade < datetime.now():
            await interaction.response.send_message("❌ Cupom expirado", ephemeral=True)
            return
        
        if cupom["uso_maximo"] > 0 and cupom["usos_atuais"] >= cupom["uso_maximo"]:
            await interaction.response.send_message(
                "❌ Cupom com uso máximo atingido",
                ephemeral=True
            )
            return
        
        cupom["usos_atuais"] += 1
        salvar_dados(dados)
        
        embed = Embed(
            title="✅ Cupom Aplicado",
            description=f"Desconto de **{cupom['desconto']}%**",
            color=Color.green()
        )
        
        await interaction.response.send_message(embed=embed, ephemeral=True)

# Modal para edição de produto (usado por /editar_por_nome)
class EditProductModal(discord.ui.Modal):
    """
    Modal dinâmica para editar um produto específico.
    Campos: nome, preco e estoque.
    """
    def __init__(self, produto_id: str, produto: dict) -> None:
        super().__init__(title="Editar Produto")
        self.produto_id = produto_id
        self.produto = produto

        # Campos do modal
        self.nome = discord.ui.TextInput(label="Nome", default=produto.get("nome", ""), max_length=100)
        self.preco = discord.ui.TextInput(label="Preço (ex: 19.99)", default=str(produto.get("preco", "0")))
        self.estoque = discord.ui.TextInput(label="Estoque (ex: 10)", default=str(produto.get("estoque", 0)))

        self.add_item(self.nome)
        self.add_item(self.preco)
        self.add_item(self.estoque)

    async def on_submit(self, interaction: discord.Interaction) -> None:
        dados = carregar_dados()
        if self.produto_id not in dados["produtos"]:
            await interaction.response.send_message("❌ Produto não encontrado", ephemeral=True)
            return

        # Validar e aplicar alterações
        novo_nome = self.nome.value.strip()
        try:
            novo_preco = float(self.preco.value.replace(",", "."))
        except Exception:
            await interaction.response.send_message("❌ Preço inválido. Use um número, ex: 19.99", ephemeral=True)
            return
        try:
            novo_estoque = int(float(self.estoque.value))
        except Exception:
            await interaction.response.send_message("❌ Estoque inválido. Use um número inteiro.", ephemeral=True)
            return

        produto = dados["produtos"][self.produto_id]
        produto["nome"] = novo_nome
        produto["preco"] = novo_preco
        produto["estoque"] = novo_estoque
        salvar_dados(dados)

        await interaction.response.send_message(f"✅ Produto **{produto['nome']}** atualizado com sucesso", ephemeral=True)

# ============= FUNÇÕES AUXILIARES =============

async def verificar_admin(interaction: discord.Interaction) -> bool:
    """
    Verifica se o usuário é administrador do servidor.
    
    Args:
        interaction: Interação do Discord
    
    Returns:
        bool: True se usuário é admin, False caso contrário
    """
    return interaction.user.guild_permissions.administrator

# ============= INICIALIZAÇÃO DO BOT =============

TOKEN = os.getenv("DISCORD_TOKEN")

if __name__ == "__main__":
    """
    Ponto de entrada do programa.
    
    Valida a presença do token Discord antes de iniciar o bot.
    O token deve estar configurado na variável de ambiente DISCORD_TOKEN
    via arquivo .env ou configuração do sistema.
    """
    if TOKEN is None or TOKEN == "DISCORD_TOKEN":
        print("❌ Por favor, defina a variável de ambiente DISCORD_TOKEN no arquivo .env")
        print("Exemplo: DISCORD_TOKEN=seu_token_aqui")
    else:
        bot.run(TOKEN)
