# 🔌 Guia de Configuração de Plugins no CKAN

## 📍 Localização do Arquivo de Configuração

### No Docker (seu caso):
```
/srv/app/ckan.ini
```

### Em instalação tradicional:
```
/etc/ckan/default/ckan.ini
```

---

## ⚠️ IMPORTANTE: Onde Configurar

### ❌ ERRADO - Fora de [app:main]
```ini
[server:main]
use = egg:Paste#http
host = 0.0.0.0
port = 5000

# ❌ Esta configuração NÃO vai funcionar (fora de [app:main])
ckan.site_logo = /images/masaq.png
ckan.plugins = stats text_view
```

### ✅ CORRETO - Dentro de [app:main]
```ini
[app:main]
# ✅ Esta configuração VAI funcionar
ckan.site_logo = /images/masaq.png
ckan.plugins = stats text_view datatables_view datastore datapusher
```

---

## 📦 Plugins Instalados Atualmente

```ini
ckan.plugins = image_view text_view datatables_view datastore datapusher stats envvars
```

### Descrição dos Plugins:

| Plugin | Descrição |
|--------|-----------|
| **image_view** | Preview de imagens (PNG, JPG, GIF) |
| **text_view** | Preview de arquivos de texto |
| **datatables_view** | Visualização de tabelas interativas |
| **datastore** | Armazena dados estruturados (CSV, Excel) em banco |
| **datapusher** | Upload automático de dados para DataStore |
| **stats** | Estatísticas do portal (novos datasets, etc.) |
| **envvars** | Configuração via variáveis de ambiente |

---

## 🔧 Como Adicionar/Remover Plugins

### Método 1: Via Linha de Comando (Recomendado)

```bash
# Dentro do container
cd ckan-docker

# Adicionar plugin
docker-compose exec -T ckan ckan -c /srv/app/ckan.ini config-tool \
  /srv/app/ckan.ini \
  "ckan.plugins = image_view text_view datatables_view datastore datapusher stats envvars SEU_PLUGIN_AQUI"

# Reiniciar CKAN
docker-compose restart ckan
```

### Método 2: Editar Manualmente

```bash
# Editar arquivo
cd ckan-docker
docker-compose exec ckan nano /srv/app/ckan.ini

# Procure por [app:main] e edite a linha:
ckan.plugins = image_view text_view ... seu_novo_plugin

# Salvar (Ctrl+O) e Sair (Ctrl+X)

# Reiniciar
docker-compose restart ckan
```

---

## 🎨 Plugins Populares Disponíveis

### 1. **stats** (Estatísticas) ✅ JÁ ATIVADO
```ini
ckan.plugins = ... stats
```
- Mostra estatísticas do portal
- Acesse: https://localhost:8443/stats

### 2. **recline_view** (Gráficos e Mapas)
```bash
docker-compose exec -T ckan ckan -c /srv/app/ckan.ini config-tool \
  /srv/app/ckan.ini \
  "ckan.plugins = ... recline_view recline_map_view recline_graph_view recline_grid_view"
```
- Gráficos interativos
- Mapas de dados geoespaciais
- Grid de dados

### 3. **pdf_view** (Preview de PDFs)
```ini
ckan.plugins = ... pdf_view
```
- Visualização de PDFs no navegador

### 4. **resource_proxy** (Proxy de recursos)
```ini
ckan.plugins = ... resource_proxy
```
- Permite preview de recursos externos

### 5. **multilingual** (Múltiplos idiomas)
```ini
ckan.plugins = ... multilingual_dataset multilingual_group multilingual_tag
```
- Suporte a múltiplos idiomas

---

## 🌟 Extensões Externas (Instalar Separadamente)

### ckanext-harvest (Coletar dados de outros portais)

```bash
# Instalar
docker-compose exec ckan pip install ckanext-harvest

# Ativar
docker-compose exec -T ckan ckan -c /srv/app/ckan.ini config-tool \
  /srv/app/ckan.ini \
  "ckan.plugins = ... harvest ckan_harvester"

# Inicializar banco
docker-compose exec ckan ckan -c /srv/app/ckan.ini harvester initdb

# Reiniciar
docker-compose restart ckan
```

### ckanext-spatial (Funcionalidades geoespaciais)

```bash
# Instalar dependências
docker-compose exec ckan apt-get update
docker-compose exec ckan apt-get install -y python3-dev libxml2-dev libxslt1-dev libgeos-dev

# Instalar extensão
docker-compose exec ckan pip install ckanext-spatial

# Ativar
docker-compose exec -T ckan ckan -c /srv/app/ckan.ini config-tool \
  /srv/app/ckan.ini \
  "ckan.plugins = ... spatial_metadata spatial_query"

# Reiniciar
docker-compose restart ckan
```

### ckanext-scheming (Customizar metadados)

```bash
# Instalar
docker-compose exec ckan pip install ckanext-scheming

# Ativar
docker-compose exec -T ckan ckan -c /srv/app/ckan.ini config-tool \
  /srv/app/ckan.ini \
  "ckan.plugins = ... scheming_datasets scheming_organizations"

# Reiniciar
docker-compose restart ckan
```

### ckanext-dcat (Padrão DCAT para dados abertos)

```bash
# Instalar
docker-compose exec ckan pip install ckanext-dcat

# Ativar
docker-compose exec -T ckan ckan -c /srv/app/ckan.ini config-tool \
  /srv/app/ckan.ini \
  "ckan.plugins = ... dcat dcat_rdf_harvester dcat_json_harvester dcat_json_interface"

# Reiniciar
docker-compose restart ckan
```

---

## 🧪 Testar Plugins Ativos

```bash
# Listar plugins ativos
cd ckan-docker
docker-compose exec -T ckan ckan -c /srv/app/ckan.ini config-tool ckan.plugins

# Verificar logs
docker-compose logs ckan | grep -i "plugin"
```

---

## 🚨 Solução de Problemas

### Problema: CKAN não inicia após adicionar plugin

```bash
# Ver logs de erro
cd ckan-docker
docker-compose logs ckan

# Se houver erro, remover o plugin
docker-compose exec -T ckan ckan -c /srv/app/ckan.ini config-tool \
  /srv/app/ckan.ini \
  "ckan.plugins = image_view text_view datatables_view datastore datapusher envvars"

docker-compose restart ckan
```

### Problema: Plugin não aparece

```bash
# Verificar se está instalado
docker-compose exec ckan pip list | grep ckanext

# Reinstalar
docker-compose exec ckan pip install --upgrade ckanext-NOME-DO-PLUGIN

# Reiniciar
docker-compose restart ckan
```

### Problema: Erro de dependência

```bash
# Instalar dependências
docker-compose exec ckan pip install -r requirements.txt

# Ou dependência específica
docker-compose exec ckan pip install nome-da-biblioteca
```

---

## 📝 Exemplo Completo de Configuração

```ini
[app:main]
# Configurações básicas
ckan.site_title = Meu Portal de Dados
ckan.site_description = Portal de Dados Abertos
ckan.site_logo = /images/logo.png
ckan.site_url = https://localhost:8443

# Plugins (ordem importa!)
ckan.plugins = image_view text_view datatables_view datastore datapusher stats envvars

# Configurações de plugins
ckan.views.default_views = image_view text_view datatables_view

# DataStore
ckan.datastore.write_url = postgresql://ckandbuser:password@db/datastore
ckan.datastore.read_url = postgresql://datastore_ro:password@db/datastore

# DataPusher
ckan.datapusher.url = http://datapusher:8800

# Localização
ckan.locale_default = pt_BR
ckan.locale_order = pt_BR en es
ckan.locales_offered = pt_BR en es

[server:main]
use = egg:Paste#http
host = 0.0.0.0
port = 5000
```

---

## 🎯 Ordem dos Plugins Importa!

```ini
# ✅ CORRETO - dependências primeiro
ckan.plugins = datastore datapusher image_view text_view stats

# ❌ ERRADO - pode causar erro se image_view depende de datastore
ckan.plugins = image_view datastore datapusher text_view stats
```

### Ordem Recomendada:
1. Core plugins (datastore, datapusher)
2. View plugins (image_view, text_view)
3. Feature plugins (stats, harvest)
4. Theme plugins (por último)

---

## 📚 Recursos

- **Lista de plugins**: https://extensions.ckan.org/
- **Documentação de plugins**: https://docs.ckan.org/en/latest/extensions/
- **Criar seu plugin**: https://docs.ckan.org/en/latest/extensions/tutorial.html

---

## ✅ Comandos Rápidos

```bash
# Ver configuração atual
docker-compose exec -T ckan cat /srv/app/ckan.ini | grep "ckan.plugins"

# Adicionar plugin
docker-compose exec -T ckan ckan -c /srv/app/ckan.ini config-tool \
  /srv/app/ckan.ini "ckan.plugins = LISTA_COMPLETA_AQUI"

# Reiniciar
docker-compose restart ckan

# Verificar status
docker-compose ps ckan

# Ver logs
docker-compose logs -f ckan
```

---

## 🎉 Plugins Ativos Agora

Seu CKAN está configurado com:

✅ **image_view** - Preview de imagens
✅ **text_view** - Preview de texto
✅ **datatables_view** - Tabelas interativas
✅ **datastore** - Armazenamento de dados
✅ **datapusher** - Upload automático
✅ **stats** - Estatísticas do portal (NOVO!)
✅ **envvars** - Configuração via env vars

**Acesse**: https://localhost:8443/stats para ver as estatísticas!
