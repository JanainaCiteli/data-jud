# -*- coding: utf-8 -*-
"""
Cliente de Pesquisa DataJud - Versão Final
Interface simplificada para pesquisas na API do DataJud
"""
import logging
from typing import Dict, Any, List, Optional, Union
from datetime import datetime, date
import sys
import os

# Adiciona o diretório src ao path
sys.path.append(os.path.join(os.path.dirname(__file__)))

from datajud_client import DataJudClient
from search_engine_final import DataJudSearchEngine, SearchFilters
from exceptions import DataJudException

class DataJudSearchClient:
    """Cliente simplificado para pesquisas no DataJud"""
    
    def __init__(self):
        """Inicializa o cliente de pesquisa"""
        self.logger = logging.getLogger(__name__)
        
        try:
            # Inicializa cliente base
            self.base_client = DataJudClient()
            
            # Inicializa motor de pesquisa
            self.search_engine = DataJudSearchEngine(self.base_client)
            
            self.logger.info("DataJud Search Client inicializado com sucesso")
            
        except Exception as e:
            self.logger.error(f"Erro ao inicializar Search Client: {e}")
            raise DataJudException(f"Erro na inicialização: {e}")
    
    def search_by_keywords(self, keywords: Union[str, List[str]], 
                          trf: Optional[str] = None,
                          size: int = 10,
                          from_offset: int = 0,
                          preserve_raw_data: bool = False) -> Dict[str, Any]:
        """Pesquisa por palavras-chave"""
        try:
            self.logger.info(f"Pesquisando por palavras-chave: {keywords}")
            
            if isinstance(keywords, str):
                keywords = [keywords]
        
            result = self.search_engine.search_by_keywords(
                keywords=keywords,
                trf=trf,
                size=size,
                from_offset=from_offset,
                preserve_raw_data=preserve_raw_data
            )
            
            self.logger.info(f"Pesquisa concluída: {result.get('total', 0)} resultados")
            return result
            
        except Exception as e:
            self.logger.error(f"Erro na pesquisa por palavras-chave: {e}")
            raise DataJudException(f"Erro na pesquisa: {e}")
    
    def search_by_date_range(self, start_date: str, end_date: str,
                            trf: Optional[str] = None,
                            size: int = 10,
                            from_offset: int = 0) -> Dict[str, Any]:
        """Pesquisa por período"""
        try:
            self.logger.info(f"Pesquisando por período: {start_date} a {end_date}")
            
            result = self.search_engine.search_by_date_range(
                start_date=start_date,
                end_date=end_date,
                trf=trf,
                size=size,
                from_offset=from_offset
            )
            
            self.logger.info(f"Pesquisa por período concluída: {result.get('total', 0)} resultados")
            return result
            
        except Exception as e:
            self.logger.error(f"Erro na pesquisa por período: {e}")
            raise DataJudException(f"Erro na pesquisa: {e}")
    
    def search_by_judge(self, judge_name: str,
                       trf: Optional[str] = None,
                       size: int = 10,
                       from_offset: int = 0) -> Dict[str, Any]:
        """Pesquisa por magistrado"""
        try:
            self.logger.info(f"Pesquisando por magistrado: {judge_name}")
            
            result = self.search_engine.search_by_judge(
                judge_name=judge_name,
                trf=trf,
                size=size,
                from_offset=from_offset
            )
            
            self.logger.info(f"Pesquisa por magistrado concluída: {result.get('total', 0)} resultados")
            return result
            
        except Exception as e:
            self.logger.error(f"Erro na pesquisa por magistrado: {e}")
            raise DataJudException(f"Erro na pesquisa: {e}")
    
    def search_by_process_type(self, process_type: str,
                              trf: Optional[str] = None,
                              size: int = 10,
                              from_offset: int = 0) -> Dict[str, Any]:
        """Pesquisa por tipo de processo"""
        try:
            self.logger.info(f"Pesquisando por tipo de processo: {process_type}")
            
            result = self.search_engine.search_by_process_type(
                process_type=process_type,
                trf=trf,
                size=size,
                from_offset=from_offset
            )
            
            self.logger.info(f"Pesquisa por tipo concluída: {result.get('total', 0)} resultados")
            return result
            
        except Exception as e:
            self.logger.error(f"Erro na pesquisa por tipo: {e}")
            raise DataJudException(f"Erro na pesquisa: {e}")
    
    def search_in_complementos_tabelados(self, search_term: str,
                                        trf: Optional[str] = None,
                                        size: int = 10,
                                        from_offset: int = 0,
                                        preserve_raw_data: bool = False) -> Dict[str, Any]:
        """Pesquisa especificamente nos complementosTabelados dos movimentos"""
        try:
            self.logger.info(f"Pesquisando nos complementosTabelados: {search_term}")
            
            result = self.search_engine.search_in_complementos_tabelados(
                search_term=search_term,
                trf=trf,
                size=size,
                from_offset=from_offset,
                preserve_raw_data=preserve_raw_data
            )
            
            self.logger.info(f"Pesquisa nos complementosTabelados concluída: {result.get('total', 0)} resultados")
            return result
            
        except Exception as e:
            self.logger.error(f"Erro na pesquisa nos complementosTabelados: {e}")
            raise DataJudException(f"Erro na pesquisa: {e}")
    
    def search_by_process_number(self, process_number: str,
                               trf: Optional[str] = None,
                               preserve_raw_data: bool = False) -> Dict[str, Any]:
        """Pesquisa por número de processo"""
        try:
            self.logger.info(f"Pesquisando por número: {process_number}")
            
            result = self.search_engine.search_by_process_number(
                process_number=process_number,
                trf=trf,
                preserve_raw_data=preserve_raw_data
            )
            
            self.logger.info(f"Pesquisa por número concluída: {result.get('total', 0)} resultados")
            return result
            
        except Exception as e:
            self.logger.error(f"Erro na pesquisa por número: {e}")
            raise DataJudException(f"Erro na pesquisa: {e}")
    
    def advanced_search(self, filters: SearchFilters,
                        trf: Optional[str] = None,
                        size: int = 10,
                        from_offset: int = 0) -> Dict[str, Any]:
        """Pesquisa avançada com filtros"""
        try:
            self.logger.info("Executando pesquisa avançada")
            
            result = self.search_engine.advanced_search(
                filters=filters,
                trf=trf,
                size=size,
                from_offset=from_offset
            )
            
            self.logger.info(f"Pesquisa avançada concluída: {result.get('total', 0)} resultados")
            return result
            
        except Exception as e:
            self.logger.error(f"Erro na pesquisa avançada: {e}")
            raise DataJudException(f"Erro na pesquisa: {e}")
    
    def get_process_details(self, process_number: str, trf: str) -> Dict[str, Any]:
        """Obtém detalhes de um processo específico"""
        try:
            self.logger.info(f"Obtendo detalhes do processo: {process_number}")
            
            result = self.search_engine.get_process_details(
                process_number=process_number,
                trf=trf
            )
            
            return result
            
        except Exception as e:
            self.logger.error(f"Erro ao obter detalhes: {e}")
            raise DataJudException(f"Erro ao obter detalhes: {e}")
    
    def get_search_statistics(self, trf: Optional[str] = None) -> Dict[str, Any]:
        """Obtém estatísticas de pesquisa"""
        try:
            self.logger.info("Obtendo estatísticas de pesquisa")
            
            # Implementação básica de estatísticas
            stats = {
                'total_searches': 0,
                'successful_searches': 0,
                'failed_searches': 0,
                'avg_response_time': 0,
                'trf_distribution': {},
                'timestamp': datetime.now().isoformat()
            }
            
            return stats
            
        except Exception as e:
            self.logger.error(f"Erro ao obter estatísticas: {e}")
            raise DataJudException(f"Erro ao obter estatísticas: {e}")