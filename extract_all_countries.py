#!/usr/bin/env python3
"""
Script para extrair TODOS os dados de países do HDX
Com barra de progresso e estatísticas detalhadas
"""

import os
import requests
import json
import time
from typing import List, Dict
from datetime import datetime

# Desabilitar warnings SSL
import urllib3
urllib3.disable_warnings(urllib3.exceptions.InsecureRequestWarning)

# Project root (for Airflow: set PROJECT_ROOT env; else same dir as this script)
PROJECT_ROOT = os.environ.get("PROJECT_ROOT", os.path.dirname(os.path.abspath(__file__)))
HDX_API = "https://data.humdata.org/api/3/action/"

def get_all_country_codes() -> List[str]:
    """Obtém lista completa de códigos de países"""
    url = HDX_API + "group_list"
    
    try:
        response = requests.get(url, timeout=30)
        response.raise_for_status()
        data = response.json()
        
        if data['success']:
            return data['result']
        return []
    except Exception as e:
        print(f"❌ Erro ao obter lista: {e}")
        return []

def get_country_details(country_code: str) -> Dict:
    """Obtém detalhes completos de um país"""
    url = HDX_API + "group_show"
    params = {'id': country_code, 'include_datasets': False}
    
    try:
        response = requests.get(url, params=params, timeout=30)
        response.raise_for_status()
        data = response.json()
        
        if data['success']:
            return data['result']
        return None
    except Exception as e:
        print(f"❌ Erro ao obter {country_code}: {e}")
        return None

def extract_relevant_fields(country_data: Dict) -> Dict:
    """Extrai apenas campos relevantes"""
    if not country_data:
        return None
    
    return {
        'code': country_data.get('name'),
        'name': country_data.get('display_name') or country_data.get('title'),
        'description': country_data.get('description', ''),
        'num_datasets': country_data.get('package_count', 0),
        'created': country_data.get('created', ''),
        'url': f"https://data.humdata.org/group/{country_data.get('name')}",
        'image_url': country_data.get('image_display_url', ''),
        
        # Dados geográficos (se disponível)
        'coordinates': None,
        'bbox': None
    }

def extract_all_countries(delay: float = 0.3) -> List[Dict]:
    """Extrai dados de TODOS os países"""
    
    print("=" * 80)
    print("🌍 EXTRAÇÃO COMPLETA DE DADOS DE PAÍSES - HDX")
    print("=" * 80)
    print(f"⏰ Início: {datetime.now().strftime('%Y-%m-%d %H:%M:%S')}")
    print()
    
    # Passo 1: Obter lista de códigos
    print("📋 Passo 1: Obtendo lista de países...")
    country_codes = get_all_country_codes()
    
    if not country_codes:
        print("❌ Falha ao obter lista de países!")
        return []
    
    total = len(country_codes)
    print(f"✅ Encontrados {total} países/territórios")
    print()
    
    # Passo 2: Extrair detalhes de cada país
    print(f"📥 Passo 2: Extraindo detalhes de {total} países...")
    print(f"⏱️  Estimativa de tempo: ~{int(total * delay / 60)} minutos")
    print("=" * 80)
    
    all_data = []
    errors = []
    start_time = time.time()
    
    for i, code in enumerate(country_codes, 1):
        # Barra de progresso
        progress = (i / total) * 100
        bar_length = 40
        filled = int(bar_length * i // total)
        bar = '█' * filled + '░' * (bar_length - filled)
        
        print(f"\r[{bar}] {progress:.1f}% | {i}/{total} | {code:10s}", end='', flush=True)
        
        # Extrair dados
        details = get_country_details(code)
        
        if details:
            clean_data = extract_relevant_fields(details)
            if clean_data:
                all_data.append(clean_data)
        else:
            errors.append(code)
        
        # Delay para não sobrecarregar API
        if i < total:
            time.sleep(delay)
    
    print()  # Nova linha após barra de progresso
    print("=" * 80)
    
    elapsed_time = time.time() - start_time
    
    # Estatísticas
    print(f"\n📊 ESTATÍSTICAS DA EXTRAÇÃO")
    print("-" * 80)
    print(f"✅ Países extraídos com sucesso: {len(all_data)}")
    print(f"❌ Erros: {len(errors)}")
    print(f"⏱️  Tempo total: {elapsed_time:.1f} segundos ({elapsed_time/60:.1f} minutos)")
    print(f"⚡ Velocidade média: {elapsed_time/total:.2f} segundos/país")
    
    if errors:
        print(f"\n⚠️  Países com erro: {', '.join(errors[:10])}")
        if len(errors) > 10:
            print(f"   ... e mais {len(errors) - 10} países")
    
    return all_data

def calculate_statistics(data: List[Dict]):
    """Calcula estatísticas dos dados"""
    if not data:
        return
    
    total_datasets = sum(c['num_datasets'] for c in data)
    avg_datasets = total_datasets / len(data)
    
    # Top 10 países com mais datasets
    top_countries = sorted(data, key=lambda x: x['num_datasets'], reverse=True)[:10]
    
    print(f"\n📈 ESTATÍSTICAS DOS DADOS")
    print("-" * 80)
    print(f"🌍 Total de países: {len(data)}")
    print(f"📦 Total de datasets: {total_datasets:,}")
    print(f"📊 Média de datasets por país: {avg_datasets:.1f}")
    print(f"🏆 Maior número de datasets: {top_countries[0]['num_datasets']} ({top_countries[0]['name']})")
    print(f"🔢 Menor número de datasets: {sorted(data, key=lambda x: x['num_datasets'])[0]['num_datasets']}")
    
    print(f"\n🏆 TOP 10 PAÍSES COM MAIS DATASETS")
    print("-" * 80)
    for i, country in enumerate(top_countries, 1):
        print(f"{i:2d}. {country['name']:40s} {country['num_datasets']:6,} datasets")

def save_data(data: List[Dict], filename: str = 'all_countries_hdx.json'):
    """Salva dados em JSON"""
    filepath = os.path.join(PROJECT_ROOT, filename)
    
    output = {
        'metadata': {
            'source': 'Humanitarian Data Exchange (HDX)',
            'api': HDX_API,
            'extracted_at': datetime.now().isoformat(),
            'total_countries': len(data),
            'total_datasets': sum(c['num_datasets'] for c in data)
        },
        'countries': data
    }
    
    with open(filepath, 'w', encoding='utf-8') as f:
        json.dump(output, f, ensure_ascii=False, indent=2)
    
    print(f"\n💾 Dados salvos em: {filepath}")
    print(f"📏 Tamanho do arquivo: {len(json.dumps(output)) / 1024:.1f} KB")

def save_csv(data: List[Dict], filename: str = 'all_countries_hdx.csv'):
    """Salva dados em CSV"""
    import csv
    
    filepath = os.path.join(PROJECT_ROOT, filename)
    
    with open(filepath, 'w', encoding='utf-8', newline='') as f:
        if not data:
            return
        
        fieldnames = ['code', 'name', 'num_datasets', 'url', 'created', 'description']
        writer = csv.DictWriter(f, fieldnames=fieldnames)
        
        writer.writeheader()
        for country in data:
            row = {k: country.get(k, '') for k in fieldnames}
            writer.writerow(row)
    
    print(f"💾 CSV salvo em: {filepath}")

if __name__ == "__main__":
    print()
    
    # Extrair todos os países
    all_countries = extract_all_countries(delay=0.3)
    
    if all_countries:
        # Calcular estatísticas
        calculate_statistics(all_countries)
        
        # Salvar dados
        save_data(all_countries)
        save_csv(all_countries)
        
        print()
        print("=" * 80)
        print("✅ EXTRAÇÃO COMPLETA CONCLUÍDA COM SUCESSO!")
        print("=" * 80)
        print()
        print("📂 Arquivos gerados:")
        print("   - all_countries_hdx.json (formato completo)")
        print("   - all_countries_hdx.csv (formato planilha)")
        print()
        print("💡 Use esses dados para análises, dashboards ou APIs!")
        print()
    else:
        print("\n❌ Nenhum dado foi extraído!")
