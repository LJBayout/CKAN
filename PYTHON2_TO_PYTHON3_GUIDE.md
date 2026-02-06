# 🔄 Modernização do Código CKAN: Python 2 → Python 3

## 📋 Resumo

Seu código original foi escrito para Python 2 (já obsoleto desde 2020). Aqui está a versão modernizada para Python 3 com a biblioteca `requests`.

---

## 🔴 Código Original (Python 2)

```python
#!/usr/bin/env python
import urllib2
import urllib
import json
import pprint

# Dataset dict
dataset_dict = {
    'name': 'my_dataset_name',
    'notes': 'A long description of my dataset',
    'owner_org': 'org_id_or_name'
}

# Convert to string and quote
data_string = urllib.quote(json.dumps(dataset_dict))

# Create request
request = urllib2.Request(
    'http://www.my_ckan_site.com/api/action/package_create')

# Add authorization header
request.add_header('Authorization', '***')

# Make HTTP request
response = urllib2.urlopen(request, data_string)
assert response.code == 200

# Parse response
response_dict = json.loads(response.read())
assert response_dict['success'] is True

created_package = response_dict['result']
pprint.pprint(created_package)
```

---

## 🟢 Código Modernizado (Python 3)

```python
#!/usr/bin/env python3
import requests
import json
import pprint

# Dataset dict
dataset_dict = {
    'name': 'my_dataset_name',
    'notes': 'A long description of my dataset',
    'owner_org': 'org_id_or_name'
}

# URL and headers
url = 'http://www.my_ckan_site.com/api/action/package_create'
headers = {'Authorization': '***'}

# Make HTTP request (muito mais simples!)
response = requests.post(url, json=dataset_dict, headers=headers)
assert response.status_code == 200

# Parse response (automático!)
response_dict = response.json()
assert response_dict['success'] is True

created_package = response_dict['result']
pprint.pprint(created_package)
```

---

## 🔍 Comparação Linha por Linha

| Tarefa | Python 2 (antigo) | Python 3 (moderno) |
|--------|-------------------|-------------------|
| **Importar biblioteca HTTP** | `import urllib2` | `import requests` |
| **Converter dados para JSON** | `urllib.quote(json.dumps(dict))` | Automático com `json=dict` |
| **Criar requisição** | `urllib2.Request(url)` | `requests.post(url, ...)` |
| **Adicionar headers** | `request.add_header('Key', 'value')` | `headers={'Key': 'value'}` |
| **Fazer POST request** | `urllib2.urlopen(request, data)` | `requests.post(url, json=data, headers=headers)` |
| **Obter código de status** | `response.code` | `response.status_code` |
| **Parsear JSON** | `json.loads(response.read())` | `response.json()` |
| **Total de linhas** | ~30 linhas | ~15 linhas |

---

## ⚡ Principais Vantagens do Requests

### 1. **Mais Simples**
```python
# Python 2 (complicado)
data_string = urllib.quote(json.dumps(dataset_dict))
request = urllib2.Request(url)
request.add_header('Authorization', key)
response = urllib2.urlopen(request, data_string)

# Python 3 (simples)
response = requests.post(url, json=dataset_dict, headers={'Authorization': key})
```

### 2. **JSON Automático**
```python
# Python 2
response_dict = json.loads(response.read())

# Python 3
response_dict = response.json()  # Automático!
```

### 3. **Tratamento de Erros Melhor**
```python
# Python 3
try:
    response = requests.post(url, json=data)
    response.raise_for_status()  # Levanta exceção se status >= 400
except requests.exceptions.HTTPError as e:
    print(f"Erro HTTP: {e}")
except requests.exceptions.ConnectionError:
    print("Erro de conexão")
```

### 4. **HTTPS/SSL Mais Fácil**
```python
# Python 3
response = requests.post(url, json=data, verify=False)  # Desabilita verificação SSL
```

---

## 📦 Scripts Disponíveis

Foram criados 3 scripts para você:

### 1. `create_dataset_simple.py`
- Versão modernizada **exata** do seu código original
- Usa `requests` em vez de `urllib2`
- Comentários explicando as mudanças

### 2. `create_dataset.py`
- Versão **completa e profissional**
- Cria organização + dataset + recursos
- Tratamento de erros robusto
- Mensagens de status coloridas

### 3. `test_ckan_api.py`
- Testa todas as funcionalidades da API
- Lista, busca, cria datasets
- Útil para validar instalação

---

## 🚀 Como Usar

### Instalar dependência (apenas uma vez)
```bash
pip3 install requests
```

### Executar script simples
```bash
python3 create_dataset_simple.py
```

### Executar script completo
```bash
python3 create_dataset.py
```

---

## 🔧 Personalizar para Suas Necessidades

### Alterar URL e API Key
```python
# No topo do arquivo
CKAN_SITE_URL = 'https://seu-site.com'
API_KEY = 'sua-api-key-aqui'
```

### Alterar dados do dataset
```python
dataset_dict = {
    'name': 'meu-dataset-2024',           # Obrigatório: slug (URL-friendly)
    'title': 'Meu Dataset 2024',          # Obrigatório: título legível
    'notes': 'Descrição detalhada...',    # Recomendado: descrição
    'owner_org': 'minha-organizacao',     # Obrigatório: organização
    'tags': [                              # Opcional: tags para busca
        {'name': 'tag1'},
        {'name': 'tag2'}
    ],
    'extras': [                            # Opcional: metadados extras
        {'key': 'Fonte', 'value': 'Governo'},
        {'key': 'Ano', 'value': '2024'}
    ]
}
```

---

## 📊 Exemplo Completo de Uso

```python
#!/usr/bin/env python3
import requests

# Configuração
CKAN_URL = 'https://localhost:8443'
API_KEY = 'sua-api-key'

# 1. Criar organização
org_data = {
    'name': 'secretaria-saude',
    'title': 'Secretaria de Saúde'
}
response = requests.post(
    f'{CKAN_URL}/api/3/action/organization_create',
    json=org_data,
    headers={'Authorization': API_KEY},
    verify=False
)
org_id = response.json()['result']['id']

# 2. Criar dataset
dataset_data = {
    'name': 'vacinacao-2024',
    'title': 'Dados de Vacinação 2024',
    'notes': 'Dados sobre campanhas de vacinação',
    'owner_org': org_id,
    'tags': [{'name': 'saude'}, {'name': 'vacinacao'}]
}
response = requests.post(
    f'{CKAN_URL}/api/3/action/package_create',
    json=dataset_data,
    headers={'Authorization': API_KEY},
    verify=False
)
package_id = response.json()['result']['id']

# 3. Adicionar recurso (arquivo CSV)
resource_data = {
    'package_id': package_id,
    'name': 'Dados Janeiro 2024',
    'url': 'https://exemplo.com/dados.csv',
    'format': 'CSV'
}
response = requests.post(
    f'{CKAN_URL}/api/3/action/resource_create',
    json=resource_data,
    headers={'Authorization': API_KEY},
    verify=False
)

print(f"✅ Dataset criado: {CKAN_URL}/dataset/vacinacao-2024")
```

---

## 🎯 Diferenças Resumidas

| Aspecto | urllib2 (Python 2) | requests (Python 3) |
|---------|-------------------|---------------------|
| **Status** | Obsoleto desde 2020 | Biblioteca padrão atual |
| **Complexidade** | Alta (verbose) | Baixa (simples) |
| **JSON** | Manual (dumps/loads) | Automático |
| **Headers** | Método add_header() | Dict simples |
| **Erros** | Tratamento confuso | Exceções claras |
| **SSL** | Complicado | Simples (verify=False) |
| **Legibilidade** | ⭐⭐ | ⭐⭐⭐⭐⭐ |

---

## 📚 Documentação

- **Requests**: https://requests.readthedocs.io
- **CKAN API**: https://docs.ckan.org/en/latest/api/
- **Migração Python 2→3**: https://docs.python.org/3/howto/pyporting.html

---

## ✅ Conclusão

Seu código foi **modernizado** e **simplificado**. A versão com `requests` é:

- ✅ Mais curta (metade das linhas)
- ✅ Mais legível
- ✅ Mais fácil de manter
- ✅ Compatível com Python 3
- ✅ Mais robusta (melhor tratamento de erros)

**Use `create_dataset_simple.py` para começar!**
