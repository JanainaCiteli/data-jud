"""
Exceções customizadas para DataJud API
"""


class DataJudException(Exception):
    """Exceção base para DataJud API"""
    pass


class DataJudAuthError(DataJudException):
    """Erro de autenticação"""
    pass


class DataJudConnectionError(DataJudException):
    """Erro de conexão com a API"""
    pass


class DataJudTimeoutError(DataJudException):
    """Timeout na requisição"""
    pass


class DataJudRateLimitError(DataJudException):
    """Rate limit excedido"""
    pass


class DataJudValidationError(DataJudException):
    """Erro de validação de dados"""
    pass


class DataJudConfigError(DataJudException):
    """Erro de configuração"""
    pass


