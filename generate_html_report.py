#!/usr/bin/env python3
"""
Gerador de Relatório HTML Interativo
"""

import pandas as pd
import json
from datetime import datetime

CSV_FILE = "/Users/lucasbayout/Documents/untitled folder/regulations_by_country/ALL_COUNTRIES_regulations_consolidated.csv"
OUTPUT_FILE = "/Users/lucasbayout/Documents/untitled folder/analysis_results/relatorio_completo.html"
CHARTS_DIR = "/Users/lucasbayout/Documents/untitled folder/analysis_results/charts"

def load_data():
    df = pd.read_csv(CSV_FILE)
    return df

def generate_html_report(df):
    
    country_counts = df['country_name'].value_counts()
    org_counts = df['organization'].value_counts()
    
    html = f"""
<!DOCTYPE html>
<html lang="pt-BR">
<head>
    <meta charset="UTF-8">
    <meta name="viewport" content="width=device-width, initial-scale=1.0">
    <title>Relatório: Regulações por País</title>
    <style>
        * {{
            margin: 0;
            padding: 0;
            box-sizing: border-box;
        }}
        
        body {{
            font-family: 'Segoe UI', Tahoma, Geneva, Verdana, sans-serif;
            line-height: 1.6;
            color: #333;
            background: linear-gradient(135deg, #667eea 0%, #764ba2 100%);
            padding: 20px;
        }}
        
        .container {{
            max-width: 1200px;
            margin: 0 auto;
            background: white;
            border-radius: 20px;
            box-shadow: 0 20px 60px rgba(0,0,0,0.3);
            overflow: hidden;
        }}
        
        header {{
            background: linear-gradient(135deg, #667eea 0%, #764ba2 100%);
            color: white;
            padding: 40px;
            text-align: center;
        }}
        
        header h1 {{
            font-size: 2.5em;
            margin-bottom: 10px;
        }}
        
        header p {{
            font-size: 1.1em;
            opacity: 0.9;
        }}
        
        .stats-grid {{
            display: grid;
            grid-template-columns: repeat(auto-fit, minmax(250px, 1fr));
            gap: 20px;
            padding: 40px;
            background: #f8f9fa;
        }}
        
        .stat-card {{
            background: white;
            padding: 30px;
            border-radius: 15px;
            box-shadow: 0 4px 6px rgba(0,0,0,0.1);
            text-align: center;
            transition: transform 0.3s ease;
        }}
        
        .stat-card:hover {{
            transform: translateY(-5px);
            box-shadow: 0 8px 15px rgba(0,0,0,0.2);
        }}
        
        .stat-number {{
            font-size: 3em;
            font-weight: bold;
            color: #667eea;
            margin: 10px 0;
        }}
        
        .stat-label {{
            font-size: 1.1em;
            color: #666;
            text-transform: uppercase;
            letter-spacing: 1px;
        }}
        
        .content {{
            padding: 40px;
        }}
        
        section {{
            margin-bottom: 50px;
        }}
        
        h2 {{
            font-size: 2em;
            color: #667eea;
            margin-bottom: 20px;
            padding-bottom: 10px;
            border-bottom: 3px solid #667eea;
        }}
        
        table {{
            width: 100%;
            border-collapse: collapse;
            margin-top: 20px;
            box-shadow: 0 2px 8px rgba(0,0,0,0.1);
        }}
        
        th {{
            background: linear-gradient(135deg, #667eea 0%, #764ba2 100%);
            color: white;
            padding: 15px;
            text-align: left;
            font-weight: 600;
        }}
        
        td {{
            padding: 12px 15px;
            border-bottom: 1px solid #ddd;
        }}
        
        tr:hover {{
            background: #f5f5f5;
        }}
        
        .chart {{
            margin: 30px 0;
            text-align: center;
        }}
        
        .chart img {{
            max-width: 100%;
            height: auto;
            border-radius: 10px;
            box-shadow: 0 4px 15px rgba(0,0,0,0.1);
        }}
        
        .highlight {{
            background: #fff3cd;
            padding: 20px;
            border-left: 4px solid #ffc107;
            margin: 20px 0;
            border-radius: 5px;
        }}
        
        footer {{
            background: #2c3e50;
            color: white;
            text-align: center;
            padding: 20px;
        }}
        
        .badge {{
            display: inline-block;
            padding: 5px 10px;
            border-radius: 20px;
            font-size: 0.9em;
            font-weight: bold;
            margin: 2px;
        }}
        
        .badge-success {{
            background: #28a745;
            color: white;
        }}
        
        .badge-info {{
            background: #17a2b8;
            color: white;
        }}
        
        .badge-warning {{
            background: #ffc107;
            color: #333;
        }}
    </style>
</head>
<body>
    <div class="container">
        <header>
            <h1>📋 Relatório Completo</h1>
            <h2>Regulações por País - Análise Global</h2>
            <p>Gerado em: {datetime.now().strftime('%d/%m/%Y às %H:%M:%S')}</p>
        </header>
        
        <div class="stats-grid">
            <div class="stat-card">
                <div class="stat-label">Total de Regulações</div>
                <div class="stat-number">{len(df):,}</div>
                <span class="badge badge-success">16 mil+</span>
            </div>
            
            <div class="stat-card">
                <div class="stat-label">Países Cobertos</div>
                <div class="stat-number">{df['country_code'].nunique()}</div>
                <span class="badge badge-info">252 países</span>
            </div>
            
            <div class="stat-card">
                <div class="stat-label">Organizações</div>
                <div class="stat-number">{df['organization'].nunique()}</div>
                <span class="badge badge-warning">Diversas</span>
            </div>
            
            <div class="stat-card">
                <div class="stat-label">Média por País</div>
                <div class="stat-number">{len(df) / df['country_code'].nunique():.0f}</div>
                <span class="badge badge-info">64 regulações</span>
            </div>
        </div>
        
        <div class="content">
            <section>
                <h2>🏆 Top 20 Países</h2>
                <div class="chart">
                    <img src="charts/top_20_countries.png" alt="Top 20 Países">
                </div>
                
                <table>
                    <thead>
                        <tr>
                            <th>#</th>
                            <th>País</th>
                            <th>Código</th>
                            <th>Nº de Regulações</th>
                        </tr>
                    </thead>
                    <tbody>
"""
    
    # Top 20 países
    for i, (country, count) in enumerate(country_counts.head(20).items(), 1):
        code = df[df['country_name'] == country]['country_code'].iloc[0]
        html += f"""
                        <tr>
                            <td><strong>{i}</strong></td>
                            <td>{country}</td>
                            <td>{code.upper()}</td>
                            <td><strong>{count:,}</strong></td>
                        </tr>
"""
    
    html += """
                    </tbody>
                </table>
            </section>
            
            <section>
                <h2>📅 Linha do Tempo</h2>
                <div class="chart">
                    <img src="charts/timeline_publications.png" alt="Linha do Tempo">
                </div>
                <div class="highlight">
                    <strong>💡 Insight:</strong> O ano de 2019 apresentou o maior número de publicações de regulações, 
                    com 3.886 datasets. Observa-se um crescimento significativo também em 2024 e 2025.
                </div>
            </section>
            
            <section>
                <h2>🏢 Top Organizações</h2>
                <div class="chart">
                    <img src="charts/top_15_organizations.png" alt="Top Organizações">
                </div>
                
                <table>
                    <thead>
                        <tr>
                            <th>#</th>
                            <th>Organização</th>
                            <th>Nº de Datasets</th>
                        </tr>
                    </thead>
                    <tbody>
"""
    
    # Top 15 organizações
    for i, (org, count) in enumerate(org_counts.head(15).items(), 1):
        org_name = org[:60] + '...' if len(org) > 60 else org
        html += f"""
                        <tr>
                            <td><strong>{i}</strong></td>
                            <td>{org_name}</td>
                            <td><strong>{count:,}</strong></td>
                        </tr>
"""
    
    html += """
                    </tbody>
                </table>
            </section>
            
            <section>
                <h2>🏷️ Tags Mais Usadas</h2>
                <div class="chart">
                    <img src="charts/top_20_tags.png" alt="Top Tags">
                </div>
            </section>
            
            <section>
                <h2>📜 Distribuição de Licenças</h2>
                <div class="chart">
                    <img src="charts/license_distribution.png" alt="Licenças">
                </div>
            </section>
            
            <section>
                <h2>🌍 Comparação Regional</h2>
                <div class="chart">
                    <img src="charts/regional_comparison.png" alt="Comparação Regional">
                </div>
            </section>
            
            <section>
                <h2>📊 Insights Principais</h2>
                <div class="highlight">
                    <h3>🔍 Destaques da Análise:</h3>
                    <ul style="margin-top: 15px; line-height: 2;">
                        <li><strong>Países em Crise:</strong> Somália, Sudão do Sul e Bangladesh lideram com mais regulações, 
                        refletindo contextos humanitários complexos.</li>
                        
                        <li><strong>Organizações Globais:</strong> World Bank Group é a maior publicadora com 2.374 datasets, 
                        seguida por WorldPop e UNOSAT.</li>
                        
                        <li><strong>Temas Principais:</strong> HXL, indicators e geodata são as tags mais frequentes, 
                        indicando foco em dados estruturados e geoespaciais.</li>
                        
                        <li><strong>Saúde em Destaque:</strong> 2.397 regulações relacionadas a saúde foram identificadas, 
                        refletindo a importância do tema globalmente.</li>
                        
                        <li><strong>Licenciamento Aberto:</strong> Creative Commons Attribution é a licença mais utilizada 
                        (35% dos datasets), promovendo acesso livre aos dados.</li>
                    </ul>
                </div>
            </section>
        </div>
        
        <footer>
            <p><strong>Dados extraídos de:</strong> Humanitarian Data Exchange (HDX)</p>
            <p><strong>API:</strong> https://data.humdata.org/api/3/action/</p>
            <p><strong>Total de arquivos CSV gerados:</strong> 253 (252 países + 1 consolidado)</p>
            <p style="margin-top: 15px; opacity: 0.8;">
                📄 Relatório gerado automaticamente | 🐍 Python + Pandas + Matplotlib
            </p>
        </footer>
    </div>
</body>
</html>
"""
    
    return html

def main():
    print("\n📊 Gerando relatório HTML...")
    
    df = load_data()
    html = generate_html_report(df)
    
    with open(OUTPUT_FILE, 'w', encoding='utf-8') as f:
        f.write(html)
    
    print(f"✅ Relatório salvo em: {OUTPUT_FILE}")
    print("\n💡 Abra o arquivo no navegador para visualizar!")
    print()

if __name__ == "__main__":
    main()
