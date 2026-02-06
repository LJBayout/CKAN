#!/usr/bin/env python3
"""
Script para criar um dataset no CKAN
Versão modernizada para Python 3 com requests
"""

import requests
import json
import pprint
import urllib3

# Desabilitar warnings de SSL para ambiente local
urllib3.disable_warnings(urllib3.exceptions.InsecureRequestWarning)

# Configuração do CKAN local
CKAN_URL = "https://localhost:8443"
API_KEY = "eyJhbGciOiJIUzI1NiIsInR5cCI6IkpXVCJ9.eyJqdGkiOiJTZ3JuaGFwSUpzZlBJTUFKM25NNXp0eEtFZktNR0k4cDZHZnBOSUxhb2VvIiwiaWF0IjoxNzcwMzU1NTM1fQ.eieTn9Ld_UPcy3H8XCj5dV44NSQ_yeDevncKNlImI4U"

def create_organization(org_name, org_title, org_description=""):
    """
    Cria uma organização no CKAN
    """
    print(f"\n{'='*60}")
    print(f"Criando organização: {org_title}")
    print(f"{'='*60}")
    
    url = f"{CKAN_URL}/api/3/action/organization_create"
    headers = {"Authorization": API_KEY}
    
    org_dict = {
        'name': org_name,
        'title': org_title,
        'description': org_description
    }
    
    try:
        response = requests.post(url, json=org_dict, headers=headers, verify=False)
        
        if response.status_code == 200:
            result = response.json()
            if result['success']:
                print(f"✅ Organização criada com sucesso!")
                print(f"   ID: {result['result']['id']}")
                print(f"   Nome: {result['result']['name']}")
                return result['result']['id']
        else:
            print(f"❌ Erro ao criar organização: {response.status_code}")
            print(f"   {response.text}")
            return None
    except Exception as e:
        print(f"❌ Erro: {e}")
        return None

def create_dataset(dataset_dict):
    """
    Cria um dataset no CKAN
    """
    print(f"\n{'='*60}")
    print(f"Criando dataset: {dataset_dict['title']}")
    print(f"{'='*60}")
    
    # URL da API
    url = f"{CKAN_URL}/api/3/action/package_create"
    
    # Headers com autorização
    headers = {
        'Authorization': API_KEY,
        'Content-Type': 'application/json'
    }
    
    try:
        # Fazer requisição POST
        response = requests.post(
            url, 
            json=dataset_dict, 
            headers=headers,
            verify=False  # Ignorar SSL em ambiente local
        )
        
        # Verificar resposta
        assert response.status_code == 200, f"Erro HTTP: {response.status_code}"
        
        # Parse JSON
        response_dict = response.json()
        assert response_dict['success'] is True, "API retornou success=False"
        
        # Dataset criado com sucesso
        created_package = response_dict['result']
        
        print(f"✅ Dataset criado com sucesso!")
        print(f"   ID: {created_package['id']}")
        print(f"   Nome: {created_package['name']}")
        print(f"   URL: {CKAN_URL}/dataset/{created_package['name']}")
        print(f"\n📦 Detalhes completos:")
        pprint.pprint(created_package)
        
        return created_package
        
    except requests.exceptions.RequestException as e:
        print(f"❌ Erro de conexão: {e}")
        return None
    except AssertionError as e:
        print(f"❌ Erro: {e}")
        if 'response' in locals():
            print(f"   Resposta: {response.text}")
        return None
    except Exception as e:
        print(f"❌ Erro inesperado: {e}")
        return None

def add_resource_to_dataset(package_id, resource_dict):
    """
    Adiciona um recurso (arquivo/link) a um dataset
    """
    print(f"\n{'='*60}")
    print(f"Adicionando recurso: {resource_dict['name']}")
    print(f"{'='*60}")
    
    url = f"{CKAN_URL}/api/3/action/resource_create"
    headers = {"Authorization": API_KEY}
    
    # Adicionar o package_id ao resource
    resource_dict['package_id'] = package_id
    
    try:
        response = requests.post(url, json=resource_dict, headers=headers, verify=False)
        
        if response.status_code == 200:
            result = response.json()
            if result['success']:
                print(f"✅ Recurso adicionado com sucesso!")
                print(f"   ID: {result['result']['id']}")
                print(f"   URL: {result['result']['url']}")
                return result['result']
        else:
            print(f"❌ Erro ao adicionar recurso: {response.status_code}")
            print(f"   {response.text}")
            return None
    except Exception as e:
        print(f"❌ Erro: {e}")
        return None

if __name__ == "__main__":
    print(f"\n{'='*60}")
    print("🚀 CRIANDO DATASET NO CKAN")
    print(f"{'='*60}")
    print(f"URL: {CKAN_URL}")
    print(f"{'='*60}")
    
    # 1. Criar organização primeiro
    org_id = create_organization(
        org_name='prefeitura-municipal',
        org_title='Prefeitura Municipal',
        org_description='Dados abertos da Prefeitura Municipal'
    )
    
    if not org_id:
        print("\n⚠️  Tentando usar organização existente...")
        org_id = 'prefeitura-municipal'
    
    # 2. Definir detalhes do dataset
    dataset_dict = {
        'name': 'gastos-educacao-2024',
        'title': 'Gastos com Educação 2024',
        'notes': 'Dataset contendo as despesas da Secretaria de Educação no ano de 2024. Inclui gastos com pessoal, infraestrutura, materiais didáticos e programas especiais.',
        'owner_org': org_id,
        'tags': [
            {'name': 'educacao'},
            {'name': 'orcamento'},
            {'name': '2024'},
            {'name': 'transparencia'}
        ],
        'extras': [
            {'key': 'Frequência de Atualização', 'value': 'Mensal'},
            {'key': 'Fonte', 'value': 'Secretaria de Educação'},
            {'key': 'Período', 'value': 'Janeiro a Dezembro 2024'}
        ]
    }
    
    # 3. Criar o dataset
    created_package = create_dataset(dataset_dict)
    
    if created_package:
        # 4. Adicionar recursos (arquivos/links) ao dataset
        print(f"\n{'='*60}")
        print("Adicionando recursos ao dataset...")
        print(f"{'='*60}")
        
        # Recurso 1: Link para dados CSV
        resource1 = {
            'name': 'Gastos Janeiro 2024',
            'description': 'Planilha com gastos detalhados de janeiro/2024',
            'url': 'https://exemplo.com/dados/gastos_jan_2024.csv',
            'format': 'CSV'
        }
        add_resource_to_dataset(created_package['id'], resource1)
        
        # Recurso 2: Link para relatório PDF
        resource2 = {
            'name': 'Relatório Anual 2024',
            'description': 'Relatório consolidado anual em PDF',
            'url': 'https://exemplo.com/relatorios/relatorio_2024.pdf',
            'format': 'PDF'
        }
        add_resource_to_dataset(created_package['id'], resource2)
        
        print(f"\n{'='*60}")
        print("✅ PROCESSO CONCLUÍDO COM SUCESSO!")
        print(f"{'='*60}")
        print(f"\n📌 Acesse seu dataset em:")
        print(f"   {CKAN_URL}/dataset/{created_package['name']}")
        print(f"\n💡 Dica: Faça login como 'admin' para editar o dataset")
        print()
    else:
        print(f"\n{'='*60}")
        print("❌ Falha ao criar dataset")
        print(f"{'='*60}\n")
