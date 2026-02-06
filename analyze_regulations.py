#!/usr/bin/env python3
"""
Análise Rápida das Regulações Extraídas
Gera estatísticas e visualizações dos dados
"""

import pandas as pd
import json
from datetime import datetime
from collections import Counter

# Configurações
CSV_FILE = "/Users/lucasbayout/Documents/untitled folder/regulations_by_country/ALL_COUNTRIES_regulations_consolidated.csv"
OUTPUT_DIR = "/Users/lucasbayout/Documents/untitled folder/analysis_results"

def load_data():
    """Carrega o CSV consolidado"""
    print("📂 Carregando dados...")
    df = pd.read_csv(CSV_FILE)
    print(f"✅ {len(df):,} regulações carregadas de {df['country_code'].nunique()} países")
    return df

def analyze_by_country(df):
    """Análise por país"""
    print("\n" + "=" * 80)
    print("📊 ANÁLISE POR PAÍS")
    print("=" * 80)
    
    country_counts = df['country_name'].value_counts()
    
    print(f"\n🏆 TOP 20 PAÍSES COM MAIS REGULAÇÕES")
    print("-" * 80)
    for i, (country, count) in enumerate(country_counts.head(20).items(), 1):
        print(f"{i:2d}. {country:40s} {count:5,} regulações")
    
    print(f"\n📉 BOTTOM 10 PAÍSES COM MENOS REGULAÇÕES")
    print("-" * 80)
    for i, (country, count) in enumerate(country_counts.tail(10).items(), 1):
        print(f"{i:2d}. {country:40s} {count:5,} regulações")
    
    # Estatísticas
    print(f"\n📈 ESTATÍSTICAS GERAIS")
    print("-" * 80)
    print(f"Total de regulações: {len(df):,}")
    print(f"Total de países: {df['country_code'].nunique()}")
    print(f"Média por país: {len(df) / df['country_code'].nunique():.1f}")
    print(f"Mediana por país: {country_counts.median():.0f}")
    print(f"País com mais regulações: {country_counts.index[0]} ({country_counts.iloc[0]:,})")
    print(f"País com menos regulações: {country_counts.index[-1]} ({country_counts.iloc[-1]:,})")
    
    return country_counts

def analyze_by_organization(df):
    """Análise por organização"""
    print("\n" + "=" * 80)
    print("🏢 ANÁLISE POR ORGANIZAÇÃO PUBLICADORA")
    print("=" * 80)
    
    org_counts = df['organization'].value_counts()
    
    print(f"\n🏆 TOP 20 ORGANIZAÇÕES")
    print("-" * 80)
    for i, (org, count) in enumerate(org_counts.head(20).items(), 1):
        org_name = org if len(org) <= 50 else org[:47] + "..."
        print(f"{i:2d}. {org_name:50s} {count:5,} datasets")
    
    return org_counts

def analyze_by_tags(df):
    """Análise por tags"""
    print("\n" + "=" * 80)
    print("🏷️  ANÁLISE POR TAGS")
    print("=" * 80)
    
    # Extrair todas as tags
    all_tags = []
    for tags_str in df['tags'].dropna():
        tags = [tag.strip() for tag in str(tags_str).split(',')]
        all_tags.extend(tags)
    
    tag_counts = Counter(all_tags)
    
    print(f"\n🏆 TOP 30 TAGS MAIS USADAS")
    print("-" * 80)
    for i, (tag, count) in enumerate(tag_counts.most_common(30), 1):
        print(f"{i:2d}. {tag:40s} {count:5,} vezes")
    
    return tag_counts

def analyze_by_time(df):
    """Análise temporal"""
    print("\n" + "=" * 80)
    print("📅 ANÁLISE TEMPORAL")
    print("=" * 80)
    
    # Converter datas
    df['created_date'] = pd.to_datetime(df['created'], errors='coerce')
    df['year'] = df['created_date'].dt.year
    
    yearly_counts = df['year'].value_counts().sort_index()
    
    print(f"\n📈 PUBLICAÇÕES POR ANO (Últimos 10 anos)")
    print("-" * 80)
    for year in sorted(yearly_counts.index)[-10:]:
        count = yearly_counts[year]
        bar = '█' * int(count / yearly_counts.max() * 40)
        print(f"{year}: {bar} {count:,}")
    
    return yearly_counts

def analyze_by_license(df):
    """Análise por tipo de licença"""
    print("\n" + "=" * 80)
    print("📜 ANÁLISE POR TIPO DE LICENÇA")
    print("=" * 80)
    
    license_counts = df['license'].value_counts()
    
    print(f"\n🏆 TOP 10 TIPOS DE LICENÇA")
    print("-" * 80)
    for i, (lic, count) in enumerate(license_counts.head(10).items(), 1):
        lic_name = lic if len(lic) <= 50 else lic[:47] + "..."
        print(f"{i:2d}. {lic_name:50s} {count:5,} datasets")
    
    return license_counts

def save_summary_json(df, country_counts, org_counts, tag_counts):
    """Salva resumo em JSON"""
    import os
    os.makedirs(OUTPUT_DIR, exist_ok=True)
    
    summary = {
        'metadata': {
            'generated_at': datetime.now().isoformat(),
            'total_regulations': len(df),
            'total_countries': df['country_code'].nunique(),
            'total_organizations': df['organization'].nunique(),
        },
        'top_countries': country_counts.head(20).to_dict(),
        'top_organizations': org_counts.head(20).to_dict(),
        'top_tags': dict(tag_counts.most_common(30)),
        'statistics': {
            'avg_per_country': len(df) / df['country_code'].nunique(),
            'median_per_country': float(country_counts.median()),
            'max_per_country': int(country_counts.max()),
            'min_per_country': int(country_counts.min()),
        }
    }
    
    output_file = f"{OUTPUT_DIR}/regulations_summary.json"
    with open(output_file, 'w', encoding='utf-8') as f:
        json.dump(summary, f, indent=2, ensure_ascii=False)
    
    print(f"\n💾 Resumo salvo em: {output_file}")

def save_top_countries_csv(country_counts):
    """Salva ranking de países em CSV"""
    import os
    os.makedirs(OUTPUT_DIR, exist_ok=True)
    
    output_file = f"{OUTPUT_DIR}/top_countries_ranking.csv"
    
    df_ranking = pd.DataFrame({
        'rank': range(1, len(country_counts) + 1),
        'country': country_counts.index,
        'num_regulations': country_counts.values
    })
    
    df_ranking.to_csv(output_file, index=False)
    print(f"💾 Ranking de países salvo em: {output_file}")

def search_by_keyword(df, keyword):
    """Busca por palavra-chave"""
    print(f"\n🔍 Buscando por: '{keyword}'")
    print("-" * 80)
    
    # Buscar no título e descrição
    mask = (
        df['title'].str.contains(keyword, case=False, na=False) |
        df['description'].str.contains(keyword, case=False, na=False)
    )
    
    results = df[mask]
    
    print(f"✅ Encontradas {len(results):,} regulações")
    
    if len(results) > 0:
        print(f"\nTop 5 países com '{keyword}':")
        print(results['country_name'].value_counts().head())
        
        print(f"\nExemplos:")
        for i, row in results.head(5).iterrows():
            print(f"\n{i+1}. {row['title']}")
            print(f"   País: {row['country_name']}")
            print(f"   URL: {row['url']}")
    
    return results

def main():
    print("\n" + "=" * 80)
    print("📊 ANÁLISE COMPLETA DAS REGULAÇÕES")
    print("=" * 80)
    print(f"Data: {datetime.now().strftime('%Y-%m-%d %H:%M:%S')}")
    
    # Carregar dados
    df = load_data()
    
    # Análises
    country_counts = analyze_by_country(df)
    org_counts = analyze_by_organization(df)
    tag_counts = analyze_by_tags(df)
    analyze_by_time(df)
    analyze_by_license(df)
    
    # Salvar resumos
    save_summary_json(df, country_counts, org_counts, tag_counts)
    save_top_countries_csv(country_counts)
    
    # Buscas de exemplo
    print("\n" + "=" * 80)
    print("🔍 EXEMPLOS DE BUSCAS")
    print("=" * 80)
    
    search_by_keyword(df, 'health')
    search_by_keyword(df, 'climate')
    search_by_keyword(df, 'education')
    
    print("\n" + "=" * 80)
    print("✅ ANÁLISE COMPLETA CONCLUÍDA!")
    print("=" * 80)
    print(f"\n📂 Resultados salvos em: {OUTPUT_DIR}")
    print()

if __name__ == "__main__":
    main()
