#!/usr/bin/env python3
"""
EXTRAÇÃO COMPLETA: Regulações de TODOS os 254 países
Este script extrai regulações de todos os países e salva em CSVs individuais
"""

import requests
import json
import csv
import time
import os
from typing import List, Dict
from datetime import datetime

import urllib3
urllib3.disable_warnings(urllib3.exceptions.InsecureRequestWarning)

# Project root (for Airflow: set PROJECT_ROOT env; else same dir as this script)
PROJECT_ROOT = os.environ.get("PROJECT_ROOT", os.path.dirname(os.path.abspath(__file__)))
HDX_API = "https://data.humdata.org/api/3/action/"
OUTPUT_DIR = os.path.join(PROJECT_ROOT, "regulations_by_country")

# Palavras-chave para identificar datasets de regulações
REGULATION_KEYWORDS = [
    'regulation', 'law', 'legal', 'legislation', 'policy',
    'act', 'decree', 'statute', 'compliance', 'norm',
    'rule', 'standard', 'code', 'directive'
]

def load_countries() -> List[Dict]:
    """Carrega lista de países do arquivo JSON gerado anteriormente"""
    filepath = os.path.join(PROJECT_ROOT, "all_countries_hdx.json")
    
    try:
        with open(filepath, 'r', encoding='utf-8') as f:
            data = json.load(f)
            return data.get('countries', [])
    except FileNotFoundError:
        print(f"❌ Arquivo {filepath} não encontrado!")
        return []

def search_regulations_by_country(country_code: str) -> List[Dict]:
    """Busca datasets de regulações para um país"""
    url = HDX_API + "package_search"
    all_results = []
    seen_ids = set()
    
    # Buscar por palavras-chave
    for keyword in REGULATION_KEYWORDS:
        params = {
            'fq': f'groups:{country_code}',
            'q': keyword,
            'rows': 100
        }
        
        try:
            response = requests.get(url, params=params, timeout=30)
            
            if response.status_code == 200:
                data = response.json()
                if data.get('success'):
                    for result in data['result']['results']:
                        if result['id'] not in seen_ids:
                            all_results.append(result)
                            seen_ids.add(result['id'])
        except:
            continue
        
        time.sleep(0.15)
    
    return all_results

def extract_dataset_info(dataset: Dict, country_code: str, country_name: str) -> Dict:
    """Extrai informações relevantes"""
    return {
        'country_code': country_code,
        'country_name': country_name,
        'dataset_id': dataset.get('id', ''),
        'dataset_name': dataset.get('name', ''),
        'title': dataset.get('title', ''),
        'description': (dataset.get('notes', '') or '')[:500],
        'organization': dataset.get('organization', {}).get('title', ''),
        'tags': ', '.join([tag.get('name', '') for tag in dataset.get('tags', [])]),
        'created': dataset.get('metadata_created', ''),
        'modified': dataset.get('metadata_modified', ''),
        'url': f"https://data.humdata.org/dataset/{dataset.get('name', '')}",
        'num_resources': dataset.get('num_resources', 0),
        'license': dataset.get('license_title', ''),
    }

def save_country_csv(country_code: str, country_name: str, regulations: List[Dict]):
    """Salva CSV de um país"""
    if not regulations:
        return
    
    os.makedirs(OUTPUT_DIR, exist_ok=True)
    filename = f"{OUTPUT_DIR}/{country_code}_{country_name.replace(' ', '_')}_regulations.csv"
    
    with open(filename, 'w', encoding='utf-8', newline='') as f:
        fieldnames = [
            'country_code', 'country_name', 'dataset_id', 'dataset_name',
            'title', 'description', 'organization', 'tags',
            'created', 'modified', 'url', 'num_resources', 'license'
        ]
        
        writer = csv.DictWriter(f, fieldnames=fieldnames)
        writer.writeheader()
        writer.writerows(regulations)

def save_consolidated_csv(all_data: List[Dict]):
    """Salva CSV consolidado"""
    filename = f"{OUTPUT_DIR}/ALL_COUNTRIES_regulations_consolidated.csv"
    
    with open(filename, 'w', encoding='utf-8', newline='') as f:
        fieldnames = [
            'country_code', 'country_name', 'dataset_id', 'dataset_name',
            'title', 'description', 'organization', 'tags',
            'created', 'modified', 'url', 'num_resources', 'license'
        ]
        
        writer = csv.DictWriter(f, fieldnames=fieldnames)
        writer.writeheader()
        writer.writerows(all_data)

def extract_all_regulations():
    """Extrai regulações de TODOS os países"""
    print("\n" + "=" * 80)
    print("📋 EXTRAÇÃO COMPLETA DE REGULAÇÕES - 254 PAÍSES")
    print("=" * 80)
    print(f"⏰ Início: {datetime.now().strftime('%Y-%m-%d %H:%M:%S')}")
    
    countries = load_countries()
    
    if not countries:
        print("❌ Erro ao carregar países!")
        return
    
    total = len(countries)
    print(f"✅ {total} países carregados")
    print(f"⏱️  Tempo estimado: ~{int(total * 5 / 60)} minutos")
    
    os.makedirs(OUTPUT_DIR, exist_ok=True)
    
    print(f"\n📥 Iniciando extração...")
    print("=" * 80)
    
    all_regulations = []
    countries_with_data = 0
    total_datasets = 0
    start_time = time.time()
    
    for i, country in enumerate(countries, 1):
        code = country.get('code', '')
        name = country.get('name', '')
        
        # Barra de progresso
        progress = (i / total) * 100
        filled = int(40 * i // total)
        bar = '█' * filled + '░' * (40 - filled)
        
        print(f"\r[{bar}] {progress:.1f}% | {i}/{total} | {name[:25]:25s}", end='', flush=True)
        
        # Buscar regulações
        regs_raw = search_regulations_by_country(code)
        
        if regs_raw:
            regs_data = [extract_dataset_info(ds, code, name) for ds in regs_raw]
            save_country_csv(code, name, regs_data)
            all_regulations.extend(regs_data)
            countries_with_data += 1
            total_datasets += len(regs_data)
        
        time.sleep(0.2)
    
    print()
    print("=" * 80)
    
    elapsed = time.time() - start_time
    
    # Salvar consolidado
    if all_regulations:
        save_consolidated_csv(all_regulations)
    
    # Estatísticas
    print("\n" + "=" * 80)
    print("📊 ESTATÍSTICAS FINAIS")
    print("=" * 80)
    print(f"✅ Países processados: {total}")
    print(f"📋 Países com regulações: {countries_with_data}")
    print(f"📦 Total de datasets: {total_datasets}")
    print(f"📊 Média por país: {total_datasets / max(countries_with_data, 1):.1f}")
    print(f"⏱️  Tempo: {elapsed:.0f}s ({elapsed/60:.1f} min)")
    
    # Top 10
    country_counts = {}
    for reg in all_regulations:
        country_counts[reg['country_name']] = country_counts.get(reg['country_name'], 0) + 1
    
    print("\n🏆 TOP 10 PAÍSES COM MAIS REGULAÇÕES")
    print("-" * 80)
    
    for i, (country, count) in enumerate(sorted(country_counts.items(), key=lambda x: x[1], reverse=True)[:10], 1):
        print(f"{i:2d}. {country:40s} {count:4d} datasets")
    
    print("\n" + "=" * 80)
    print("✅ EXTRAÇÃO COMPLETA CONCLUÍDA!")
    print("=" * 80)
    print(f"\n📂 Diretório: {OUTPUT_DIR}")
    print(f"📄 Arquivos CSV: {countries_with_data + 1}")
    print(f"   • ALL_COUNTRIES_regulations_consolidated.csv (consolidado)")
    print(f"   • {countries_with_data} arquivos individuais por país")
    print()

if __name__ == "__main__":
    import sys
    print()
    print("🚀 Este script irá extrair regulações de TODOS os 254 países")
    print("   Tempo estimado: 15-20 minutos")
    print()
    # Skip prompt when run by Airflow or non-interactive
    if not os.environ.get("AIRFLOW_CTX_DAG_ID") and sys.stdin.isatty():
        input("Pressione ENTER para iniciar...")
    extract_all_regulations()
