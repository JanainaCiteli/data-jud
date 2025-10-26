"""
Sistema de logging para DataJud API Client
"""
import logging
import os
from typing import Optional
from config import DataJudConfig


class DataJudLogger:
    """Gerenciador de logging para DataJud API"""
    
    def __init__(self, config: DataJudConfig):
        self.config = config
        self.logger = self._setup_logger()
    
    def _setup_logger(self) -> logging.Logger:
        """Configura o sistema de logging"""
        logger = logging.getLogger('datajud')
        
        # Remove handlers existentes para evitar duplicação
        for handler in logger.handlers[:]:
            logger.removeHandler(handler)
        
        # Configura nível de log
        log_level = getattr(logging, self.config.log_level.upper(), logging.INFO)
        logger.setLevel(log_level)
        
        # Handler para console
        console_handler = logging.StreamHandler()
        console_handler.setLevel(log_level)
        
        # Handler para arquivo (se configurado)
        if self.config.log_file:
            file_handler = logging.FileHandler(self.config.log_file)
            file_handler.setLevel(log_level)
            
            # Formato para arquivo
            file_formatter = logging.Formatter(
                '%(asctime)s - %(name)s - %(levelname)s - %(funcName)s:%(lineno)d - %(message)s'
            )
            file_handler.setFormatter(file_formatter)
            logger.addHandler(file_handler)
        
        # Formato para console
        console_formatter = logging.Formatter(
            '%(levelname)s - %(name)s - %(message)s'
        )
        console_handler.setFormatter(console_formatter)
        logger.addHandler(console_handler)
        
        return logger
    
    def get_logger(self) -> logging.Logger:
        """Retorna o logger configurado"""
        return self.logger
    
    def log_connection_test(self, trf: str, success: bool, details: Optional[str] = None):
        """Log específico para testes de conectividade"""
        if success:
            self.logger.info(f"✅ Conectividade OK - {trf.upper()}")
        else:
            self.logger.error(f"❌ Falha de conectividade - {trf.upper()}")
            if details:
                self.logger.error(f"   Detalhes: {details}")
    
    def log_api_request(self, method: str, url: str, status_code: Optional[int] = None):
        """Log específico para requisições da API"""
        if status_code:
            self.logger.info(f"🌐 {method} {url} - Status: {status_code}")
        else:
            self.logger.debug(f"🌐 {method} {url}")
    
    def log_error(self, error: Exception, context: Optional[str] = None):
        """Log específico para erros"""
        if context:
            self.logger.error(f"💥 Erro em {context}: {error}")
        else:
            self.logger.error(f"💥 Erro: {error}")
    
    def log_config_info(self):
        """Log informações de configuração (sem dados sensíveis)"""
        self.logger.info(f"🔧 Base URL: {self.config.base_url}")
        self.logger.info(f"🔧 TRFs disponíveis: {', '.join(self.config.get_available_trfs())}")
        self.logger.info(f"🔧 API Key: {self.config.api_key[:8]}...{self.config.api_key[-4:] if len(self.config.api_key) > 12 else '***'}")


