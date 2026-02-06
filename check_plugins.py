#!/usr/bin/env python3
"""
Script para verificar plugins ativos no CKAN
"""

import requests
import urllib3

urllib3.disable_warnings(urllib3.exceptions.InsecureRequestWarning)

CKAN_URL = "https://localhost:8443"

def check_plugins():
    """Verifica plugins ativos via API"""
    print("=" * 70)
    print("🔌 PLUGINS ATIVOS NO CKAN")
    print("=" * 70)
    
    url = f"{CKAN_URL}/api/3/action/status_show"
    
    try:
        response = requests.get(url, verify=False)
        
        if response.status_code == 200:
            data = response.json()['result']
            
            print(f"\n📦 Versão CKAN: {data['ckan_version']}")
            print(f"🌐 Site: {data['site_url']}")
            print(f"\n🔌 Extensões Ativas:")
            print("-" * 70)
            
            for i, ext in enumerate(data['extensions'], 1):
                print(f"   {i}. {ext}")
            
            print("-" * 70)
            print(f"\n✅ Total de plugins: {len(data['extensions'])}")
            
            # Verificar se stats está ativo
            if 'stats' in data['extensions']:
                print(f"\n📊 Plugin 'stats' está ATIVO!")
                print(f"   Acesse: {CKAN_URL}/stats")
            else:
                print(f"\n⚠️  Plugin 'stats' NÃO está ativo")
            
            return True
        else:
            print(f"❌ Erro: {response.status_code}")
            return False
            
    except Exception as e:
        print(f"❌ Erro ao conectar: {e}")
        return False

def test_stats_page():
    """Testa se a página de estatísticas existe"""
    print("\n" + "=" * 70)
    print("📊 TESTANDO PÁGINA DE ESTATÍSTICAS")
    print("=" * 70)
    
    url = f"{CKAN_URL}/stats"
    
    try:
        response = requests.get(url, verify=False, allow_redirects=True)
        
        if response.status_code == 200:
            print(f"✅ Página /stats está acessível!")
            print(f"   URL: {url}")
            
            # Verificar se tem conteúdo de stats
            if 'Total number of Datasets' in response.text or 'Statistics' in response.text:
                print(f"✅ Página contém estatísticas!")
            else:
                print(f"⚠️  Página carregou mas pode estar vazia")
        else:
            print(f"❌ Erro HTTP: {response.status_code}")
            print(f"   A página /stats pode não estar disponível")
            
    except Exception as e:
        print(f"❌ Erro: {e}")

if __name__ == "__main__":
    print()
    check_plugins()
    test_stats_page()
    print("\n" + "=" * 70)
    print("✅ VERIFICAÇÃO CONCLUÍDA")
    print("=" * 70)
    print()
