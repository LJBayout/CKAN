#!/usr/bin/env python3
"""
Gerador de Visualizações das Regulações
Cria gráficos e mapas dos dados extraídos
"""

import pandas as pd
import matplotlib.pyplot as plt
import seaborn as sns
from datetime import datetime
import os

# Configurações
CSV_FILE = "/Users/lucasbayout/Documents/untitled folder/regulations_by_country/ALL_COUNTRIES_regulations_consolidated.csv"
OUTPUT_DIR = "/Users/lucasbayout/Documents/untitled folder/analysis_results/charts"

# Estilo
plt.style.use('seaborn-v0_8-darkgrid')
sns.set_palette("husl")

def load_data():
    """Carrega dados"""
    print("📂 Carregando dados...")
    df = pd.read_csv(CSV_FILE)
    print(f"✅ {len(df):,} regulações carregadas")
    return df

def create_top_countries_chart(df):
    """Gráfico: Top 20 países"""
    print("📊 Criando gráfico de top países...")
    
    country_counts = df['country_name'].value_counts().head(20)
    
    fig, ax = plt.subplots(figsize=(14, 10))
    country_counts.plot(kind='barh', ax=ax, color='steelblue')
    
    ax.set_xlabel('Número de Regulações', fontsize=12)
    ax.set_ylabel('País', fontsize=12)
    ax.set_title('Top 20 Países com Mais Regulações', fontsize=16, fontweight='bold')
    ax.grid(axis='x', alpha=0.3)
    
    # Adicionar valores nas barras
    for i, v in enumerate(country_counts.values):
        ax.text(v + 3, i, str(v), va='center', fontsize=10)
    
    plt.tight_layout()
    
    filename = f"{OUTPUT_DIR}/top_20_countries.png"
    plt.savefig(filename, dpi=300, bbox_inches='tight')
    print(f"   ✅ Salvo: {filename}")
    plt.close()

def create_timeline_chart(df):
    """Gráfico: Linha do tempo"""
    print("📊 Criando gráfico temporal...")
    
    df['created_date'] = pd.to_datetime(df['created'], errors='coerce')
    df['year'] = df['created_date'].dt.year
    
    yearly_counts = df['year'].value_counts().sort_index()
    
    # Filtrar anos válidos (2010-2026)
    yearly_counts = yearly_counts[(yearly_counts.index >= 2010) & (yearly_counts.index <= 2026)]
    
    fig, ax = plt.subplots(figsize=(14, 6))
    ax.plot(yearly_counts.index, yearly_counts.values, marker='o', linewidth=2, markersize=8, color='coral')
    ax.fill_between(yearly_counts.index, yearly_counts.values, alpha=0.3, color='coral')
    
    ax.set_xlabel('Ano', fontsize=12)
    ax.set_ylabel('Número de Regulações Publicadas', fontsize=12)
    ax.set_title('Publicações de Regulações ao Longo do Tempo (2010-2026)', fontsize=16, fontweight='bold')
    ax.grid(True, alpha=0.3)
    
    # Destacar pico
    max_year = yearly_counts.idxmax()
    max_value = yearly_counts.max()
    ax.annotate(f'Pico: {max_value}\nem {max_year}',
                xy=(max_year, max_value),
                xytext=(max_year-2, max_value+200),
                arrowprops=dict(arrowstyle='->', color='red', lw=2),
                fontsize=11, color='red', fontweight='bold')
    
    plt.tight_layout()
    
    filename = f"{OUTPUT_DIR}/timeline_publications.png"
    plt.savefig(filename, dpi=300, bbox_inches='tight')
    print(f"   ✅ Salvo: {filename}")
    plt.close()

def create_top_organizations_chart(df):
    """Gráfico: Top organizações"""
    print("📊 Criando gráfico de organizações...")
    
    org_counts = df['organization'].value_counts().head(15)
    
    # Truncar nomes longos
    org_counts.index = [name[:40] + '...' if len(name) > 40 else name for name in org_counts.index]
    
    fig, ax = plt.subplots(figsize=(14, 8))
    org_counts.plot(kind='barh', ax=ax, color='mediumseagreen')
    
    ax.set_xlabel('Número de Datasets', fontsize=12)
    ax.set_ylabel('Organização', fontsize=12)
    ax.set_title('Top 15 Organizações Publicadoras', fontsize=16, fontweight='bold')
    ax.grid(axis='x', alpha=0.3)
    
    # Valores nas barras
    for i, v in enumerate(org_counts.values):
        ax.text(v + 30, i, str(v), va='center', fontsize=10)
    
    plt.tight_layout()
    
    filename = f"{OUTPUT_DIR}/top_15_organizations.png"
    plt.savefig(filename, dpi=300, bbox_inches='tight')
    print(f"   ✅ Salvo: {filename}")
    plt.close()

def create_top_tags_chart(df):
    """Gráfico: Top tags"""
    print("📊 Criando gráfico de tags...")
    
    # Extrair tags
    all_tags = []
    for tags_str in df['tags'].dropna():
        tags = [tag.strip() for tag in str(tags_str).split(',')]
        all_tags.extend(tags)
    
    from collections import Counter
    tag_counts = Counter(all_tags).most_common(20)
    
    tags, counts = zip(*tag_counts)
    
    fig, ax = plt.subplots(figsize=(14, 8))
    ax.barh(range(len(tags)), counts, color='mediumpurple')
    ax.set_yticks(range(len(tags)))
    ax.set_yticklabels(tags, fontsize=10)
    
    ax.set_xlabel('Frequência', fontsize=12)
    ax.set_ylabel('Tag', fontsize=12)
    ax.set_title('Top 20 Tags Mais Utilizadas', fontsize=16, fontweight='bold')
    ax.grid(axis='x', alpha=0.3)
    
    # Valores
    for i, v in enumerate(counts):
        ax.text(v + 50, i, str(v), va='center', fontsize=9)
    
    plt.tight_layout()
    
    filename = f"{OUTPUT_DIR}/top_20_tags.png"
    plt.savefig(filename, dpi=300, bbox_inches='tight')
    print(f"   ✅ Salvo: {filename}")
    plt.close()

def create_license_pie_chart(df):
    """Gráfico: Distribuição de licenças"""
    print("📊 Criando gráfico de licenças...")
    
    license_counts = df['license'].value_counts().head(6)
    other_count = df['license'].value_counts()[6:].sum()
    
    # Adicionar "Outros"
    license_counts['Outros'] = other_count
    
    # Truncar nomes
    license_counts.index = [name[:30] + '...' if len(name) > 30 else name for name in license_counts.index]
    
    fig, ax = plt.subplots(figsize=(12, 8))
    
    colors = plt.cm.Set3(range(len(license_counts)))
    wedges, texts, autotexts = ax.pie(license_counts.values, 
                                       labels=license_counts.index,
                                       autopct='%1.1f%%',
                                       colors=colors,
                                       startangle=90)
    
    # Melhorar legibilidade
    for autotext in autotexts:
        autotext.set_color('white')
        autotext.set_fontweight('bold')
        autotext.set_fontsize(10)
    
    ax.set_title('Distribuição por Tipo de Licença', fontsize=16, fontweight='bold', pad=20)
    
    plt.tight_layout()
    
    filename = f"{OUTPUT_DIR}/license_distribution.png"
    plt.savefig(filename, dpi=300, bbox_inches='tight')
    print(f"   ✅ Salvo: {filename}")
    plt.close()

def create_regional_comparison(df):
    """Gráfico: Comparação regional"""
    print("📊 Criando comparação regional...")
    
    # Definir regiões (simplificado)
    regions = {
        'África': ['Somalia', 'South Sudan', 'Sudan', 'Ethiopia', 'Nigeria', 'Kenya', 
                   'Democratic Republic of the Congo', 'Chad', 'Niger', 'Mozambique'],
        'Ásia': ['Bangladesh', 'Myanmar', 'Philippines', 'Afghanistan', 'Pakistan', 'Viet Nam'],
        'América': ['Haiti', 'Colombia'],
        'Oriente Médio': ['Syrian Arab Republic'],
        'Global': ['World']
    }
    
    region_counts = {}
    for region, countries in regions.items():
        count = df[df['country_name'].isin(countries)]['country_name'].count()
        region_counts[region] = count
    
    fig, ax = plt.subplots(figsize=(10, 6))
    
    regions_list = list(region_counts.keys())
    counts_list = list(region_counts.values())
    
    bars = ax.bar(regions_list, counts_list, color=['#FF6B6B', '#4ECDC4', '#45B7D1', '#FFA07A', '#98D8C8'])
    
    ax.set_xlabel('Região', fontsize=12)
    ax.set_ylabel('Número de Regulações', fontsize=12)
    ax.set_title('Comparação por Região (Top Países)', fontsize=16, fontweight='bold')
    ax.grid(axis='y', alpha=0.3)
    
    # Valores nas barras
    for bar in bars:
        height = bar.get_height()
        ax.text(bar.get_x() + bar.get_width()/2., height,
                f'{int(height):,}',
                ha='center', va='bottom', fontsize=11, fontweight='bold')
    
    plt.tight_layout()
    
    filename = f"{OUTPUT_DIR}/regional_comparison.png"
    plt.savefig(filename, dpi=300, bbox_inches='tight')
    print(f"   ✅ Salvo: {filename}")
    plt.close()

def main():
    print("\n" + "=" * 80)
    print("📊 GERADOR DE VISUALIZAÇÕES")
    print("=" * 80)
    print(f"Data: {datetime.now().strftime('%Y-%m-%d %H:%M:%S')}")
    print()
    
    # Criar diretório
    os.makedirs(OUTPUT_DIR, exist_ok=True)
    
    # Carregar dados
    df = load_data()
    
    # Gerar gráficos
    print("\n📈 Gerando gráficos...")
    print("-" * 80)
    
    create_top_countries_chart(df)
    create_timeline_chart(df)
    create_top_organizations_chart(df)
    create_top_tags_chart(df)
    create_license_pie_chart(df)
    create_regional_comparison(df)
    
    print()
    print("=" * 80)
    print("✅ VISUALIZAÇÕES CRIADAS COM SUCESSO!")
    print("=" * 80)
    print(f"\n📂 Gráficos salvos em: {OUTPUT_DIR}")
    print("\n📊 Gráficos gerados:")
    print("   1. top_20_countries.png")
    print("   2. timeline_publications.png")
    print("   3. top_15_organizations.png")
    print("   4. top_20_tags.png")
    print("   5. license_distribution.png")
    print("   6. regional_comparison.png")
    print()

if __name__ == "__main__":
    main()
