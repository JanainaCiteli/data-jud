"""
Cliente principal para DataJud API
"""
import logging
from typing import Dict, Optional, Any
from config import DataJudConfig
from auth import DataJudAuth
from http_client import DataJudHTTPClient
from exceptions import DataJudConfigError, DataJudAuthError


class DataJudClient:
    """Cliente principal para DataJud API"""
    
    def __init__(self, config: Optional[DataJudConfig] = None):
        self.config = config or DataJudConfig()
        self.auth = DataJudAuth(self.config)
        self.http_client = DataJudHTTPClient(self.config, self.auth)
        self.logger = logging.getLogger(__name__)
        
        # Valida configurações na inicialização
        self._validate_setup()
    
    def _validate_setup(self):
        """Valida configurações na inicialização"""
        try:
            self.config.validate_config()
            if not self.auth.validate_api_key():
                raise DataJudAuthError("API Key inválida")
            self.logger.info("DataJud Client inicializado com sucesso")
        except Exception as e:
            self.logger.error(f"Erro na inicialização: {e}")
            raise DataJudConfigError(f"Erro de configuração: {e}")
    
    def test_connectivity(self, trf: Optional[str] = None) -> Dict[str, Any]:
        """
        Testa conectividade com TRF específico ou todos os TRFs
        
        Args:
            trf: Nome do TRF (opcional). Se None, testa todos os TRFs
            
        Returns:
            Dict com resultados dos testes
        """
        if trf:
            # Testa TRF específico
            endpoint = self.config.get_trf_endpoint(trf)
            if not endpoint:
                raise ValueError(f"TRF {trf} não encontrado")
            
            success = self.http_client.test_connectivity(trf)
            return {
                'trf': trf,
                'endpoint': endpoint,
                'success': success,
                'message': 'Conectividade OK' if success else 'Erro de conectividade'
            }
        else:
            # Testa todos os TRFs
            results = self.http_client.test_all_trfs()
            successful = sum(1 for success in results.values() if success)
            total = len(results)
            
            return {
                'total_trfs': total,
                'successful_connections': successful,
                'failed_connections': total - successful,
                'results': results,
                'message': f'{successful}/{total} TRFs conectados com sucesso'
            }
    
    def get_available_trfs(self) -> list:
        """Retorna lista dos TRFs disponíveis"""
        return self.config.get_available_trfs()
    
    def get_trf_endpoint(self, trf: str) -> Optional[str]:
        """Retorna endpoint para um TRF específico"""
        return self.config.get_trf_endpoint(trf)
    
    def search(self, trf: str, query: Dict[str, Any]) -> Dict[str, Any]:
        """Executa pesquisa em um TRF específico"""
        try:
            self.logger.info(f"Executando pesquisa em {trf}")
            result = self.http_client.search(trf, query)
            return result
        except Exception as e:
            self.logger.error(f"Erro na pesquisa em {trf}: {e}")
            return {
                'hits': {'total': 0, 'hits': []},
                'error': str(e)
            }
    
    def close(self):
        """Fecha conexões"""
        self.http_client.close()
        self.logger.info("DataJud Client fechado")


