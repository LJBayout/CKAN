# 📋 Guia: Extração de Regulações por País

## ✅ Status da Extração

### Teste Concluído (10 países)
- ✅ 10 países processados
- ✅ 126 datasets de regulações encontrados
- ✅ 11 arquivos CSV gerados

### Top 3 Países (Teste)
1. **Afghanistan**: 20 regulações
2. **Angola**: 19 regulações
3. **Albania**: 16 regulações

---

## 📂 Arquivos Gerados

### Estrutura de Diretórios
```
regulations_by_country/
├── ALL_COUNTRIES_regulations_consolidated.csv  (todos os dados)
├── afg_Afghanistan_regulations.csv
├── ago_Angola_regulations.csv
├── alb_Albania_regulations.csv
└── ... (mais 251 países)
```

### Formato dos Dados (CSV)

Cada arquivo contém as seguintes colunas:

| Coluna | Descrição | Exemplo |
|--------|-----------|---------|
| `country_code` | Código do país | `bra` |
| `country_name` | Nome do país | `Brazil` |
| `dataset_id` | ID único do dataset | `8ec0c770-865d...` |
| `dataset_name` | Nome interno | `who-health-data` |
| `title` | Título do dataset | `WHO Health Regulations` |
| `description` | Descrição (500 caracteres) | `Dataset containing...` |
| `organization` | Organização publicadora | `World Health Organization` |
| `tags` | Tags separadas por vírgula | `health, regulation, policy` |
| `created` | Data de criação | `2024-01-15T10:30:00` |
| `modified` | Última modificação | `2024-06-20T14:45:00` |
| `url` | Link direto para o dataset | `https://data.humdata.org/dataset/...` |
| `num_resources` | Número de arquivos/recursos | `5` |
| `license` | Tipo de licença | `Creative Commons Attribution` |

---

## 🚀 Scripts Disponíveis

### 1. `extract_regulations.py` - Teste Rápido
**Uso**: Testar com 10 países
```bash
python3 extract_regulations.py
```

**Tempo**: ~1 minuto  
**Saída**: 11 arquivos CSV (10 países + 1 consolidado)

### 2. `extract_all_regulations.py` - Extração Completa
**Uso**: Extrair TODOS os 254 países
```bash
python3 extract_all_regulations.py
```

**Tempo estimado**: 15-20 minutos  
**Saída**: ~255 arquivos CSV (254 países + 1 consolidado)

---

## 📊 Palavras-Chave Usadas

O script busca datasets contendo estas palavras-chave:

```python
REGULATION_KEYWORDS = [
    'regulation',    # Regulação
    'law',          # Lei
    'legal',        # Legal
    'legislation',  # Legislação
    'policy',       # Política
    'act',          # Ato
    'decree',       # Decreto
    'statute',      # Estatuto
    'compliance',   # Conformidade
    'norm',         # Norma
    'rule',         # Regra
    'standard',     # Padrão
    'code',         # Código
    'directive'     # Diretiva
]
```

---

## 💡 Como Usar os Dados

### 1. Abrir em Excel/Google Sheets
```bash
# Arquivo consolidado (todos os países)
open regulations_by_country/ALL_COUNTRIES_regulations_consolidated.csv

# País específico (ex: Brasil)
open regulations_by_country/bra_Brazil_regulations.csv
```

### 2. Análise com Python/Pandas
```python
import pandas as pd

# Carregar dados consolidados
df = pd.read_csv('regulations_by_country/ALL_COUNTRIES_regulations_consolidated.csv')

# Top 10 países com mais regulações
print(df['country_name'].value_counts().head(10))

# Filtrar apenas um país
brazil = df[df['country_code'] == 'bra']
print(f"Brasil: {len(brazil)} regulações")

# Regulações por organização
print(df['organization'].value_counts().head(10))

# Regulações por ano
df['year'] = pd.to_datetime(df['created']).dt.year
print(df['year'].value_counts().sort_index())
```

### 3. Análise com SQL (DuckDB)
```bash
pip install duckdb
```

```python
import duckdb

# Conectar
con = duckdb.connect()

# Carregar CSV
df = con.execute("""
    SELECT * FROM read_csv_auto('regulations_by_country/ALL_COUNTRIES_regulations_consolidated.csv')
""").df()

# Análises
con.execute("""
    SELECT country_name, COUNT(*) as num_regulations
    FROM read_csv_auto('regulations_by_country/ALL_COUNTRIES_regulations_consolidated.csv')
    GROUP BY country_name
    ORDER BY num_regulations DESC
    LIMIT 10
""").df()
```

---

## 📈 Análises Possíveis

### 1. Ranking de Países
```python
import pandas as pd
import matplotlib.pyplot as plt

df = pd.read_csv('regulations_by_country/ALL_COUNTRIES_regulations_consolidated.csv')

# Top 20 países
top_countries = df['country_name'].value_counts().head(20)

plt.figure(figsize=(12, 6))
top_countries.plot(kind='barh')
plt.xlabel('Número de Regulações')
plt.title('Top 20 Países com Mais Regulações')
plt.tight_layout()
plt.savefig('top_countries.png')
```

### 2. Análise Temporal
```python
df['created'] = pd.to_datetime(df['created'])
df['year'] = df['created'].dt.year

yearly = df['year'].value_counts().sort_index()

plt.figure(figsize=(12, 6))
yearly.plot(kind='line', marker='o')
plt.xlabel('Ano')
plt.ylabel('Número de Regulações Publicadas')
plt.title('Publicações de Regulações ao Longo do Tempo')
plt.grid(True)
plt.savefig('timeline.png')
```

### 3. Análise de Organizações
```python
# Top organizações publicadoras
top_orgs = df['organization'].value_counts().head(15)

plt.figure(figsize=(12, 8))
top_orgs.plot(kind='barh')
plt.xlabel('Número de Datasets')
plt.title('Top 15 Organizações Publicadoras')
plt.tight_layout()
plt.savefig('top_organizations.png')
```

---

## 🔍 Buscar Regulações Específicas

### Buscar por Termo no Título
```python
import pandas as pd

df = pd.read_csv('regulations_by_country/ALL_COUNTRIES_regulations_consolidated.csv')

# Exemplo: buscar regulações sobre "health"
health_regs = df[df['title'].str.contains('health', case=False, na=False)]
print(f"Encontradas {len(health_regs)} regulações sobre saúde")

# Por país
health_brazil = health_regs[health_regs['country_code'] == 'bra']
print(f"\nBrasil: {len(health_brazil)} regulações de saúde")
```

### Buscar por Tags
```python
# Buscar por tag específica
climate_regs = df[df['tags'].str.contains('climate', case=False, na=False)]
print(f"Regulações sobre clima: {len(climate_regs)}")

# Múltiplas tags
env_regs = df[
    df['tags'].str.contains('environment|climate|pollution', case=False, na=False)
]
print(f"Regulações ambientais: {len(env_regs)}")
```

---

## 🌍 Exportar para Outros Formatos

### JSON
```python
import pandas as pd
import json

df = pd.read_csv('regulations_by_country/ALL_COUNTRIES_regulations_consolidated.csv')

# Agrupar por país
by_country = {}
for country in df['country_code'].unique():
    country_data = df[df['country_code'] == country]
    by_country[country] = country_data.to_dict('records')

with open('regulations_by_country.json', 'w', encoding='utf-8') as f:
    json.dump(by_country, f, indent=2, ensure_ascii=False)
```

### Excel com Múltiplas Abas
```python
import pandas as pd

df = pd.read_csv('regulations_by_country/ALL_COUNTRIES_regulations_consolidated.csv')

with pd.ExcelWriter('regulations_all_countries.xlsx', engine='openpyxl') as writer:
    # Aba consolidada
    df.to_excel(writer, sheet_name='All Countries', index=False)
    
    # Aba por país (primeiros 10)
    for country in df['country_code'].unique()[:10]:
        country_data = df[df['country_code'] == country]
        sheet_name = country[:31]  # Excel limita a 31 caracteres
        country_data.to_excel(writer, sheet_name=sheet_name, index=False)
```

---

## 📋 Comandos Úteis

### Contar Arquivos Gerados
```bash
ls regulations_by_country/*.csv | wc -l
```

### Ver Tamanho Total
```bash
du -sh regulations_by_country/
```

### Buscar País Específico
```bash
# Buscar arquivos do Brasil
ls regulations_by_country/*Brazil*

# Ver conteúdo
head -10 regulations_by_country/bra_Brazil_regulations.csv
```

### Combinar Todos em um Arquivo
```bash
# Já existe o consolidado, mas se quiser recriar:
head -1 regulations_by_country/afg_*.csv > all_combined.csv
tail -n +2 -q regulations_by_country/*_regulations.csv >> all_combined.csv
```

---

## ⚙️ Configurações Avançadas

### Modificar Palavras-Chave
Edite o arquivo `extract_all_regulations.py`:

```python
REGULATION_KEYWORDS = [
    'sua_palavra_aqui',
    'outra_palavra',
    # ...
]
```

### Mudar Diretório de Saída
```python
OUTPUT_DIR = "/seu/novo/diretorio"
```

### Ajustar Delay Entre Requisições
```python
time.sleep(0.5)  # Aumentar para 500ms
```

---

## 🎯 Próximos Passos

### 1. Executar Extração Completa
```bash
python3 extract_all_regulations.py
```
Aguarde 15-20 minutos para processar 254 países.

### 2. Analisar Dados
```bash
# Instalar pandas se necessário
pip3 install pandas matplotlib

# Criar análises
python3 -c "
import pandas as pd
df = pd.read_csv('regulations_by_country/ALL_COUNTRIES_regulations_consolidated.csv')
print(df['country_name'].value_counts().head(20))
"
```

### 3. Criar Dashboard
Use ferramentas como:
- **Tableau**: Importar CSV
- **Power BI**: Conectar ao CSV
- **Streamlit**: Dashboard interativo Python
- **Google Data Studio**: Visualização online

---

## ✅ Resumo

### Arquivos Disponíveis Agora
- ✅ `extract_regulations.py` - Teste rápido (10 países)
- ✅ `extract_all_regulations.py` - Extração completa (254 países)
- ✅ Diretório `regulations_by_country/` com 11 CSVs (teste)

### Para Extração Completa
```bash
python3 extract_all_regulations.py
```

### Resultado Final
- 📄 255 arquivos CSV
- 📊 Milhares de datasets de regulações
- 🌍 Cobertura global completa

**Boa análise!** 🚀
