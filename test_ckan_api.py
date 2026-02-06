#!/usr/bin/env python3
"""
Script para testar a API do CKAN
Desabilita warnings de SSL para testes locais
"""

import requests
import urllib3
import json

urllib3.disable_warnings(urllib3.exceptions.InsecureRequestWarning)

API_BASE = "https://localhost:8443/api/3/action"
API_KEY = "eyJhbGciOiJIUzI1NiIsInR5cCI6IkpXVCJ9.eyJqdGkiOiJTZ3JuaGFwSUpzZlBJTUFKM25NNXp0eEtFZktNR0k4cDZHZnBOSUxhb2VvIiwiaWF0IjoxNzcwMzU1NTM1fQ.eieTn9Ld_UPcy3H8XCj5dV44NSQ_yeDevncKNlImI4U"

def test_status():
    """Testa o status do CKAN"""
    print("=" * 60)
    print("1. Testando STATUS do CKAN")
    print("=" * 60)
    
    url = f"{API_BASE}/status_show"
    response = requests.get(url, verify=False)
    
    if response.status_code == 200:
        data = response.json()
        print("✅ CKAN está funcionando!")
        print(f"   Versão: {data['result']['ckan_version']}")
        print(f"   Título: {data['result']['site_title']}")
        print(f"   Extensões: {', '.join(data['result']['extensions'])}")
    else:
        print(f"❌ Erro: {response.status_code}")
    print()

def test_list_packages():
    """Lista todos os datasets"""
    print("=" * 60)
    print("2. Listando DATASETS")
    print("=" * 60)
    
    url = f"{API_BASE}/package_list"
    response = requests.get(url, verify=False)
    
    if response.status_code == 200:
        data = response.json()
        packages = data['result']
        print(f"✅ Total de datasets: {len(packages)}")
        if packages:
            print("   Datasets encontrados:")
            for pkg in packages:
                print(f"   - {pkg}")
        else:
            print("   Nenhum dataset ainda. Vamos criar um!")
    else:
        print(f"❌ Erro: {response.status_code}")
    print()

def test_create_dataset():
    """Cria um dataset de teste"""
    print("=" * 60)
    print("3. Criando DATASET de TESTE")
    print("=" * 60)
    
    url = f"{API_BASE}/package_create"
    headers = {"Authorization": API_KEY}
    
    data = {
        "name": "dataset-teste-2024",
        "title": "Dataset de Teste 2024",
        "notes": "Este é um dataset de teste criado via API",
        "tags": [
            {"name": "teste"},
            {"name": "api"},
            {"name": "demo"}
        ]
    }
    
    response = requests.post(url, json=data, headers=headers, verify=False)
    
    if response.status_code == 200:
        result = response.json()['result']
        print(f"✅ Dataset criado com sucesso!")
        print(f"   ID: {result['id']}")
        print(f"   Nome: {result['name']}")
        print(f"   Título: {result['title']}")
        print(f"   URL: https://localhost:8443/dataset/{result['name']}")
    else:
        print(f"❌ Erro ao criar dataset: {response.status_code}")
        print(f"   Detalhes: {response.text}")
    print()

def test_search_datasets():
    """Busca datasets"""
    print("=" * 60)
    print("4. Buscando DATASETS (palavra: 'teste')")
    print("=" * 60)
    
    url = f"{API_BASE}/package_search"
    params = {"q": "teste", "rows": 5}
    
    response = requests.get(url, params=params, verify=False)
    
    if response.status_code == 200:
        data = response.json()['result']
        print(f"✅ Encontrados: {data['count']} resultados")
        
        for ds in data['results']:
            print(f"\n   📦 {ds['title']}")
            print(f"      Nome: {ds['name']}")
            print(f"      Descrição: {ds.get('notes', 'Sem descrição')[:60]}...")
            print(f"      Tags: {', '.join([tag['name'] for tag in ds.get('tags', [])])}")
    else:
        print(f"❌ Erro: {response.status_code}")
    print()

def test_list_organizations():
    """Lista organizações"""
    print("=" * 60)
    print("5. Listando ORGANIZAÇÕES")
    print("=" * 60)
    
    url = f"{API_BASE}/organization_list"
    params = {"all_fields": True}
    
    response = requests.get(url, params=params, verify=False)
    
    if response.status_code == 200:
        data = response.json()['result']
        print(f"✅ Total de organizações: {len(data)}")
        
        if data:
            for org in data:
                print(f"\n   🏢 {org['title']}")
                print(f"      Nome: {org['name']}")
                print(f"      Descrição: {org.get('description', 'Sem descrição')[:60]}")
        else:
            print("   Nenhuma organização criada ainda.")
    else:
        print(f"❌ Erro: {response.status_code}")
    print()

if __name__ == "__main__":
    print("\n" + "=" * 60)
    print("🚀 TESTE DA API DO CKAN")
    print("=" * 60)
    print(f"URL Base: {API_BASE}")
    print("=" * 60)
    print()
    
    try:
        test_status()
        test_list_packages()
        test_create_dataset()
        test_search_datasets()
        test_list_organizations()
        
        print("=" * 60)
        print("✅ TODOS OS TESTES CONCLUÍDOS!")
        print("=" * 60)
        print()
        print("📖 Próximos passos:")
        print("   1. Acesse: https://localhost:8443")
        print("   2. Login: admin / admin123")
        print("   3. Explore a interface web")
        print("   4. Crie datasets, organizações e grupos")
        print()
        print("📚 Documentação da API:")
        print("   https://docs.ckan.org/en/latest/api/")
        print()
        
    except requests.exceptions.ConnectionError:
        print("❌ ERRO: Não foi possível conectar ao CKAN")
        print("   Verifique se os containers estão rodando:")
        print("   $ cd ckan-docker && docker-compose ps")
    except Exception as e:
        print(f"❌ ERRO inesperado: {e}")
