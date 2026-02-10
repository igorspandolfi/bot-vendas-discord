# GUIA DE DESENVOLVIMENTO 👨‍💻

## Padrões de Código

### Documentação com Docstrings

Todas as funções e classes devem ter docstrings em formato Google:

```python
def minha_funcao(param1: str, param2: int) -> bool:
    """
    Descrição breve da função.
    
    Descrição mais detalhada se necessário.
    
    Args:
        param1 (str): Descrição do parâmetro 1
        param2 (int): Descrição do parâmetro 2
    
    Returns:
        bool: Descrição do retorno
    """
    pass
```

### Type Hints

Sempre use type hints para melhor legibilidade e IDE support:

```python
from typing import Dict, List, Optional, Any

async def minha_funcao(dados: Dict[str, Any]) -> List[str]:
    pass
```

### Nomes de Variáveis

- Use `snake_case` para variáveis, funções e arquivos
- Use `PascalCase` para classes
- Use `UPPER_CASE` para constantes

```python
# ✅ Correto
user_id = 12345
class UserManager: pass
BUFFER_SIZE = 1024

# ❌ Incorreto
userId = 12345
class user_manager: pass
buffer_size = 1024
```

## Estrutura de Commits

Use mensagens descritivas em inglês:

```
feat: adiciona novo comando de produtos
fix: corrige validação de cupom
docs: atualiza README com novos comandos
refactor: reorganiza views em módulo separado
```

## Testes

### Executar Testes Unitários

```bash
python test_app.py
```

### Adicionar Novo Teste

```python
def test_nova_funcionalidade():
    """Testa nova funcionalidade"""
    resultado = minha_funcao()
    assert resultado == esperado
```

## Deploy

### Para Replit

1. Crie conta em [replit.com](https://replit.com)
2. Crie novo Replit e selecione Python
3. Envie os arquivos:
   - `app.py`
   - `requirements.txt`
   - `.env` (com token)
4. Execute: `python app.py`

### Para DigitalOcean / VPS

```bash
# 1. SSH para servidor
ssh user@seu_servidor.com

# 2. Clonar repositório
git clone seu_repo.git
cd Bot-Vendas-Discord

# 3. Criar virtual environment
python3 -m venv venv
source venv/bin/activate

# 4. Instalar dependências
pip install -r requirements.txt

# 5. Criar arquivo .env
echo "DISCORD_TOKEN=seu_token" > .env

# 6. Executar com screen/tmux para persistência
screen -S bot
python app.py

# Para sair: Ctrl+A depois D
# Para voltar: screen -r bot
```

## Estrutura de Pastas Recomendada (Para Expansão)

```
Bot-Vendas-Discord/
├── app.py                 # Arquivo principal
├── config.py             # Configurações
├── cogs/                 # Comandos separados
│   ├── produtos.py
│   ├── pedidos.py
│   ├── cupons.py
│   └── admin.py
├── views/                # Views/UI components
│   └── modals.py
├── utils/                # Funções utilitárias
│   └── helpers.py
├── tests/                # Testes
│   └── test_app.py
├── requirements.txt
├── .env
├── .gitignore
└── README.md
```

## Melhorias Futuras

- [ ] Banco de dados SQL (ao invés de JSON)
- [ ] Cache com Redis
- [ ] Sistema de backup automático
- [ ] Webhooks para notificações
- [ ] Integração com pagamentos (Stripe, PayPal)
- [ ] Dashboard web para estatísticas
- [ ] Múltiplos idiomas
- [ ] Sistema de permissões mais granular

## Troubleshooting Development

### Recarregar código em desenvolvimento

Create uma função para reload:

```python
@bot.command()
async def reload(ctx):
    """Recarrega todos os cogs"""
    for filename in os.listdir('./cogs'):
        if filename.endswith('.py'):
            await bot.reload_extension(f'cogs.{filename[:-3]}')
    await ctx.send('✅ Cogs recarregados')
```

## Resources

- [discord.py Docs](https://discordpy.readthedocs.io/)
- [Discord Developer Portal](https://discord.com/developers/applications)
- [Python Type Hints](https://docs.python.org/3/library/typing.html)
- [Google Python Style Guide](https://google.github.io/styleguide/pyguide.html)
