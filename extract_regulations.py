#!/usr/bin/env python3
"""
Extrator de Regulações/Legislações por País do HDX
Busca datasets relacionados a regulamentações e salva por país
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

HDX_API = "https://data.humdata.org/api/3/action/"
OUTPUT_DIR = "/Users/lucasbayout/Documents/untitled folder/regulations_by_country"

# Palavras-chave para identificar datasets de regulações
REGULATION_KEYWORDS = [
    'regulation', 'regulacao', 'law', 'lei', 'legal', 'legislation',
    'policy', 'politica', 'act', 'decree', 'decreto', 'statute',
    'ordinance', 'compliance', 'conformidade', 'norm', 'norma',
    'rule', 'regra', 'standard', 'padrao', 'code', 'codigo',
    'directive', 'diretiva', 'mandate', 'mandato'
]

def load_countries() -> List[Dict]:
    """Carrega lista de países do arquivo JSON gerado anteriormente"""
    filepath = "/Users/lucasbayout/Documents/untitled folder/all_countries_hdx.json"
    
    try:
        with open(filepath, 'r', encoding='utf-8') as f:
            data = json.load(f)
            return data.get('countries', [])
    except FileNotFoundError:
        print(f"❌ Arquivo {filepath} não encontrado!")
        print("   Execute primeiro: python3 extract_all_countries.py")
        return []

def search_regulations_by_country(country_code: str, country_name: str) -> List[Dict]:
    """
    Busca datasets de regulações para um país específico
    """
    url = HDX_API + "package_search"
    
    all_results = []
    
    # Buscar por palavras-chave de regulação
    for keyword in REGULATION_KEYWORDS[:5]:  # Limitar para não sobrecarregar
        params = {
            'fq': f'groups:{country_code}',
            'q': keyword,
            'rows': 100,
            'start': 0
        }
        
        try:
            response = requests.get(url, params=params, timeout=30)
            
            if response.status_code == 200:
                data = response.json()
                if data.get('success'):
                    results = data['result']['results']
                    
                    # Adicionar apenas se não estiver duplicado
                    for result in results:
                        if not any(r['id'] == result['id'] for r in all_results):
                            all_results.append(result)
        except Exception as e:
            print(f"  ⚠️  Erro ao buscar '{keyword}': {e}")
            continue
        
        time.sleep(0.2)  # Delay entre requisições
    
    return all_results

def extract_dataset_info(dataset: Dict, country_code: str, country_name: str) -> Dict:
    """
    Extrai informações relevantes de um dataset
    """
    return {
        'country_code': country_code,
        'country_name': country_name,
        'dataset_id': dataset.get('id', ''),
        'dataset_name': dataset.get('name', ''),
        'title': dataset.get('title', ''),
        'description': (dataset.get('notes', '') or '')[:500],  # Limitar descrição
        'organization': dataset.get('organization', {}).get('title', ''),
        'tags': ', '.join([tag.get('name', '') for tag in dataset.get('tags', [])]),
        'created': dataset.get('metadata_created', ''),
        'modified': dataset.get('metadata_modified', ''),
        'url': f"https://data.humdata.org/dataset/{dataset.get('name', '')}",
        'num_resources': dataset.get('num_resources', 0),
        'license': dataset.get('license_title', ''),
    }

def save_country_regulations_csv(country_code: str, country_name: str, regulations: List[Dict]):
    """
    Salva regulações de um país em arquivo CSV individual
    """
    if not regulations:
        return
    
    # Criar diretório se não existir
    os.makedirs(OUTPUT_DIR, exist_ok=True)
    
    # Nome do arquivo
    filename = f"{OUTPUT_DIR}/{country_code}_{country_name.replace(' ', '_')}_regulations.csv"
    
    # Escrever CSV
    with open(filename, 'w', encoding='utf-8', newline='') as f:
        fieldnames = [
            'country_code', 'country_name', 'dataset_id', 'dataset_name',
            'title', 'description', 'organization', 'tags',
            'created', 'modified', 'url', 'num_resources', 'license'
        ]
        
        writer = csv.DictWriter(f, fieldnames=fieldnames)
        writer.writeheader()
        
        for reg in regulations:
            writer.writerow(reg)
    
    print(f"  💾 Salvo: {filename}")

def save_consolidated_csv(all_data: List[Dict]):
    """
    Salva todas as regulações em um único CSV consolidado
    """
    filename = f"{OUTPUT_DIR}/ALL_COUNTRIES_regulations_consolidated.csv"
    
    with open(filename, 'w', encoding='utf-8', newline='') as f:
        fieldnames = [
            'country_code', 'country_name', 'dataset_id', 'dataset_name',
            'title', 'description', 'organization', 'tags',
            'created', 'modified', 'url', 'num_resources', 'license'
        ]
        
        writer = csv.DictWriter(f, fieldnames=fieldnames)
        writer.writeheader()
        
        for data in all_data:
            writer.writerow(data)
    
    print(f"\n💾 Consolidado salvo: {filename}")
    return filename

def extract_all_regulations(limit_countries: int = None):
    """
    Extrai regulações de todos os países
    """
    print("\n" + "=" * 80)
    print("📋 EXTRAÇÃO DE REGULAÇÕES POR PAÍS - HDX")
    print("=" * 80)
    print(f"⏰ Início: {datetime.now().strftime('%Y-%m-%d %H:%M:%S')}")
    
    # Carregar países
    print("\n📂 Carregando lista de países...")
    countries = load_countries()
    
    if not countries:
        print("❌ Não foi possível carregar países!")
        return
    
    if limit_countries:
        countries = countries[:limit_countries]
        print(f"⚠️  Limitando a {limit_countries} países")
    
    total = len(countries)
    print(f"✅ {total} países carregados")
    
    # Criar diretório de saída
    os.makedirs(OUTPUT_DIR, exist_ok=True)
    
    print(f"\n📥 Iniciando extração de regulações...")
    print("=" * 80)
    
    all_regulations = []
    countries_with_regulations = 0
    total_datasets = 0
    
    start_time = time.time()
    
    for i, country in enumerate(countries, 1):
        country_code = country.get('code', '')
        country_name = country.get('name', '')
        
        # Barra de progresso
        progress = (i / total) * 100
        bar_length = 40
        filled = int(bar_length * i // total)
        bar = '█' * filled + '░' * (bar_length - filled)
        
        print(f"\r[{bar}] {progress:.1f}% | {i}/{total} | {country_name[:20]:20s}", end='', flush=True)
        
        # Buscar regulações
        regulations_raw = search_regulations_by_country(country_code, country_name)
        
        if regulations_raw:
            # Extrair informações
            regulations_data = [
                extract_dataset_info(ds, country_code, country_name)
                for ds in regulations_raw
            ]
            
            # Salvar CSV individual
            save_country_regulations_csv(country_code, country_name, regulations_data)
            
            all_regulations.extend(regulations_data)
            countries_with_regulations += 1
            total_datasets += len(regulations_data)
        
        time.sleep(0.3)  # Delay entre países
    
    print()  # Nova linha após barra
    print("=" * 80)
    
    elapsed_time = time.time() - start_time
    
    # Salvar CSV consolidado
    if all_regulations:
        consolidated_file = save_consolidated_csv(all_regulations)
    
    # Estatísticas finais
    print("\n" + "=" * 80)
    print("📊 ESTATÍSTICAS DA EXTRAÇÃO")
    print("=" * 80)
    print(f"✅ Países processados: {total}")
    print(f"📋 Países com regulações: {countries_with_regulations}")
    print(f"📦 Total de datasets encontrados: {total_datasets}")
    print(f"📊 Média de datasets por país: {total_datasets / max(countries_with_regulations, 1):.1f}")
    print(f"⏱️  Tempo total: {elapsed_time:.1f}s ({elapsed_time/60:.1f} min)")
    
    # Top 10 países com mais regulações
    print("\n🏆 TOP 10 PAÍSES COM MAIS REGULAÇÕES")
    print("-" * 80)
    
    country_counts = {}
    for reg in all_regulations:
        country = reg['country_name']
        country_counts[country] = country_counts.get(country, 0) + 1
    
    top_countries = sorted(country_counts.items(), key=lambda x: x[1], reverse=True)[:10]
    
    for i, (country, count) in enumerate(top_countries, 1):
        print(f"{i:2d}. {country:40s} {count:4d} datasets")
    
    print("\n" + "=" * 80)
    print("✅ EXTRAÇÃO CONCLUÍDA!")
    print("=" * 80)
    print(f"\n📂 Diretório de saída: {OUTPUT_DIR}")
    print(f"📄 Total de arquivos CSV: {countries_with_regulations + 1}")
    print("   - 1 arquivo consolidado (ALL_COUNTRIES_regulations_consolidated.csv)")
    print(f"   - {countries_with_regulations} arquivos por país")
    print()

if __name__ == "__main__":
    print()
    
    # Menu de opções
    print("=" * 80)
    print("OPÇÕES DE EXTRAÇÃO")
    print("=" * 80)
    print("1. Teste rápido (10 países)")
    print("2. Extração completa (254 países)")
    print("=" * 80)
    
    # Para demonstração, vamos fazer teste com 10 países
    # Para extração completa, mude para None
    
    print("\n⚙️  Executando: Teste rápido (10 países)")
    print("   Para extração completa, edite o script e mude limit_countries=None")
    print()
    
    extract_all_regulations(limit_countries=10)
