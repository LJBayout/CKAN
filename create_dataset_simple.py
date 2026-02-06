#!/usr/bin/env python3
"""
Script modernizado baseado no exemplo original do CKAN
Compatível com Python 3 e usando requests

Versão original usava:
- urllib2 (Python 2)
- urllib.quote (Python 2)

Versão nova usa:
- requests (Python 3)
- json nativo (não precisa de quote)
"""

import requests
import json
import pprint
import urllib3

# Desabilitar warnings de SSL para desenvolvimento local
urllib3.disable_warnings(urllib3.exceptions.InsecureRequestWarning)

# ========================================
# CONFIGURAÇÃO - ALTERE AQUI
# ========================================

# URL do seu site CKAN
CKAN_SITE_URL = 'https://localhost:8443'

# Sua API key (obtenha em: Profile > API Tokens)
API_KEY = 'eyJhbGciOiJIUzI1NiIsInR5cCI6IkpXVCJ9.eyJqdGkiOiJTZ3JuaGFwSUpzZlBJTUFKM25NNXp0eEtFZktNR0k4cDZHZnBOSUxhb2VvIiwiaWF0IjoxNzcwMzU1NTM1fQ.eieTn9Ld_UPcy3H8XCj5dV44NSQ_yeDevncKNlImI4U'

# ========================================
# DADOS DO DATASET
# ========================================

# Detalhes do dataset que será criado
dataset_dict = {
    'name': 'my_dataset_name',
    'title': 'Meu Dataset',
    'notes': 'Uma descrição longa do meu dataset',
    'owner_org': 'prefeitura-municipal',  # ID ou nome da organização
    'tags': [
        {'name': 'exemplo'},
        {'name': 'teste'}
    ]
}

# ========================================
# CÓDIGO PRINCIPAL
# ========================================

def create_package(dataset_dict, api_key, site_url):
    """
    Cria um dataset (package) no CKAN
    
    Parâmetros:
        dataset_dict: dicionário com dados do dataset
        api_key: chave de API para autenticação
        site_url: URL do site CKAN
    
    Retorna:
        Dict com o dataset criado, ou None se houver erro
    """
    
    # Montar URL da API
    url = f'{site_url}/api/action/package_create'
    
    # Headers com autorização
    headers = {
        'Authorization': api_key,
        'Content-Type': 'application/json'
    }
    
    # Fazer requisição HTTP POST
    # Nota: requests.post já converte o dict para JSON automaticamente
    response = requests.post(
        url,
        json=dataset_dict,
        headers=headers,
        verify=False  # Apenas para desenvolvimento local com SSL self-signed
    )
    
    # Verificar código de resposta
    assert response.status_code == 200, f'Erro HTTP: {response.status_code}'
    
    # Parsear resposta JSON
    response_dict = response.json()
    
    # Verificar se foi bem sucedido
    assert response_dict['success'] is True, 'API retornou success=False'
    
    # Retornar o dataset criado
    return response_dict['result']


# ========================================
# EXECUÇÃO
# ========================================

if __name__ == '__main__':
    print("=" * 70)
    print("CRIANDO DATASET NO CKAN")
    print("=" * 70)
    print(f"Site: {CKAN_SITE_URL}")
    print(f"Dataset: {dataset_dict['name']}")
    print("=" * 70)
    print()
    
    try:
        # Criar o dataset
        created_package = create_package(dataset_dict, API_KEY, CKAN_SITE_URL)
        
        # Exibir resultado
        print("✅ Dataset criado com sucesso!")
        print()
        print("Dados do dataset criado:")
        print("-" * 70)
        pprint.pprint(created_package)
        print("-" * 70)
        print()
        print(f"🌐 URL: {CKAN_SITE_URL}/dataset/{created_package['name']}")
        print()
        
    except AssertionError as e:
        print(f"❌ Erro: {e}")
        if 'response' in locals():
            print(f"Resposta da API: {response.text}")
    
    except requests.exceptions.ConnectionError:
        print("❌ Erro: Não foi possível conectar ao CKAN")
        print(f"   Verifique se {CKAN_SITE_URL} está acessível")
    
    except Exception as e:
        print(f"❌ Erro inesperado: {e}")
        import traceback
        traceback.print_exc()


# ========================================
# COMPARAÇÃO COM CÓDIGO ORIGINAL
# ========================================
"""
CÓDIGO ORIGINAL (Python 2):
--------------------------
import urllib2
import urllib
import json

data_string = urllib.quote(json.dumps(dataset_dict))
request = urllib2.Request('http://.../')
request.add_header('Authorization', '***')
response = urllib2.urlopen(request, data_string)
response_dict = json.loads(response.read())


CÓDIGO NOVO (Python 3):
-----------------------
import requests
import json

response = requests.post(
    url,
    json=dataset_dict,  # Não precisa de quote ou dumps
    headers={'Authorization': api_key}
)
response_dict = response.json()  # Já faz o parse automático


PRINCIPAIS MUDANÇAS:
-------------------
1. urllib2 → requests (mais simples e moderno)
2. urllib.quote() → não necessário (requests faz automaticamente)
3. json.dumps() → não necessário (use json= em vez de data=)
4. response.read() → response.json() (parse automático)
5. Request() e add_header() → headers={} (mais simples)
6. urlopen() → requests.post() (mais legível)
"""
