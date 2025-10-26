"""
Sistema de autenticação para DataJud API
"""
import logging
from typing import Dict, Optional
from config import DataJudConfig


class DataJudAuth:
    """Gerenciador de autenticação para DataJud API"""
    
    def __init__(self, config: DataJudConfig):
        self.config = config
        self.logger = logging.getLogger(__name__)
        
    def get_auth_headers(self) -> Dict[str, str]:
        """Retorna headers de autenticação"""
        if not self.config.api_key:
            raise ValueError("API Key não configurada")
            
        return {
            'Authorization': f'APIKey {self.config.api_key}',
            'Content-Type': 'application/json',
            'Accept': 'application/json'
        }
    
    def validate_api_key(self) -> bool:
        """Valida se a API Key está configurada corretamente"""
        try:
            if not self.config.api_key:
                self.logger.error("API Key não encontrada")
                return False
                
            if len(self.config.api_key) < 10:
                self.logger.error("API Key parece inválida (muito curta)")
                return False
                
            self.logger.info("API Key validada com sucesso")
            return True
            
        except Exception as e:
            self.logger.error(f"Erro ao validar API Key: {e}")
            return False
    
    def get_secure_api_key(self) -> str:
        """Retorna API Key mascarada para logs"""
        if not self.config.api_key:
            return "NÃO_CONFIGURADA"
        
        # Mostra apenas os primeiros 8 e últimos 4 caracteres
        key = self.config.api_key
        if len(key) > 12:
            return f"{key[:8]}...{key[-4:]}"
        return "***"


