"""
config.py - Arquivo de configuração centralizado

Define constantes e configurações do bot de vendas Discord.
"""

import os
from dotenv import load_dotenv

# Carregar variáveis de ambiente
load_dotenv()

# ============= CONFIGURAÇÕES DISCORD =============

# Token do bot (obtido em discord.com/developers/applications)
DISCORD_TOKEN = os.getenv("DISCORD_TOKEN", "DISCORD_TOKEN")

# Prefixo de comandos legados (slash commands não usam prefixo)
COMMAND_PREFIX = "!"

# Timeout das views (componentes UI em segundos)
VIEW_TIMEOUT = 300  # 5 minutos

# ============= CONFIGURAÇÕES DE BANCO DE DADOS =============

# Nome do arquivo JSON de armazenamento
DATABASE_FILE = "vendas_data.json"

# Encoding do arquivo
DATABASE_ENCODING = "utf-8"

# ============= CONFIGURAÇÕES DE PRODUTO =============

# Número máximo de produtos a listar por vez
MAX_PRODUTOS_LISTAGEM = 10

# ============= CONFIGURAÇÕES DE PEDIDOS =============

# Status válidos de pedido
STATUS_PEDIDOS_VALIDOS = [
    "pendente",
    "processando",
    "enviado",
    "entregue",
    "cancelado"
]

# Tipos de entrega disponíveis
TIPOS_ENTREGA = [
    "automática",
    "manual"
]

# Limites de quantidade por botão de compra rápida
QUANTIDADES_RAPIDAS = [1, 2, 3, 5]

# ============= CONFIGURAÇÕES DE CUPONS =============

# Dias padrão de validade de cupom
CUPOM_DIAS_VALIDADE_PADRAO = 30

# Desconto máximo permitido (em percentual)
CUPOM_DESCONTO_MAXIMO = 100

# Desconto mínimo permitido (em percentual)
CUPOM_DESCONTO_MINIMO = 0

# ============= CONFIGURAÇÕES DE AVALIAÇÕES =============

# Número máximo de estrelas em avaliação
AVALIACAO_ESTRELAS_MAXIMO = 5

# Número mínimo de estrelas em avaliação
AVALIACAO_ESTRELAS_MINIMO = 1

# Número de avaliações a mostrar por vez
AVALIACAO_QUANTIDADE_LISTAGEM = 5

# ============= CONFIGURAÇÕES DE CORES (Discord) =============

# Cores para embedded messages (Discord RGB)
COR_SUCESSO = 0x00FF00      # Verde
COR_ERRO = 0xFF0000         # Vermelho
COR_INFO = 0x0099FF         # Azul
COR_AVISO = 0xFFAA00        # Laranja
COR_PREMIUM = 0xFFD700      # Ouro
COR_ADMIN = 0xFF0000         # Vermelho (admin)

# ============= VERIFICAÇÃO DE TOKEN =============

def validar_token() -> bool:
    """
    Valida se o token foi configurado corretamente.
    
    Returns:
        bool: True se token é válido, False caso contrário
    """
    return DISCORD_TOKEN and DISCORD_TOKEN != "DISCORD_TOKEN"
