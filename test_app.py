import sys
import json
import os
from datetime import datetime

# Importar funções do app.py
sys.path.insert(0, os.path.dirname(__file__))

# Testar as funções utilitárias
def test_gerar_id():
    from app import gerar_id
    import time
    
    id1 = gerar_id()
    time.sleep(0.001)  # Pequena pausa para garantir timestamps diferentes
    id2 = gerar_id()
    
    print(f"✅ IDs gerados: {id1}, {id2}")
    assert id1 != id2, "IDs devem ser únicos"
    print("✅ test_gerar_id passou!")

def test_salvar_e_carregar_dados():
    from app import salvar_dados, carregar_dados
    
    # Criar dados de teste
    dados_teste = {
        "produtos": {
            "1": {"nome": "Produto Teste", "preco": 10.00}
        },
        "cupons": {},
        "pedidos": {},
        "usuarios": {},
        "avaliacoes": []
    }
    
    # Salvar
    salvar_dados(dados_teste)
    
    # Carregar
    dados_carregados = carregar_dados()
    
    print("✅ Dados salvos e carregados com sucesso")
    assert "1" in dados_carregados["produtos"], "Produto não foi salvo corretamente"
    print("✅ test_salvar_e_carregar_dados passou!")

if __name__ == "__main__":
    print("🧪 Executando testes...\n")
    
    try:
        test_gerar_id()
        test_salvar_e_carregar_dados()
        print("\n✅ Todos os testes passaram!")
    except Exception as e:
        print(f"\n❌ Erro: {e}")
