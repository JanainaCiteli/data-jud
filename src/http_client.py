"""
Cliente HTTP para comunicação com DataJud API
"""
import logging
import requests
from typing import Dict, Optional, Any
from requests.exceptions import RequestException, Timeout, ConnectionError
from config import DataJudConfig
from auth import DataJudAuth
from exceptions import (
    DataJudConnectionError, 
    DataJudTimeoutError, 
    DataJudAuthError,
    DataJudRateLimitError
)


class DataJudHTTPClient:
    """Cliente HTTP para DataJud API"""
    
    def __init__(self, config: DataJudConfig, auth: DataJudAuth):
        self.config = config
        self.auth = auth
        self.logger = logging.getLogger(__name__)
        self.session = requests.Session()
        
        # Configura timeout padrão
        self.timeout = 30
        
        # Configura headers padrão
        self.session.headers.update(self.auth.get_auth_headers())
    
    def _handle_response(self, response: requests.Response) -> Dict[str, Any]:
        """Trata a resposta da API"""
        try:
            response.raise_for_status()
            return response.json()
        except requests.exceptions.HTTPError as e:
            if response.status_code == 401:
                raise DataJudAuthError(f"Erro de autenticação: {e}")
            elif response.status_code == 429:
                raise DataJudRateLimitError(f"Rate limit excedido: {e}")
            else:
                raise DataJudConnectionError(f"Erro HTTP {response.status_code}: {e}")
        except ValueError as e:
            self.logger.error(f"Erro ao decodificar JSON: {e}")
            raise DataJudConnectionError(f"Resposta inválida da API: {e}")
    
    def _make_request(self, method: str, url: str, **kwargs) -> Dict[str, Any]:
        """Faz requisição HTTP com tratamento de erros"""
        try:
            self.logger.debug(f"Fazendo requisição {method} para {url}")
            
            response = self.session.request(
                method=method,
                url=url,
                timeout=self.timeout,
                **kwargs
            )
            
            return self._handle_response(response)
            
        except Timeout:
            raise DataJudTimeoutError(f"Timeout na requisição para {url}")
        except ConnectionError:
            raise DataJudConnectionError(f"Erro de conexão com {url}")
        except RequestException as e:
            raise DataJudConnectionError(f"Erro na requisição: {e}")
    
    def get(self, url: str, params: Optional[Dict] = None) -> Dict[str, Any]:
        """Faz requisição GET"""
        return self._make_request('GET', url, params=params)
    
    def post(self, url: str, data: Optional[Dict] = None, json: Optional[Dict] = None) -> Dict[str, Any]:
        """Faz requisição POST"""
        return self._make_request('POST', url, data=data, json=json)
    
    def test_connectivity(self, trf: str) -> bool:
        """Testa conectividade com um TRF específico"""
        endpoint = self.config.get_trf_endpoint(trf)
        if not endpoint:
            self.logger.error(f"TRF {trf} não encontrado")
            return False
        
        try:
            self.logger.info(f"Testando conectividade com {trf.upper()}")
            
            # Faz uma requisição simples para testar conectividade
            response = self.get(endpoint, params={'size': 1})
            
            self.logger.info(f"Conectividade com {trf.upper()} OK")
            return True
            
        except Exception as e:
            self.logger.error(f"Erro de conectividade com {trf.upper()}: {e}")
            return False
    
    def test_all_trfs(self) -> Dict[str, bool]:
        """Testa conectividade com todos os TRFs"""
        results = {}
        
        for trf in self.config.get_available_trfs():
            results[trf] = self.test_connectivity(trf)
        
        return results
    
    def search(self, trf: str, query: Dict[str, Any]) -> Dict[str, Any]:
        """Executa pesquisa em um TRF específico"""
        try:
            endpoint = self.config.get_trf_endpoint(trf)
            if not endpoint:
                raise ValueError(f"TRF {trf} não encontrado")
            
            self.logger.info(f"Executando pesquisa em {trf.upper()}")
            
            # Faz a requisição de pesquisa
            result = self.post(endpoint, json=query)
            
            # O método post já retorna o JSON decodificado
            if isinstance(result, dict) and 'error' not in result:
                self.logger.info(f"Pesquisa em {trf.upper()} concluída com sucesso")
                return result
            else:
                self.logger.error(f"Erro na pesquisa em {trf.upper()}: {result.get('error', 'Erro desconhecido')}")
                return {
                    'hits': {'total': 0, 'hits': []},
                    'error': result.get('error', 'Erro desconhecido')
                }
                
        except Exception as e:
            self.logger.error(f"Erro na pesquisa em {trf.upper()}: {e}")
            return {
                'hits': {'total': 0, 'hits': []},
                'error': str(e)
            }
    
    def close(self):
        """Fecha a sessão HTTP"""
        self.session.close()


