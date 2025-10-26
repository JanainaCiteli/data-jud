"""
Configurações do DataJud API Client
"""
import os
from dotenv import load_dotenv
from typing import Dict, Optional

# Carrega variáveis de ambiente
load_dotenv()


class DataJudConfig:
    """Configurações do DataJud API"""
    
    def __init__(self):
        self.api_key: str = os.getenv('DATAJUD_API_KEY', '')
        self.base_url: str = os.getenv('DATAJUD_BASE_URL', 'https://api-publica.datajud.cnj.jus.br')
        self.log_level: str = os.getenv('LOG_LEVEL', 'INFO')
        self.log_file: str = os.getenv('LOG_FILE', 'datajud.log')
        
        # Endpoints dos TRFs
        self.trf_endpoints: Dict[str, str] = {
            'trf1': f"{self.base_url}/api_publica_trf1/_search",
            'trf2': f"{self.base_url}/api_publica_trf2/_search", 
            'trf3': f"{self.base_url}/api_publica_trf3/_search",
            'trf4': f"{self.base_url}/api_publica_trf4/_search",
            'trf5': f"{self.base_url}/api_publica_trf5/_search",
            'trf6': f"{self.base_url}/api_publica_trf6/_search"
        }
        
        # Headers padrão
        self.default_headers: Dict[str, str] = {
            'Authorization': f'APIKey {self.api_key}',
            'Content-Type': 'application/json',
            'Accept': 'application/json'
        }
    
    def validate_config(self) -> bool:
        """Valida se as configurações estão corretas"""
        if not self.api_key:
            raise ValueError("DATAJUD_API_KEY não configurada")
        
        if not self.base_url:
            raise ValueError("DATAJUD_BASE_URL não configurada")
            
        return True
    
    def get_trf_endpoint(self, trf: str) -> Optional[str]:
        """Retorna o endpoint para um TRF específico"""
        return self.trf_endpoints.get(trf.lower())
    
    def get_available_trfs(self) -> list:
        """Retorna lista dos TRFs disponíveis"""
        return list(self.trf_endpoints.keys())


