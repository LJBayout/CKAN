#!/bin/bash
# Script para adicionar plugin stats ao CKAN

cd ckan-docker

echo "================================"
echo "Adicionando plugin 'stats'"
echo "================================"

# Adicionar stats aos plugins
docker-compose exec -T ckan bash -c '
cd /srv/app
cp ckan.ini ckan.ini.bak
python3 << EOF
import configparser

config = configparser.ConfigParser()
config.read("ckan.ini")

# Adicionar stats aos plugins
current_plugins = config.get("app:main", "ckan.plugins")
if "stats" not in current_plugins:
    new_plugins = current_plugins.replace("datapusher", "datapusher stats")
    config.set("app:main", "ckan.plugins", new_plugins)
    
    with open("ckan.ini", "w") as f:
        config.write(f)
    
    print("✅ Plugin stats adicionado!")
    print(f"Plugins: {new_plugins}")
else:
    print("⚠️  Plugin stats já está na configuração")
EOF
'

echo ""
echo "================================"
echo "Reiniciando CKAN..."
echo "================================"
docker-compose restart ckan

echo ""
echo "Aguardando CKAN iniciar..."
sleep 30

echo ""
echo "================================"
echo "Verificando plugins ativos..."
echo "================================"
docker-compose exec -T ckan cat /srv/app/ckan.ini | grep "ckan.plugins"

echo ""
echo "✅ Concluído!"
echo "Acesse: https://localhost:8443/stats"
