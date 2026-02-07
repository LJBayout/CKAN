#!/usr/bin/env python3
"""
Script para extrair dados de países de portais CKAN
Suporta múltiplas fontes de dados
"""

import requests
import json
import time
from typing import List, Dict, Optional

from ckan_config import CKAN_URL as _LOCAL_CKAN_URL

class CKANCountryDataExtractor:
    """Extrator de dados de países de portais CKAN"""
    
    # Portais CKAN públicos; 'local' usa .env (ckan_config)
    SOURCES = {
        'hdx': {
            'name': 'Humanitarian Data Exchange',
            'url': 'https://data.humdata.org',
            'api': 'https://data.humdata.org/api/3/action/'
        },
        'dados_gov_br': {
            'name': 'Dados.gov.br (Brasil)',
            'url': 'https://dados.gov.br',
            'api': 'https://dados.gov.br/api/3/action/'
        },
        'data_gov': {
            'name': 'Data.gov (USA)',
            'url': 'https://catalog.data.gov',
            'api': 'https://catalog.data.gov/api/3/action/'
        },
        'local': {
            'name': 'CKAN Local',
            'url': _LOCAL_CKAN_URL,
            'api': f'{_LOCAL_CKAN_URL}/api/3/action/'
        }
    }
    
    def __init__(self, source='hdx', verify_ssl=True):
        """
        Inicializa o extrator
        
        Args:
            source: Nome da fonte ('hdx', 'dados_gov_br', 'data_gov', 'local')
            verify_ssl: Verificar certificado SSL (False para localhost)
        """
        if source not in self.SOURCES:
            raise ValueError(f"Fonte inválida. Use: {list(self.SOURCES.keys())}")
        
        self.source = source
        self.source_info = self.SOURCES[source]
        self.api_url = self.source_info['api']
        self.verify_ssl = verify_ssl
        
        print(f"🌍 Usando fonte: {self.source_info['name']}")
        print(f"🔗 API: {self.api_url}")
    
    def _make_request(self, endpoint: str, params: Optional[Dict] = None) -> Optional[Dict]:
        """
        Faz requisição à API
        
        Args:
            endpoint: Endpoint da API (ex: 'group_list')
            params: Parâmetros da requisição
        
        Returns:
            Dados da resposta ou None se houver erro
        """
        url = self.api_url + endpoint
        
        try:
            response = requests.get(url, params=params, verify=self.verify_ssl, timeout=30)
            response.raise_for_status()
            
            data = response.json()
            
            if data.get('success'):
                return data.get('result')
            else:
                error = data.get('error', {})
                print(f"❌ Erro na API: {error}")
                return None
                
        except requests.exceptions.SSLError:
            print(f"❌ Erro SSL. Use verify_ssl=False para localhost")
            return None
        except requests.exceptions.Timeout:
            print(f"❌ Timeout na requisição para {url}")
            return None
        except requests.exceptions.RequestException as e:
            print(f"❌ Erro de conexão: {e}")
            return None
        except json.JSONDecodeError:
            print(f"❌ Resposta não é JSON válido")
            return None
    
    def get_all_countries(self) -> List[str]:
        """
        Obtém lista de todos os códigos de países/grupos
        
        Returns:
            Lista de códigos de países
        """
        print("\n📋 Obtendo lista de países/grupos...")
        result = self._make_request('group_list')
        
        if result:
            print(f"✅ Encontrados {len(result)} países/grupos")
            return result
        else:
            print("❌ Não foi possível obter lista de países")
            return []
    
    def get_country_details(self, country_code: str, include_datasets: bool = True) -> Optional[Dict]:
        """
        Obtém detalhes de um país específico
        
        Args:
            country_code: Código do país (ex: 'bra', 'usa')
            include_datasets: Incluir lista de datasets
        
        Returns:
            Dicionário com detalhes do país
        """
        params = {
            'id': country_code,
            'include_datasets': include_datasets
        }
        
        result = self._make_request('group_show', params)
        
        if result:
            return result
        else:
            print(f"❌ Não foi possível obter detalhes de {country_code}")
            return None
    
    def get_all_countries_details(self, limit: Optional[int] = None, delay: float = 0.5) -> List[Dict]:
        """
        Obtém detalhes de todos os países
        
        Args:
            limit: Limitar número de países (None = todos)
            delay: Delay entre requisições (segundos)
        
        Returns:
            Lista de dicionários com detalhes dos países
        """
        country_codes = self.get_all_countries()
        
        if not country_codes:
            return []
        
        if limit:
            country_codes = country_codes[:limit]
            print(f"⚠️  Limitando a {limit} países")
        
        all_data = []
        total = len(country_codes)
        
        print(f"\n📥 Extraindo detalhes de {total} países...")
        print("=" * 70)
        
        for i, code in enumerate(country_codes, 1):
            print(f"[{i}/{total}] Processando {code}...", end=' ')
            
            details = self.get_country_details(code, include_datasets=False)
            
            if details:
                all_data.append(details)
                print(f"✅ OK")
            else:
                print(f"❌ ERRO")
            
            # Delay para não sobrecarregar a API
            if i < total:
                time.sleep(delay)
        
        print("=" * 70)
        print(f"✅ Extraídos {len(all_data)} países com sucesso!")
        
        return all_data
    
    def save_to_json(self, data: List[Dict], filename: str = 'country_data.json'):
        """
        Salva dados em arquivo JSON
        
        Args:
            data: Lista de dados para salvar
            filename: Nome do arquivo
        """
        filepath = f"/Users/lucasbayout/Documents/untitled folder/{filename}"
        
        with open(filepath, 'w', encoding='utf-8') as f:
            json.dump(data, f, ensure_ascii=False, indent=2)
        
        print(f"\n💾 Dados salvos em: {filepath}")
        print(f"📊 Total de registros: {len(data)}")
    
    def print_summary(self, data: List[Dict], max_display: int = 10):
        """
        Imprime resumo dos dados extraídos
        
        Args:
            data: Lista de dados
            max_display: Máximo de países para exibir
        """
        if not data:
            print("⚠️  Nenhum dado para exibir")
            return
        
        print(f"\n📊 RESUMO DOS DADOS")
        print("=" * 70)
        print(f"Total de países: {len(data)}")
        print(f"\nPrimeiros {min(max_display, len(data))} países:")
        print("-" * 70)
        
        for i, country in enumerate(data[:max_display], 1):
            name = country.get('display_name') or country.get('title', 'N/A')
            code = country.get('name', 'N/A')
            packages = country.get('package_count', 0)
            
            print(f"{i:3d}. {name:40s} [{code:10s}] {packages:5d} datasets")
        
        if len(data) > max_display:
            print(f"\n... e mais {len(data) - max_display} países")
        
        print("=" * 70)


def main():
    """Função principal"""
    
    print("\n" + "=" * 70)
    print("🌍 EXTRATOR DE DADOS DE PAÍSES - CKAN")
    print("=" * 70)
    
    # Menu de seleção de fonte
    print("\n📌 Fontes disponíveis:")
    sources = CKANCountryDataExtractor.SOURCES
    for i, (key, info) in enumerate(sources.items(), 1):
        print(f"   {i}. {info['name']} ({key})")
    
    # Exemplo 1: HDX (Humanitarian Data Exchange) - Recomendado
    print("\n" + "=" * 70)
    print("EXEMPLO 1: HDX - Humanitarian Data Exchange")
    print("=" * 70)
    
    extractor = CKANCountryDataExtractor(source='hdx', verify_ssl=True)
    
    # Extrair apenas 5 países para demonstração
    countries_data = extractor.get_all_countries_details(limit=5)
    
    if countries_data:
        extractor.print_summary(countries_data, max_display=5)
        extractor.save_to_json(countries_data, 'hdx_countries_sample.json')
    
    # Exemplo 2: CKAN Local
    print("\n" + "=" * 70)
    print("EXEMPLO 2: CKAN Local (se tiver grupos criados)")
    print("=" * 70)
    
    try:
        local_extractor = CKANCountryDataExtractor(source='local', verify_ssl=False)
        local_groups = local_extractor.get_all_countries()
        
        if local_groups:
            print(f"✅ Encontrados {len(local_groups)} grupos locais")
        else:
            print("⚠️  Nenhum grupo encontrado no CKAN local")
    except Exception as e:
        print(f"⚠️  CKAN local não disponível: {e}")
    
    print("\n" + "=" * 70)
    print("✅ EXTRAÇÃO CONCLUÍDA")
    print("=" * 70)
    print("\n💡 Dicas:")
    print("   - Para extrair TODOS os países, remova o parâmetro limit=5")
    print("   - Para usar outras fontes, mude o parâmetro source")
    print("   - Para localhost sem SSL, use verify_ssl=False")
    print()


if __name__ == "__main__":
    main()
