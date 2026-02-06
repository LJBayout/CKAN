#!/usr/bin/env python3
"""
Script para extrair dados de países/grupos do CKAN local
"""

import requests
import json
import urllib3

urllib3.disable_warnings(urllib3.exceptions.InsecureRequestWarning)

CKAN_URL = "https://localhost:8443"
API_URL = f"{CKAN_URL}/api/3/action/"
API_KEY = "eyJhbGciOiJIUzI1NiIsInR5cCI6IkpXVCJ9.eyJqdGkiOiJTZ3JuaGFwSUpzZlBJTUFKM25NNXp0eEtFZktNR0k4cDZHZnBOSUxhb2VvIiwiaWF0IjoxNzcwMzU1NTM1fQ.eieTn9Ld_UPcy3H8XCj5dV44NSQ_yeDevncKNlImI4U"

def create_sample_groups():
    """Cria grupos de exemplo (países) no CKAN local"""
    
    # Lista de países exemplo
    countries = [
        {'name': 'brasil', 'title': 'Brasil', 'description': 'Dados do Brasil'},
        {'name': 'argentina', 'title': 'Argentina', 'description': 'Dados da Argentina'},
        {'name': 'chile', 'title': 'Chile', 'description': 'Dados do Chile'},
        {'name': 'colombia', 'title': 'Colômbia', 'description': 'Dados da Colômbia'},
        {'name': 'peru', 'title': 'Peru', 'description': 'Dados do Peru'},
    ]
    
    print("=" * 70)
    print("🌎 CRIANDO GRUPOS DE PAÍSES NO CKAN LOCAL")
    print("=" * 70)
    
    headers = {'Authorization': API_KEY}
    created = []
    
    for country in countries:
        url = API_URL + "group_create"
        
        try:
            response = requests.post(url, json=country, headers=headers, verify=False)
            
            if response.status_code == 200:
                result = response.json()
                if result['success']:
                    print(f"✅ {country['title']:20s} criado!")
                    created.append(country['name'])
                else:
                    error = result.get('error', {})
                    if 'name' in error and 'already exists' in str(error['name']):
                        print(f"⚠️  {country['title']:20s} já existe")
                        created.append(country['name'])
                    else:
                        print(f"❌ {country['title']:20s} erro: {error}")
            else:
                print(f"❌ {country['title']:20s} erro HTTP {response.status_code}")
                
        except Exception as e:
            print(f"❌ {country['title']:20s} erro: {e}")
    
    print(f"\n✅ Total de grupos: {len(created)}")
    return created

def get_all_groups():
    """Obtém todos os grupos do CKAN local"""
    url = API_URL + "group_list"
    
    try:
        response = requests.get(url, verify=False)
        if response.status_code == 200:
            data = response.json()
            if data['success']:
                return data['result']
        return []
    except Exception as e:
        print(f"❌ Erro: {e}")
        return []

def get_group_details(group_name: str):
    """Obtém detalhes de um grupo"""
    url = API_URL + "group_show"
    params = {'id': group_name}
    
    try:
        response = requests.get(url, params=params, verify=False)
        if response.status_code == 200:
            data = response.json()
            if data['success']:
                return data['result']
        return None
    except Exception as e:
        print(f"❌ Erro ao obter {group_name}: {e}")
        return None

def extract_local_groups():
    """Extrai todos os grupos do CKAN local"""
    print("\n" + "=" * 70)
    print("📥 EXTRAINDO GRUPOS DO CKAN LOCAL")
    print("=" * 70)
    
    groups = get_all_groups()
    
    if not groups:
        print("⚠️  Nenhum grupo encontrado. Criando grupos de exemplo...")
        create_sample_groups()
        groups = get_all_groups()
    
    if not groups:
        print("❌ Não foi possível obter grupos")
        return []
    
    print(f"✅ Encontrados {len(groups)} grupos")
    print()
    
    all_data = []
    
    for group_name in groups:
        print(f"📦 {group_name}...", end=' ')
        details = get_group_details(group_name)
        
        if details:
            all_data.append(details)
            print(f"✅ ({details.get('package_count', 0)} datasets)")
        else:
            print("❌")
    
    return all_data

def save_data(data, filename='local_groups.json'):
    """Salva dados em JSON"""
    filepath = f"/Users/lucasbayout/Documents/untitled folder/{filename}"
    
    with open(filepath, 'w', encoding='utf-8') as f:
        json.dump(data, f, ensure_ascii=False, indent=2)
    
    print(f"\n💾 Dados salvos em: {filepath}")

if __name__ == "__main__":
    print()
    
    # Extrair grupos locais
    groups_data = extract_local_groups()
    
    if groups_data:
        # Exibir resumo
        print("\n" + "=" * 70)
        print("📊 RESUMO DOS GRUPOS LOCAIS")
        print("=" * 70)
        
        for group in groups_data:
            name = group.get('title') or group.get('name', 'N/A')
            code = group.get('name', 'N/A')
            packages = group.get('package_count', 0)
            
            print(f"  • {name:30s} [{code:15s}] {packages} datasets")
        
        # Salvar
        save_data(groups_data)
        
        print("\n✅ Extração concluída!")
    else:
        print("\n❌ Nenhum dado extraído")
    
    print()
