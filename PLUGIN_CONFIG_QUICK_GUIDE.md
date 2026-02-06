# ⚙️ Guia Rápido: Configuração de Plugins CKAN

## 🎯 Resposta à Sua Pergunta

### ❌ O que estava ERRADO no exemplo:

```ini
[server:main]
use = egg:Paste#http
host = 0.0.0.0
port = 5000

# ❌ ERRADO: Esta configuração está FORA de [app:main]
ckan.site_logo = /images/masaq.png
ckan.plugins = stats text_view datatables_view
```

### ✅ Como deve ser CORRETO:

```ini
[app:main]
# ✅ CORRETO: Todas as configurações CKAN devem estar dentro de [app:main]
ckan.site_logo = /images/masaq.png
ckan.plugins = stats text_view datatables_view datastore datapusher envvars

[server:main]
use = egg:Paste#http
host = 0.0.0.0
port = 5000
```

---

## 📍 Estrutura do Arquivo ckan.ini

```ini
# ========================================
# [DEFAULT] - Configurações globais
# ========================================
[DEFAULT]
debug = false
...

# ========================================
# [app:main] - TODAS as configs CKAN aqui!
# ========================================
[app:main]
use = egg:ckan

## Site Settings
ckan.site_title = Meu Portal
ckan.site_logo = /images/logo.png
ckan.site_description = Portal de Dados Abertos

## Plugins (ORDEM IMPORTA!)
ckan.plugins = image_view text_view datatables_view datastore datapusher stats envvars

## Database
sqlalchemy.url = postgresql://user:pass@db/ckan

## DataStore
ckan.datastore.write_url = postgresql://user:pass@db/datastore
ckan.datastore.read_url = postgresql://user:pass@db/datastore

## Outras configurações CKAN...

# ========================================
# [server:main] - Apenas configs do servidor
# ========================================
[server:main]
use = egg:Paste#http
host = 0.0.0.0
port = 5000

# ❌ NÃO coloque configs CKAN aqui!
```

---

## 🔧 Seu CKAN Atual

### Plugins Ativos:
```ini
ckan.plugins = image_view text_view datatables_view datastore datapusher envvars
```

### Para Adicionar `stats`:

#### Método 1: Via Docker (Recomendado)
```bash
cd ckan-docker

# Editar dentro do container
docker-compose exec ckan nano /srv/app/ckan.ini

# Procurar por:
ckan.plugins = image_view text_view datatables_view datastore datapusher envvars

# Alterar para:
ckan.plugins = image_view text_view datatables_view datastore datapusher stats envvars

# Salvar: Ctrl+O, Enter
# Sair: Ctrl+X

# Reiniciar
docker-compose restart ckan
```

#### Método 2: Via Comando Python
```bash
cd ckan-docker

docker-compose exec ckan python3 << 'EOF'
import re

# Ler arquivo
with open('/srv/app/ckan.ini', 'r') as f:
    content = f.read()

# Adicionar stats após datapusher
content = content.replace(
    'ckan.plugins = image_view text_view datatables_view datastore datapusher envvars',
    'ckan.plugins = image_view text_view datatables_view datastore datapusher stats envvars'
)

# Salvar
with open('/srv/app/ckan.ini', 'w') as f:
    f.write(content)

print("✅ Plugin stats adicionado!")
EOF

docker-compose restart ckan
```

---

## 📝 Lista de Plugins Comuns

### Plugins Core (já incluídos no CKAN)

| Plugin | Descrição | Adição |
|--------|-----------|--------|
| **image_view** | Preview de imagens | ✅ Já ativo |
| **text_view** | Preview de texto/código | ✅ Já ativo |
| **datatables_view** | Tabelas interativas | ✅ Já ativo |
| **datastore** | Armazenamento em BD | ✅ Já ativo |
| **datapusher** | Upload automático | ✅ Já ativo |
| **stats** | Estatísticas do portal | ⚠️  Precisa adicionar |
| **recline_view** | Gráficos/mapas | `ckan.plugins = ... recline_view` |
| **pdf_view** | Preview de PDFs | `ckan.plugins = ... pdf_view` |
| **resource_proxy** | Proxy de recursos | `ckan.plugins = ... resource_proxy` |

### Extensões Externas (instalar via pip)

| Extensão | Comando | Plugin |
|----------|---------|--------|
| **harvest** | `pip install ckanext-harvest` | `harvest ckan_harvester` |
| **spatial** | `pip install ckanext-spatial` | `spatial_metadata spatial_query` |
| **scheming** | `pip install ckanext-scheming` | `scheming_datasets` |
| **dcat** | `pip install ckanext-dcat` | `dcat dcat_rdf_harvester` |
| **geoview** | `pip install ckanext-geoview` | `geo_view geojson_view` |

---

## 🚨 Erros Comuns

### 1. Plugin não carrega

**Causa**: Plugin fora de `[app:main]`

**Solução**: Mover para dentro de `[app:main]`

### 2. CKAN não inicia

**Causa**: Plugin mal configurado ou dependência faltando

**Solução**:
```bash
# Ver logs
docker-compose logs ckan

# Remover plugin problemático
docker-compose exec ckan nano /srv/app/ckan.ini
# Remover o plugin que causou erro

docker-compose restart ckan
```

### 3. Ordem dos plugins causando erro

**Causa**: Alguns plugins dependem de outros

**Solução**: Ordem recomendada:
```ini
ckan.plugins = datastore datapusher image_view text_view datatables_view stats envvars
#              ↑ Core primeiro   ↑ Views no meio  ↑ Features depois  ↑ Envvars por último
```

---

## ✅ Checklist Rápido

1. ✅ Editar `/srv/app/ckan.ini` (no Docker)
2. ✅ Adicionar plugin em `[app:main]`, linha `ckan.plugins`
3. ✅ Plugins separados por ESPAÇO (não vírgula)
4. ✅ Ordem: core → views → features
5. ✅ Reiniciar: `docker-compose restart ckan`
6. ✅ Verificar: `docker-compose logs ckan`
7. ✅ Testar: Acessar a funcionalidade no navegador

---

## 🎯 Comando Único para Adicionar Stats

```bash
cd ckan-docker && \
docker-compose exec -T ckan sh -c 'sed "s/datapusher envvars/datapusher stats envvars/" /srv/app/ckan.ini > /tmp/ckan.ini && mv /tmp/ckan.ini /srv/app/ckan.ini' && \
docker-compose restart ckan && \
echo "✅ Plugin stats adicionado! Aguarde 30s e acesse: https://localhost:8443/stats"
```

---

## 📚 Arquivos Criados para Você

1. **`CKAN_PLUGINS_GUIDE.md`** - Guia completo de plugins
2. **`check_plugins.py`** - Script para verificar plugins ativos
3. **`add_stats_plugin.sh`** - Script bash para adicionar stats

---

## 🎉 Resumo

**Sua pergunta**: "add this to `ckan.plugins = stats text_view datatables_view`"

**Resposta**: 
1. ✅ Deve estar dentro de `[app:main]`
2. ✅ Adicione `stats` à lista existente de plugins
3. ✅ Separe plugins com espaço
4. ✅ Reinicie o CKAN após alterar

**Configuração correta**:
```ini
[app:main]
ckan.plugins = image_view text_view datatables_view datastore datapusher stats envvars
```

**Verificar**: `python3 check_plugins.py`

**Acessar**: https://localhost:8443/stats
