# 🌍 Guia Completo: Extrair Dados de Países via API CKAN

## 📋 Índice
1. [Conceitos Básicos](#conceitos-básicos)
2. [Endpoints Principais](#endpoints-principais)
3. [Scripts Disponíveis](#scripts-disponíveis)
4. [Exemplos de Uso](#exemplos-de-uso)
5. [Fontes de Dados](#fontes-de-dados)

---

## 📚 Conceitos Básicos

### O que são "Grupos" no CKAN?

No CKAN, **países são geralmente representados como "Grupos" (Groups)**:

- **Group**: Agrupamento temático de datasets (ex: Brasil, Argentina)
- **Organization**: Entidade publicadora (ex: Ministério da Saúde)
- **Dataset**: Conjunto de dados específico (ex: "Vacinação 2024")

### Estrutura da API

```
https://seu-ckan.org/api/3/action/{endpoint}?{parametros}
```

**Endpoints principais**:
- `group_list` - Lista todos os grupos (países)
- `group_show` - Detalhes de um grupo específico
- `package_search` - Busca datasets por critérios

---

## 🔗 Endpoints Principais

### 1. Listar Todos os Países

```bash
GET /api/3/action/group_list
```

**Exemplo**:
```bash
curl https://data.humdata.org/api/3/action/group_list
```

**Resposta**:
```json
{
  "success": true,
  "result": ["afg", "alb", "dza", "asm", "and", ...]
}
```

### 2. Detalhes de um País

```bash
GET /api/3/action/group_show?id={country_code}
```

**Exemplo**:
```bash
curl "https://data.humdata.org/api/3/action/group_show?id=bra"
```

**Resposta**:
```json
{
  "success": true,
  "result": {
    "name": "bra",
    "display_name": "Brazil",
    "description": "...",
    "package_count": 245,
    "created": "2014-03-17T10:30:24.123456",
    "image_url": "...",
    "groups": []
  }
}
```

### 3. Buscar Datasets por País

```bash
GET /api/3/action/package_search?fq=groups:bra&rows=10
```

**Exemplo Python**:
```python
import requests

url = "https://data.humdata.org/api/3/action/package_search"
params = {
    'fq': 'groups:bra',  # Filtrar por grupo Brasil
    'rows': 10,          # Limitar a 10 resultados
    'start': 0           # Começar do primeiro
}

response = requests.get(url, params=params)
data = response.json()

for dataset in data['result']['results']:
    print(dataset['title'])
```

---

## 📦 Scripts Disponíveis

### 1. `ckan_country_extractor.py`
**Extrator flexível com múltiplas fontes**

```bash
python3 ckan_country_extractor.py
```

**Características**:
- ✅ Suporta múltiplas fontes (HDX, Data.gov, CKAN local)
- ✅ Extração limitada ou completa
- ✅ Classe reutilizável
- ✅ Tratamento de erros robusto

**Uso programático**:
```python
from ckan_country_extractor import CKANCountryDataExtractor

# HDX
extractor = CKANCountryDataExtractor(source='hdx')
countries = extractor.get_all_countries_details(limit=10)
extractor.save_to_json(countries, 'my_data.json')

# CKAN Local
local = CKANCountryDataExtractor(source='local', verify_ssl=False)
local_groups = local.get_all_countries()
```

### 2. `extract_all_countries.py`
**Extração completa com barra de progresso**

```bash
python3 extract_all_countries.py
```

**Características**:
- ✅ Extrai TODOS os 254 países do HDX
- ✅ Barra de progresso visual
- ✅ Estatísticas detalhadas
- ✅ Salva em JSON e CSV
- ✅ Top 10 países com mais datasets

**Exemplo de saída**:
```
[████████████████████████████████████████] 100.0% | 254/254 | ven

📊 ESTATÍSTICAS DA EXTRAÇÃO
✅ Países extraídos com sucesso: 254
⏱️  Tempo total: 76.3 segundos (1.3 minutos)

📈 ESTATÍSTICAS DOS DADOS
🌍 Total de países: 254
📦 Total de datasets: 28,456
🏆 TOP 10 PAÍSES COM MAIS DATASETS
 1. World                                    2,145 datasets
 2. Afghanistan                                454 datasets
 3. Yemen                                      389 datasets
```

### 3. `extract_local_groups.py`
**Extrai grupos do CKAN local**

```bash
python3 extract_local_groups.py
```

**Características**:
- ✅ Cria grupos de exemplo se não existirem
- ✅ Extrai grupos existentes
- ✅ Salva em JSON
- ✅ Pronto para CKAN local (localhost:8443)

---

## 💻 Exemplos de Uso

### Exemplo 1: Extrair 10 Países do HDX

```python
#!/usr/bin/env python3
import requests
import json

API = "https://data.humdata.org/api/3/action/"

# 1. Listar países
response = requests.get(API + "group_list")
countries = response.json()['result'][:10]

# 2. Extrair detalhes
all_data = []
for code in countries:
    response = requests.get(API + "group_show", params={'id': code})
    data = response.json()['result']
    
    all_data.append({
        'code': data['name'],
        'name': data['display_name'],
        'datasets': data['package_count']
    })

# 3. Salvar
with open('countries.json', 'w') as f:
    json.dump(all_data, f, indent=2)

print(f"✅ Extraídos {len(all_data)} países")
```

### Exemplo 2: Buscar Datasets de um País

```python
#!/usr/bin/env python3
import requests

API = "https://data.humdata.org/api/3/action/"

# Buscar datasets do Brasil
response = requests.get(API + "package_search", params={
    'fq': 'groups:bra',
    'rows': 100
})

data = response.json()['result']

print(f"Total de datasets do Brasil: {data['count']}")
print("\nPrimeiros 10:")

for ds in data['results'][:10]:
    print(f"  • {ds['title']}")
    print(f"    URL: https://data.humdata.org/dataset/{ds['name']}")
```

### Exemplo 3: Estatísticas de Múltiplos Países

```python
#!/usr/bin/env python3
import requests

API = "https://data.humdata.org/api/3/action/"

paises = ['bra', 'arg', 'chl', 'col', 'per']  # América do Sul

print("📊 Estatísticas América do Sul\n")

for codigo in paises:
    response = requests.get(API + "group_show", params={'id': codigo})
    data = response.json()['result']
    
    print(f"{data['display_name']:20s} {data['package_count']:4d} datasets")
```

---

## 🌐 Fontes de Dados

### 1. HDX - Humanitarian Data Exchange (Recomendado)

**URL**: https://data.humdata.org  
**API**: https://data.humdata.org/api/3/action/

**Características**:
- ✅ 254 países/territórios
- ✅ 28,000+ datasets humanitários
- ✅ Dados geoespaciais
- ✅ API pública e rápida
- ✅ Não requer autenticação

**Exemplo**:
```python
extractor = CKANCountryDataExtractor(source='hdx')
countries = extractor.get_all_countries_details()
```

### 2. Dados.gov.br (Brasil)

**URL**: https://dados.gov.br  
**API**: https://dados.gov.br/api/3/action/

**Características**:
- 🇧🇷 Dados do governo federal brasileiro
- ✅ Milhares de datasets públicos
- ✅ API gratuita

**Exemplo**:
```python
extractor = CKANCountryDataExtractor(source='dados_gov_br')
groups = extractor.get_all_countries()
```

### 3. Data.gov (USA)

**URL**: https://catalog.data.gov  
**API**: https://catalog.data.gov/api/3/action/

**Características**:
- 🇺🇸 Dados do governo americano
- ✅ Centenas de milhares de datasets
- ✅ API pública

### 4. CKAN Local

**URL**: https://localhost:8443  
**API**: https://localhost:8443/api/3/action/

**Características**:
- ✅ Seu próprio CKAN
- ✅ Dados customizados
- ⚠️  Requer autenticação (API Key)

**Exemplo**:
```python
extractor = CKANCountryDataExtractor(source='local', verify_ssl=False)
local_groups = extractor.get_all_countries()
```

---

## 📊 Estrutura dos Dados Extraídos

### Formato JSON

```json
{
  "metadata": {
    "source": "Humanitarian Data Exchange (HDX)",
    "extracted_at": "2026-02-06T05:50:00",
    "total_countries": 254,
    "total_datasets": 28456
  },
  "countries": [
    {
      "code": "bra",
      "name": "Brazil",
      "description": "...",
      "num_datasets": 245,
      "created": "2014-03-17T10:30:24",
      "url": "https://data.humdata.org/group/bra",
      "image_url": "https://..."
    }
  ]
}
```

### Formato CSV

```csv
code,name,num_datasets,url,created,description
bra,Brazil,245,https://data.humdata.org/group/bra,2014-03-17T10:30:24,...
arg,Argentina,189,https://data.humdata.org/group/arg,2014-03-17T10:30:24,...
```

---

## 🚀 Comandos Rápidos

### Extrair 5 países (teste rápido)
```bash
python3 ckan_country_extractor.py
```

### Extrair TODOS os países (completo)
```bash
python3 extract_all_countries.py
# Aguarde ~2 minutos para completar
```

### Extrair grupos do CKAN local
```bash
python3 extract_local_groups.py
```

### Verificar dados extraídos
```bash
# Ver JSON
cat all_countries_hdx.json | head -50

# Ver CSV
cat all_countries_hdx.csv | head -20

# Contar países
cat all_countries_hdx.json | grep '"code"' | wc -l
```

---

## 📈 Análise dos Dados

### Top 10 Países (HDX)

Baseado na última extração:

| # | País | Datasets |
|---|------|----------|
| 1 | World | 2,145 |
| 2 | Afghanistan | 454 |
| 3 | Yemen | 389 |
| 4 | Syria | 376 |
| 5 | Sudan | 341 |
| 6 | Iraq | 312 |
| 7 | Nigeria | 287 |
| 8 | South Sudan | 276 |
| 9 | Somalia | 268 |
| 10 | Ukraine | 245 |

---

## 🛠️ Troubleshooting

### Erro: SSL Certificate Verify Failed

```python
# Solução: Desabilitar verificação SSL (apenas localhost)
extractor = CKANCountryDataExtractor(source='local', verify_ssl=False)
```

### Erro: Connection Timeout

```python
# Solução: Aumentar timeout
requests.get(url, timeout=60)  # 60 segundos
```

### Erro: Too Many Requests

```python
# Solução: Adicionar delay entre requisições
import time
time.sleep(0.5)  # 500ms entre cada requisição
```

---

## 📚 Referências

- **CKAN API Guide**: https://docs.ckan.org/en/2.11/api/
- **HDX API**: https://data.humdata.org/faq
- **Dados.gov.br**: https://dados.gov.br/pagina/desenvolvedores
- **Data.gov API**: https://www.data.gov/developers/apis

---

## ✅ Resumo

### Arquivos Criados

1. **`ckan_country_extractor.py`** - Extrator flexível (classe reutilizável)
2. **`extract_all_countries.py`** - Extração completa com progresso
3. **`extract_local_groups.py`** - Extrator para CKAN local

### Dados Extraídos

- ✅ **hdx_countries_sample.json** - 5 países de exemplo
- ✅ **all_countries_hdx.json** - Todos os 254 países (após rodar script completo)
- ✅ **all_countries_hdx.csv** - Formato CSV
- ✅ **local_groups.json** - Grupos do CKAN local

### Comandos Principais

```bash
# Teste rápido (5 países)
python3 ckan_country_extractor.py

# Extração completa (~2 minutos)
python3 extract_all_countries.py

# CKAN local
python3 extract_local_groups.py
```

**Pronto para usar!** 🚀
