# ✅ CKAN Instalado e Configurado com Sucesso!

## 🌐 Acesso

### Interface Web
- **URL**: https://localhost:8443
- **Usuário**: admin
- **Senha**: admin123

⚠️ **Nota**: Você vai ver um aviso de certificado SSL não confiável. Isso é normal em ambiente de desenvolvimento. Clique em "Avançado" e "Prosseguir para localhost".

### API REST
- **Base URL**: https://localhost:8443/api/3/action
- **API Key**: 
```
eyJhbGciOiJIUzI1NiIsInR5cCI6IkpXVCJ9.eyJqdGkiOiJTZ3JuaGFwSUpzZlBJTUFKM25NNXp0eEtFZktNR0k4cDZHZnBOSUxhb2VvIiwiaWF0IjoxNzcwMzU1NTM1fQ.eieTn9Ld_UPcy3H8XCj5dV44NSQ_yeDevncKNlImI4U
```

## 📦 Informações do Sistema

- **Versão CKAN**: 2.11.4
- **Extensões ativas**: 
  - image_view
  - text_view
  - datatables_view
  - datastore
  - datapusher
  - envvars

## 🚀 Comandos Úteis

### Gerenciar Containers
```bash
# Ver status
cd ckan-docker && docker-compose ps

# Parar todos os containers
cd ckan-docker && docker-compose down

# Iniciar todos os containers
cd ckan-docker && docker-compose up -d

# Ver logs
cd ckan-docker && docker-compose logs -f ckan
```

### Testar API
```bash
# Executar script de teste
python3 test_ckan_api.py

# Teste rápido com curl (ignorando SSL)
curl -k https://localhost:8443/api/3/action/status_show
```

## 📚 Exemplos de Uso da API

### 1. Listar todos os datasets
```bash
curl -k https://localhost:8443/api/3/action/package_list
```

### 2. Buscar datasets
```bash
curl -k "https://localhost:8443/api/3/action/package_search?q=educacao"
```

### 3. Criar uma organização (requer API Key)
```bash
curl -k -X POST https://localhost:8443/api/3/action/organization_create \
  -H "Authorization: eyJhbGciOiJIUzI1NiIsInR5cCI6IkpXVCJ9.eyJqdGkiOiJTZ3JuaGFwSUpzZlBJTUFKM25NNXp0eEtFZktNR0k4cDZHZnBOSUxhb2VvIiwiaWF0IjoxNzcwMzU1NTM1fQ.eieTn9Ld_UPcy3H8XCj5dV44NSQ_yeDevncKNlImI4U" \
  -H "Content-Type: application/json" \
  -d '{
    "name": "minha-organizacao",
    "title": "Minha Organização",
    "description": "Descrição da organização"
  }'
```

### 4. Criar um dataset (requer organização)
```python
import requests
import urllib3
urllib3.disable_warnings()

url = "https://localhost:8443/api/3/action/package_create"
headers = {
    "Authorization": "eyJhbGciOiJIUzI1NiIsInR5cCI6IkpXVCJ9.eyJqdGkiOiJTZ3JuaGFwSUpzZlBJTUFKM25NNXp0eEtFZktNR0k4cDZHZnBOSUxhb2VvIiwiaWF0IjoxNzcwMzU1NTM1fQ.eieTn9Ld_UPcy3H8XCj5dV44NSQ_yeDevncKNlImI4U"
}

data = {
    "name": "meu-dataset",
    "title": "Meu Dataset",
    "notes": "Descrição do dataset",
    "owner_org": "minha-organizacao",
    "tags": [
        {"name": "exemplo"},
        {"name": "teste"}
    ]
}

response = requests.post(url, json=data, headers=headers, verify=False)
print(response.json())
```

## 🎯 Primeiros Passos

1. **Acesse a interface web**: https://localhost:8443
2. **Faça login** com as credenciais acima
3. **Crie uma organização**:
   - Clique em "Organizations" no menu
   - Clique em "Add Organization"
   - Preencha os dados
4. **Crie seu primeiro dataset**:
   - Clique em "Datasets" no menu
   - Clique em "Add Dataset"
   - Preencha os metadados
   - Adicione recursos (arquivos CSV, JSON, etc.)

## 📖 Documentação

- **Documentação Oficial**: https://docs.ckan.org
- **API Guide**: https://docs.ckan.org/en/latest/api/
- **Guia Completo**: Ver arquivo `guia_ckan.md` neste diretório

## ⚙️ Configuração Avançada

### Acessar shell do container CKAN
```bash
cd ckan-docker && docker-compose exec ckan bash
```

### Executar comandos CKAN
```bash
# Dentro do container
ckan -c /srv/app/ckan.ini user list
ckan -c /srv/app/ckan.ini search-index rebuild
```

### Adicionar mais usuários admin
```bash
cd ckan-docker && docker-compose exec -T ckan \
  ckan -c /srv/app/ckan.ini sysadmin add USUARIO \
  email=email@exemplo.com name=USUARIO password=SENHA
```

## 🔧 Troubleshooting

### Containers não iniciam
```bash
cd ckan-docker
docker-compose down
docker-compose up -d
docker-compose logs -f
```

### Erro de conexão com banco de dados
```bash
# Reiniciar container do postgres
cd ckan-docker && docker-compose restart db
```

### Limpar tudo e recomeçar
```bash
cd ckan-docker
docker-compose down -v  # Remove volumes também
docker-compose up -d
```

## 🎉 Pronto para Usar!

Seu CKAN está instalado e funcionando. Aproveite!
