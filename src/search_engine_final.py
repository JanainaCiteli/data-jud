# -*- coding: utf-8 -*-
"""
Motor de Pesquisa DataJud - Versão Final
Implementação otimizada para pesquisas na API do DataJud
"""
import logging
from typing import Dict, Any, List, Optional, Union
from datetime import datetime, date
import json
import re

class SearchFilters:
    """Filtros para pesquisa avançada"""
    
    def __init__(self):
        self.filters = {}
    
    def add_keywords(self, keywords: List[str]):
        """Adiciona palavras-chave"""
        self.filters['keywords'] = keywords
    
    def add_date_range(self, start_date: str, end_date: str):
        """Adiciona período"""
        self.filters['date_range'] = {
            'start': start_date,
            'end': end_date
        }
    
    def add_process_type(self, process_type: str):
        """Adiciona tipo de processo"""
        self.filters['process_type'] = process_type
    
    def add_judge(self, judge_name: str):
        """Adiciona magistrado"""
        self.filters['judge'] = judge_name
    
    def add_status(self, status: str):
        """Adiciona status"""
        self.filters['status'] = status
    
    def get_filters(self) -> Dict[str, Any]:
        """Retorna filtros"""
        return self.filters

class DataJudSearchEngine:
    """Motor de pesquisa otimizado para DataJud"""
    
    def __init__(self, client):
        """Inicializa o motor de pesquisa"""
        self.client = client
        self.logger = logging.getLogger(__name__)
    
    def search_by_keywords(self, keywords: List[str], trf: Optional[str] = None,
                          size: int = 10, from_offset: int = 0, preserve_raw_data: bool = False) -> Dict[str, Any]:
        """Pesquisa por palavras-chave"""
        try:
            self.logger.info(f"Pesquisando por palavras-chave: {keywords}")
            
            # Constrói query
            query = {
                "query": {
                    "multi_match": {
                        "query": " ".join(keywords),
                        "fields": [
                            "assuntos.nome", 
                            "classe.nome", 
                            "numeroProcesso"
                        ]
                    }
                },
                "size": size,
                "from": from_offset
            }
            
            # Executa pesquisa
            if trf:
                result = self.client.search(trf, query)
            else:
                result = self._search_all_trfs(query, preserve_raw_data)
            
            return self._process_search_response(result, preserve_raw_data)
            
        except Exception as e:
            self.logger.error(f"Erro na pesquisa por palavras-chave: {e}")
            return {
                'total': 0,
                'hits': [],
                'success': False,
                'error': str(e)
            }
    
    def search_by_date_range(self, start_date: str, end_date: str,
                            trf: Optional[str] = None,
                            size: int = 10, from_offset: int = 0) -> Dict[str, Any]:
        """Pesquisa por período"""
        try:
            self.logger.info(f"Pesquisando por período: {start_date} a {end_date}")
            
            # Constrói query
            query = {
                "query": {
                    "range": {
                        "dataDistribuicao": {
                            "gte": start_date,
                            "lte": end_date
                        }
                    }
                },
                "size": size,
                "from": from_offset
            }
            
            # Executa pesquisa
            if trf:
                result = self.client.search(trf, query)
            else:
                result = self._search_all_trfs(query, False)
            
            return self._process_search_response(result)
            
        except Exception as e:
            self.logger.error(f"Erro na pesquisa por período: {e}")
            return {
                'total': 0,
                'hits': [],
                'success': False,
                'error': str(e)
            }
    
    def search_by_judge(self, judge_name: str, trf: Optional[str] = None,
                       size: int = 10, from_offset: int = 0) -> Dict[str, Any]:
        """Pesquisa por magistrado"""
        try:
            self.logger.info(f"Pesquisando por magistrado: {judge_name}")
            
            # Constrói query
            query = {
                "query": {
                    "match": {
                        "orgaoJulgador.nome": judge_name
                    }
                },
                "size": size,
                "from": from_offset
            }
            
            # Executa pesquisa
            if trf:
                result = self.client.search(trf, query)
            else:
                result = self._search_all_trfs(query, False)
            
            return self._process_search_response(result)
            
        except Exception as e:
            self.logger.error(f"Erro na pesquisa por magistrado: {e}")
            return {
                'total': 0,
                'hits': [],
                'success': False,
                'error': str(e)
            }
    
    def search_by_process_type(self, process_type: str, trf: Optional[str] = None,
                              size: int = 10, from_offset: int = 0) -> Dict[str, Any]:
        """Pesquisa por tipo de processo"""
        try:
            self.logger.info(f"Pesquisando por tipo: {process_type}")
            
            # Constrói query
            query = {
                "query": {
                    "match": {
                        "classe.nome": process_type
                    }
                },
                "size": size,
                "from": from_offset
            }
            
            # Executa pesquisa
            if trf:
                result = self.client.search(trf, query)
            else:
                result = self._search_all_trfs(query, False)
            
            return self._process_search_response(result)
            
        except Exception as e:
            self.logger.error(f"Erro na pesquisa por tipo: {e}")
            return {
                'total': 0,
                'hits': [],
                'success': False,
                'error': str(e)
            }
    
    def search_in_complementos_tabelados(self, search_term: str, trf: Optional[str] = None,
                                        size: int = 10, from_offset: int = 0, 
                                        preserve_raw_data: bool = False) -> Dict[str, Any]:
        """Pesquisa especificamente nos complementosTabelados dos movimentos"""
        try:
            self.logger.info(f"Pesquisando nos complementosTabelados: {search_term}")
            
            # Constrói query simplificada para complementosTabelados
            query = {
                "query": {
                    "multi_match": {
                        "query": search_term,
                        "fields": [
                            "assuntos.nome", 
                            "classe.nome", 
                            "numeroProcesso",
                            "movimentos.nome",
                            "movimentos.complementosTabelados.descricao",
                            "movimentos.complementosTabelados.nome",
                            "movimentos.complementosTabelados.valor"
                        ]
                    }
                },
                "size": size,
                "from": from_offset
            }
            
            # Executa pesquisa
            if trf:
                result = self.client.search(trf, query)
            else:
                result = self._search_all_trfs(query, preserve_raw_data)
            
            return self._process_search_response(result, preserve_raw_data)
            
        except Exception as e:
            self.logger.error(f"Erro na pesquisa nos complementosTabelados: {e}")
            return {
                'total': 0,
                'hits': [],
                'success': False,
                'error': str(e)
            }
    
    def search_by_process_number(self, process_number: str,
                               trf: Optional[str] = None,
                               preserve_raw_data: bool = False) -> Dict[str, Any]:
        """Pesquisa por número de processo"""
        try:
            self.logger.info(f"Pesquisando por número: {process_number}")
            
            # Constrói query
            query = {
                "query": {
                    "term": {
                        "numeroProcesso": process_number
                    }
                },
                "size": 1
            }
            
            # Executa pesquisa
            if trf:
                result = self.client.search(trf, query)
            else:
                result = self._search_all_trfs(query, preserve_raw_data)
            
            return self._process_search_response(result, preserve_raw_data)
            
        except Exception as e:
            self.logger.error(f"Erro na pesquisa por número: {e}")
            return {
                'total': 0,
                'hits': [],
                'success': False,
                'error': str(e)
            }
    
    def advanced_search(self, filters: SearchFilters, trf: Optional[str] = None,
                       size: int = 10, from_offset: int = 0) -> Dict[str, Any]:
        """Pesquisa avançada com filtros"""
        try:
            self.logger.info("Executando pesquisa avançada")
            
            # Constrói query complexa
            query = {"query": {"bool": {"must": []}}}
            
            # Adiciona filtros
            filter_data = filters.get_filters()
            
            if 'keywords' in filter_data:
                query["query"]["bool"]["must"].append({
                    "multi_match": {
                        "query": " ".join(filter_data['keywords']),
                        "fields": [
                            "assuntos.nome", 
                            "classe.nome", 
                            "numeroProcesso"
                        ]
                    }
                })
            
            if 'date_range' in filter_data:
                query["query"]["bool"]["must"].append({
                    "range": {
                        "dataDistribuicao": {
                            "gte": filter_data['date_range']['start'],
                            "lte": filter_data['date_range']['end']
                        }
                    }
                })
            
            if 'process_type' in filter_data:
                query["query"]["bool"]["must"].append({
                    "match": {
                        "classe.nome": filter_data['process_type']
                    }
                })
            
            if 'judge' in filter_data:
                query["query"]["bool"]["must"].append({
                    "match": {
                        "orgaoJulgador.nome": filter_data['judge']
                    }
                })
            
            query["size"] = size
            query["from"] = from_offset
            
            # Executa pesquisa
            if trf:
                result = self.client.search(trf, query)
            else:
                result = self._search_all_trfs(query, False)
            
            return self._process_search_response(result)
            
        except Exception as e:
            self.logger.error(f"Erro na pesquisa avançada: {e}")
            return {
                'total': 0,
                'hits': [],
                'success': False,
                'error': str(e)
            }
    
    def get_process_details(self, process_number: str, trf: str) -> Dict[str, Any]:
        """Obtém detalhes de um processo específico"""
        try:
            self.logger.info(f"Obtendo detalhes do processo: {process_number}")
            
            # Constrói query para busca específica
            query = {
                "query": {
                    "term": {
                        "numeroProcesso": process_number
                    }
                },
                "size": 1
            }
            
            result = self.client.search(trf, query)
            processed = self._process_search_response(result)
            
            if processed['hits']:
                return processed['hits'][0]
            else:
                return {'error': 'Processo não encontrado'}
                
        except Exception as e:
            self.logger.error(f"Erro ao obter detalhes: {e}")
            return {'error': str(e)}
    
    def _search_all_trfs(self, query: Dict[str, Any], preserve_raw_data: bool = False) -> Dict[str, Any]:
        """Pesquisa em todos os TRFs"""
        try:
            all_results = []
            total_count = 0
            
            # Lista de TRFs disponíveis
            trfs = ['trf1', 'trf2', 'trf3', 'trf4', 'trf5', 'trf6']
            
            for trf in trfs:
                try:
                    self.logger.info(f"Pesquisando em {trf.upper()} com {query.get('size', 10)} resultados")
                    result = self.client.search(trf, query)
                    
                    self.logger.debug(f"Resultado de {trf}: {type(result)} - {result}")
                    
                    # Verifica se result é um dicionário
                    if isinstance(result, dict):
                        processed = self._process_search_response(result, preserve_raw_data)
                        
                        if processed.get('success', False):
                            all_results.extend(processed.get('hits', []))
                            total_count += processed.get('total', 0)
                            self.logger.info(f"Pesquisa em {trf.upper()} concluída: {processed.get('total', 0)} resultados")
                    else:
                        self.logger.warning(f"Resultado inválido de {trf}: {type(result)}")
                        # Se result é uma lista, processa diretamente
                        if isinstance(result, list):
                            all_results.extend(result)
                            total_count += len(result)
                    
                except Exception as e:
                    self.logger.warning(f"Erro ao pesquisar em {trf}: {e}")
                    continue
            
            return {
                'total': total_count,
                'hits': all_results,
                'success': True
            }
            
        except Exception as e:
            self.logger.error(f"Erro na pesquisa em todos os TRFs: {e}")
            return {
                'total': 0,
                'hits': [],
                'success': False,
                'error': str(e)
            }
    
    def _process_search_response(self, response: Dict[str, Any], preserve_raw_data: bool = False) -> Dict[str, Any]:
        """Processa resposta da API"""
        try:
            self.logger.debug(f"Processando resposta: {type(response)} - {response}")
            
            # Verifica se response é uma lista (resposta direta da API)
            if isinstance(response, list):
                self.logger.warning("Resposta é uma lista, processando diretamente")
                processed_hits = []
                for item in response:
                    if isinstance(item, dict):
                        processed_hit = self._process_single_hit(item, preserve_raw_data)
                        processed_hits.append(processed_hit)
                    else:
                        processed_hits.append(item)
                
                return {
                    'total': len(processed_hits),
                    'hits': processed_hits,
                    'success': True
                }
            
            # Verifica se response é um dicionário
            if not isinstance(response, dict):
                self.logger.warning(f"Resposta não é dicionário nem lista: {type(response)}")
                return {
                    'total': 0,
                    'hits': [],
                    'success': False,
                    'error': f'Resposta inválida: {type(response)}'
                }
            
            # Processa resposta estruturada
            hits = response.get('hits', {})
            
            # Verifica se hits é uma lista (estrutura diferente)
            if isinstance(hits, list):
                self.logger.warning("Hits é uma lista, processando diretamente")
                processed_hits = []
                for hit in hits:
                    if isinstance(hit, dict):
                        # Processa cada hit da lista
                        processed_hit = self._process_single_hit(hit, preserve_raw_data)
                        processed_hits.append(processed_hit)
                    else:
                        processed_hits.append(hit)
                
                return {
                    'total': len(processed_hits),
                    'hits': processed_hits,
                    'success': True
                }
            
            # Processa hits como dicionário
            total = hits.get('total', {})
            
            if isinstance(total, dict):
                total_count = total.get('value', 0)
            else:
                total_count = total
            
            processed_hits = []
            for hit in hits.get('hits', []):
                source = hit.get('_source', {})
                
                # Processamento dos dados do hit
                
                # Extrai número do processo com fallbacks
                numero_processo = source.get('numeroProcesso', '')
                if not numero_processo or numero_processo == 'N/A':
                    # Tenta outros campos possíveis
                    numero_processo = source.get('numero_processo', source.get('processo', ''))
                
                processed_hit = {
                    'numero_processo': numero_processo if numero_processo else 'N/A',
                    'assunto': self._extract_assunto(source),
                    'classe_judicial': self._extract_classe(source),
                    'magistrado': self._extract_magistrado(source),
                    'data_distribuicao': self._extract_date_field(source, ['dataDistribuicao', 'data_distribuicao', 'dataDistribuicao', 'dtDistribuicao']),
                    'data_autuacao': self._extract_date_field(source, ['dataAutuacao', 'data_autuacao', 'dataAutuacao', 'dtAutuacao']),
                    'valor_causa': self._extract_value_field(source, ['valorCausa', 'valor_causa', 'vlrCausa', 'valor']),
                    'status': self._extract_status_field(source),
                    'score': hit.get('_score', 0),
                    'trf': self._extract_trf_from_source(source),
                    'ano_processo': self._extract_year_from_process(source),
                    'informacoes_extras': self._extract_extra_info(source),
                    'mais_informacoes': self._extract_mais_informacoes(source),
                    'partes_processo': self._extract_partes_processo(source)
                }
                
                # Preserva dados brutos se solicitado (para extração de participantes)
                if preserve_raw_data:
                    processed_hit['_raw_source'] = source
                processed_hits.append(processed_hit)
            
            return {
                'total': total_count,
                'hits': processed_hits,
                'success': True
            }
            
        except Exception as e:
            self.logger.error(f"Erro ao processar resposta: {e}")
            import traceback
            self.logger.error(f"Traceback: {traceback.format_exc()}")
            return {
                'total': 0,
                'hits': [],
                'success': False,
                'error': str(e)
            }
    
    def _process_single_hit(self, hit: Dict[str, Any], preserve_raw_data: bool = False) -> Dict[str, Any]:
        """Processa um único hit"""
        try:
            # Verifica se o hit já está processado (tem campos como numero_processo)
            if 'numero_processo' in hit:
                # Hit já está processado, apenas preserva dados brutos se necessário
                processed_hit = hit.copy()
                
                if preserve_raw_data and '_raw_source' not in processed_hit:
                    # Se precisa preservar dados brutos mas não tem, usa o próprio hit
                    processed_hit['_raw_source'] = hit
                
                return processed_hit
            
            # Hit não está processado, precisa processar
            # Verifica se o hit tem _source (formato Elasticsearch)
            if '_source' in hit:
                source = hit['_source']
            else:
                # Se não tem _source, usa o próprio hit como source
                source = hit
            
            # Extrai número do processo com fallbacks
            numero_processo = source.get('numeroProcesso', '')
            if not numero_processo or numero_processo == 'N/A':
                # Tenta outros campos possíveis
                numero_processo = source.get('numero_processo', source.get('processo', ''))
            
            processed_hit = {
                'numero_processo': numero_processo if numero_processo else 'N/A',
                'assunto': self._extract_assunto(source),
                'classe_judicial': self._extract_classe(source),
                'magistrado': self._extract_magistrado(source),
                'data_distribuicao': self._extract_date_field(source, ['dataDistribuicao', 'data_distribuicao', 'dataDistribuicao', 'dtDistribuicao']),
                'data_autuacao': self._extract_date_field(source, ['dataAutuacao', 'data_autuacao', 'dataAutuacao', 'dtAutuacao']),
                'valor_causa': self._extract_value_field(source, ['valorCausa', 'valor_causa', 'vlrCausa', 'valor']),
                'status': self._extract_status_field(source),
                'score': hit.get('_score', 0),
                'trf': self._extract_trf_from_source(source),
                'ano_processo': self._extract_year_from_process(source),
                'informacoes_extras': self._extract_extra_info(source),
                'mais_informacoes': self._extract_mais_informacoes(source),
                'partes_processo': self._extract_partes_processo(source)
            }
            
            # Preserva dados brutos se solicitado (para extração de participantes)
            if preserve_raw_data:
                processed_hit['_raw_source'] = source
            
            return processed_hit
            
        except Exception as e:
            self.logger.error(f"Erro ao processar hit: {e}")
            return hit  # Retorna o hit original em caso de erro
    
    def _extract_assunto(self, source: Dict[str, Any]) -> str:
        """Extrai assunto do processo"""
        try:
            assuntos = source.get('assuntos', [])
            if assuntos and len(assuntos) > 0:
                if isinstance(assuntos[0], dict):
                    return assuntos[0].get('nome', 'N/A')
                else:
                    return str(assuntos[0])
            return 'N/A'
        except Exception as e:
            self.logger.warning(f"Erro ao extrair assunto: {e}")
            return 'N/A'
    
    def _extract_classe(self, source: Dict[str, Any]) -> str:
        """Extrai classe judicial"""
        try:
            classe = source.get('classe', {})
            if isinstance(classe, dict):
                return classe.get('nome', 'N/A')
            else:
                return str(classe)
        except Exception as e:
            self.logger.warning(f"Erro ao extrair classe: {e}")
            return 'N/A'
    
    def _extract_magistrado(self, source: Dict[str, Any]) -> str:
        """Extrai magistrado"""
        try:
            orgao = source.get('orgaoJulgador', {})
            if isinstance(orgao, dict):
                return orgao.get('nome', 'N/A')
            else:
                return str(orgao)
        except Exception as e:
            self.logger.warning(f"Erro ao extrair magistrado: {e}")
            return 'N/A'
    
    def _extract_trf_from_source(self, source: Dict[str, Any]) -> str:
        """Extrai TRF do número do processo baseado na numeração CNJ"""
        numero = source.get('numeroProcesso', '')
        
        # Remove pontos e hífens se existirem
        numero_limpo = numero.replace('.', '').replace('-', '')
        
        # Verifica se o número tem pelo menos 20 dígitos (padrão CNJ)
        if len(numero_limpo) < 20:
            return 'N/A'
        
        # Extrai os dígitos do tribunal (posições 15-18, considerando 0-indexed)
        # Formato CNJ: NNNNNNN-DD.AAAA.J.TR.OOOO
        # Onde TR são os dígitos do tribunal
        try:
            # Pega os dígitos 15-18 (TR) - posições 14-17 (0-indexed)
            tribunal_digits = numero_limpo[14:18]
            
            # Extrai os primeiros dois dígitos do tribunal (TR)
            tr_digits = tribunal_digits[:2]
            
            # Mapeia os dígitos do tribunal para TRF
            if tr_digits == '01':
                return 'TRF1'
            elif tr_digits == '02':
                return 'TRF2'
            elif tr_digits == '03':
                return 'TRF3'
            elif tr_digits == '04':
                return 'TRF4'
            elif tr_digits == '05':
                return 'TRF5'
            elif tr_digits == '06':
                return 'TRF6'
            else:
                return 'N/A'
        except (IndexError, ValueError):
            return 'N/A'
    
    def _extract_date_field(self, source: Dict[str, Any], field_names: List[str]) -> str:
        """Extrai campo de data tentando diferentes nomes e formatos"""
        # Primeiro tenta os nomes específicos
        for field_name in field_names:
            value = source.get(field_name)
            if value and value != 'N/A' and value != '' and value is not None:
                try:
                    if isinstance(value, str) and len(value) > 0:
                        # Formata a data se estiver em formato ISO
                        return self._format_date(value)
                    elif isinstance(value, (int, float)) and value > 0:
                        # Se for timestamp, converte
                        from datetime import datetime
                        return datetime.fromtimestamp(value).strftime('%d/%m/%Y')
                except:
                    pass
        
        # Se não encontrou, tenta buscar por padrões de data em todos os campos
        for key, value in source.items():
            if isinstance(value, str) and value:
                # Verifica se parece com uma data (formato YYYY-MM-DD ou DD/MM/YYYY)
                import re
                if re.match(r'^\d{4}-\d{2}-\d{2}$', value) or re.match(r'^\d{2}/\d{2}/\d{4}$', value):
                    return self._format_date(value)
                # Verifica se contém palavras relacionadas a data
                if any(word in key.lower() for word in ['data', 'date', 'distribuicao', 'autuacao', 'dt']):
                    return self._format_date(value)
        
        return 'N/A'
    
    def _format_date(self, date_str: str) -> str:
        """Formata data para exibição amigável"""
        try:
            from datetime import datetime
            # Tenta diferentes formatos de entrada
            formats = [
                '%Y-%m-%dT%H:%M:%S.%fZ',
                '%Y-%m-%dT%H:%M:%SZ',
                '%Y-%m-%d',
                '%d/%m/%Y',
                '%Y-%m-%d %H:%M:%S'
            ]
            
            for fmt in formats:
                try:
                    dt = datetime.strptime(date_str, fmt)
                    return dt.strftime('%d/%m/%Y')
                except:
                    continue
            
            # Se não conseguiu formatar, retorna como está
            return date_str
        except:
            return date_str
    
    def _extract_value_field(self, source: Dict[str, Any], field_names: List[str]) -> str:
        """Extrai campo de valor tentando diferentes nomes"""
        for field_name in field_names:
            value = source.get(field_name)
            if value and value != 'N/A' and value != '' and value is not None:
                try:
                    if isinstance(value, (int, float)) and value > 0:
                        return f"R$ {value:,.2f}".replace(',', 'X').replace('.', ',').replace('X', '.')
                    elif isinstance(value, str) and value.strip():
                        return value
                except:
                    pass
        return 'N/A'
    
    def _extract_status_field(self, source: Dict[str, Any]) -> str:
        """Extrai campo de status tentando diferentes nomes"""
        status_fields = ['situacao', 'status', 'situacaoProcesso', 'estado', 'fase']
        for field_name in status_fields:
            value = source.get(field_name)
            if value and value != 'N/A' and value != '' and value is not None:
                return str(value)
        return 'N/A'
    
    def _extract_year_from_process(self, source: Dict[str, Any]) -> str:
        """Extrai ano do número do processo"""
        numero = source.get('numeroProcesso', '')
        if numero and len(numero) >= 4:
            # Tenta extrair ano do número do processo (geralmente nos primeiros 4 dígitos)
            try:
                # Para processos federais, o ano geralmente está no formato AAAA
                if len(numero) >= 4:
                    year_part = numero[:4]
                    if year_part.isdigit() and 1990 <= int(year_part) <= 2030:
                        return year_part
            except:
                pass
        return 'N/A'
    
    def _extract_extra_info(self, source: Dict[str, Any]) -> str:
        """Extrai informações extras úteis"""
        extra_info = []
        
        # Tenta extrair informações de órgão julgador
        orgao = source.get('orgaoJulgador', source.get('orgao_julgador', ''))
        if orgao and orgao != 'N/A':
            extra_info.append(f"Órgão: {orgao}")
        
        # Tenta extrair informações de classe
        classe = source.get('classeJudicial', source.get('classe_judicial', ''))
        if classe and classe != 'N/A':
            extra_info.append(f"Classe: {classe}")
        
        # Tenta extrair informações de assunto
        assunto = source.get('assunto', '')
        if assunto and assunto != 'N/A' and len(assunto) > 10:
            extra_info.append(f"Assunto: {assunto[:50]}...")
        
        return " | ".join(extra_info) if extra_info else 'N/A'
    
    def _extract_mais_informacoes(self, source: Dict[str, Any]) -> str:
        """Extrai mais informações do processo - foco em EXEQUENTES de precatórios"""
        credor_info = []
        
        # 1. Busca específica por EXEQUENTES (participantes em precatórios)
        exequentes = self._extract_exequentes(source)
        if exequentes:
            credor_info.extend(exequentes)
        
        # 2. Campos específicos para participantes/beneficiários em precatórios
        if not credor_info:
            credor_fields = [
                'credor', 'credores', 'creditor', 'creditors',
                'beneficiario', 'beneficiarios', 'favorecido', 'favorecidos',
                'autor', 'autores', 'requerente', 'requerentes',
                'poloAtivo', 'polo_ativo', 'parteAtiva', 'parte_ativa'
            ]
            
            for field in credor_fields:
                value = source.get(field)
                if value and value != 'N/A' and value != '' and value is not None:
                    if isinstance(value, list):
                        for item in value:
                            if isinstance(item, dict):
                                nome = item.get('nome', item.get('name', str(item)))
                                if nome and nome != 'N/A' and self._is_valid_creditor_name(nome):
                                    credor_info.append(nome)
                            elif isinstance(item, str) and item.strip() and self._is_valid_creditor_name(item):
                                credor_info.append(item)
                    elif isinstance(value, dict):
                        nome = value.get('nome', value.get('name', str(value)))
                        if nome and nome != 'N/A' and self._is_valid_creditor_name(nome):
                            credor_info.append(nome)
                    elif isinstance(value, str) and value.strip() and self._is_valid_creditor_name(value):
                        credor_info.append(value)
        
        # 3. Busca em campos de partes processuais (foco em polo ativo)
        if not credor_info:
            partes_fields = ['partes', 'partesProcesso', 'partes_processo', 'movimentacoes']
            for field in partes_fields:
                value = source.get(field)
                if value:
                    if isinstance(value, list):
                        for item in value:
                            if isinstance(item, dict):
                                # Procura por informações de participantes nas partes
                                for key, val in item.items():
                                    if isinstance(val, str) and self._is_valid_creditor_name(val):
                                        if any(word in key.lower() for word in ['nome', 'name', 'credor', 'autor', 'pessoa']):
                                            credor_info.append(val)
                    elif isinstance(value, dict):
                        for key, val in value.items():
                            if isinstance(val, str) and self._is_valid_creditor_name(val):
                                if any(word in key.lower() for word in ['nome', 'name', 'credor', 'autor', 'pessoa']):
                                    credor_info.append(val)
        
        # 4. Busca em movimentações processuais (última tentativa)
        if not credor_info:
            movimentacoes = source.get('movimentacoes', [])
            if isinstance(movimentacoes, list):
                for mov in movimentacoes:
                    if isinstance(mov, dict):
                        texto = mov.get('texto', '')
                        if texto and self._extract_creditor_from_text(texto):
                            credor_info.append(self._extract_creditor_from_text(texto))
        
        # 5. Análise do assunto para precatórios
        if not credor_info:
            assunto = source.get('assunto', '')
            if assunto and 'precatório' in assunto.lower():
                credor_from_assunto = self._extract_creditor_from_assunto(assunto)
                if credor_from_assunto:
                    credor_info.append(credor_from_assunto)
        
        # 6. Busca mais ampla em todos os campos (fallback)
        if not credor_info:
            for key, value in source.items():
                if isinstance(value, str) and self._is_valid_creditor_name(value):
                    # Verifica se o campo pode conter informações de participantes
                    if any(word in key.lower() for word in ['nome', 'name', 'credor', 'autor', 'pessoa', 'parte']):
                        credor_info.append(f"{key}: {value}")
                elif isinstance(value, dict):
                    for sub_key, sub_value in value.items():
                        if isinstance(sub_value, str) and self._is_valid_creditor_name(sub_value):
                            if any(word in sub_key.lower() for word in ['nome', 'name', 'credor', 'autor', 'pessoa']):
                                credor_info.append(f"{sub_key}: {sub_value}")
        
        return " | ".join(credor_info) if credor_info else 'N/A'
    
    def _extract_exequentes(self, source: Dict[str, Any]) -> List[str]:
        """Extrai EXEQUENTES (participantes) de processos de precatório"""
        exequentes = []
        
        # Debug: Log dos campos disponíveis
        self.logger.debug(f"Campos disponíveis para EXEQUENTES: {list(source.keys())}")
        
        # 1. Busca específica em MOVIMENTOS (conforme estrutura da API)
        movimentos = source.get('movimentos', [])
        if movimentos and isinstance(movimentos, list):
            self.logger.debug(f"Analisando {len(movimentos)} movimentos")
            for movimento in movimentos:
                if isinstance(movimento, dict):
                    # Busca em complementosTabelados
                    complementos = movimento.get('complementosTabelados', [])
                    if complementos and isinstance(complementos, list):
                        for complemento in complementos:
                            if isinstance(complemento, dict):
                                # Verifica se é informação de EXEQUENTE
                                exequente_info = self._extract_exequente_from_complemento(complemento)
                                if exequente_info:
                                    exequentes.extend(exequente_info)
                    
                    # Busca no nome do movimento
                    nome_movimento = movimento.get('nome', '')
                    if nome_movimento and 'exequente' in nome_movimento.lower():
                        exequente_info = self._extract_exequente_from_text(nome_movimento)
                        if exequente_info:
                            exequentes.extend(exequente_info)
        
        # 2. Busca em campos que podem conter informações de participantes
        participant_fields = [
            'participantes', 'participants', 'partes', 'parties',
            'movimentacoes', 'movements', 'historico', 'history',
            'dadosProcesso', 'processData', 'dados', 'data'
        ]
        
        for field in participant_fields:
            value = source.get(field)
            if value:
                self.logger.debug(f"Analisando campo {field}: {type(value)}")
                if isinstance(value, list):
                    for item in value:
                        if isinstance(item, dict):
                            # Procura por EXEQUENTES no item
                            exequente_info = self._find_exequente_in_dict(item)
                            if exequente_info:
                                exequentes.extend(exequente_info)
                        elif isinstance(item, str):
                            # Procura por padrões de EXEQUENTES no texto
                            exequente_info = self._extract_exequente_from_text(item)
                            if exequente_info:
                                exequentes.extend(exequente_info)
                elif isinstance(value, dict):
                    exequente_info = self._find_exequente_in_dict(value)
                    if exequente_info:
                        exequentes.extend(exequente_info)
                elif isinstance(value, str):
                    exequente_info = self._extract_exequente_from_text(value)
                    if exequente_info:
                        exequentes.extend(exequente_info)
        
        # 3. Busca recursiva em todos os campos
        for key, value in source.items():
            if isinstance(value, dict):
                exequente_info = self._find_exequente_in_dict(value)
                if exequente_info:
                    exequentes.extend(exequente_info)
            elif isinstance(value, str) and len(value) > 50:  # Textos longos podem conter informações
                exequente_info = self._extract_exequente_from_text(value)
                if exequente_info:
                    exequentes.extend(exequente_info)
        
        self.logger.debug(f"EXEQUENTES encontrados: {exequentes}")
        return exequentes
    
    def _extract_exequente_from_complemento(self, complemento: Dict[str, Any]) -> List[str]:
        """Extrai EXEQUENTES de complementos tabelados"""
        exequentes = []
        
        # Verifica se o complemento contém informações de EXEQUENTE
        descricao = complemento.get('descricao', '')
        nome = complemento.get('nome', '')
        valor = complemento.get('valor', '')
        
        # Busca por padrões de EXEQUENTE
        if descricao and 'exequente' in descricao.lower():
            exequente_info = self._extract_exequente_from_text(descricao)
            if exequente_info:
                exequentes.extend(exequente_info)
        
        if nome and 'exequente' in nome.lower():
            exequente_info = self._extract_exequente_from_text(nome)
            if exequente_info:
                exequentes.extend(exequente_info)
        
        # Busca por CPF nos valores
        if valor and isinstance(valor, str) and 'cpf:' in valor.lower():
            exequente_info = self._extract_exequente_from_text(valor)
            if exequente_info:
                exequentes.extend(exequente_info)
        
        return exequentes
    
    def _find_exequente_in_dict(self, data: Dict[str, Any]) -> List[str]:
        """Procura por EXEQUENTES em um dicionário"""
        exequentes = []
        
        for key, value in data.items():
            if isinstance(value, str):
                # Verifica se o campo contém informações de EXEQUENTE
                if any(word in key.lower() for word in ['exequente', 'credor', 'autor', 'participante', 'parte']):
                    if 'exequente' in value.lower() or 'cpf:' in value.lower():
                        exequentes.append(value)
                elif 'exequente' in value.lower() and 'cpf:' in value.lower():
                    exequentes.append(value)
            elif isinstance(value, dict):
                # Busca recursiva
                sub_exequentes = self._find_exequente_in_dict(value)
                if sub_exequentes:
                    exequentes.extend(sub_exequentes)
            elif isinstance(value, list):
                for item in value:
                    if isinstance(item, dict):
                        sub_exequentes = self._find_exequente_in_dict(item)
                        if sub_exequentes:
                            exequentes.extend(sub_exequentes)
                    elif isinstance(item, str) and 'exequente' in item.lower():
                        exequentes.append(item)
        
        return exequentes
    
    def _extract_exequente_from_text(self, text: str) -> List[str]:
        """Extrai EXEQUENTES de texto usando regex"""
        if not text or len(text) < 10:
            return []
        
        exequentes = []
        
        # Padrão para EXEQUENTES: NOME - CPF: XXX.XXX.XXX-XX (EXEQUENTE)
        pattern = r'([A-ZÁÊÇÕ][A-ZÁÊÇÕ\s]+?)\s*-\s*CPF:\s*(\d{3}\.\d{3}\.\d{3}-\d{2})\s*\(EXEQUENTE\)'
        matches = re.findall(pattern, text, re.IGNORECASE)
        
        for nome, cpf in matches:
            exequente = f"{nome.strip()} - CPF: {cpf} (EXEQUENTE)"
            exequentes.append(exequente)
        
        # Padrão alternativo: EXEQUENTE seguido de nome e CPF
        pattern2 = r'EXEQUENTE[:\s]+([A-ZÁÊÇÕ][A-ZÁÊÇÕ\s]+?)\s*-\s*CPF:\s*(\d{3}\.\d{3}\.\d{3}-\d{2})'
        matches2 = re.findall(pattern2, text, re.IGNORECASE)
        
        for nome, cpf in matches2:
            exequente = f"{nome.strip()} - CPF: {cpf} (EXEQUENTE)"
            exequentes.append(exequente)
        
        # Padrão mais flexível: qualquer texto que contenha EXEQUENTE e CPF
        if not exequentes:
            pattern3 = r'([A-ZÁÊÇÕ][A-ZÁÊÇÕ\s]+?)\s*-\s*CPF:\s*(\d{3}\.\d{3}\.\d{3}-\d{2})\s*\(EXEQUENTE\)'
            matches3 = re.findall(pattern3, text, re.IGNORECASE)
            
            for nome, cpf in matches3:
                exequente = f"{nome.strip()} - CPF: {cpf} (EXEQUENTE)"
                exequentes.append(exequente)
        
        # Busca por qualquer ocorrência de EXEQUENTE no texto
        if not exequentes and 'exequente' in text.lower():
            # Extrai linhas que contenham EXEQUENTE
            lines = text.split('\n')
            for line in lines:
                if 'exequente' in line.lower() and 'cpf:' in line.lower():
                    exequentes.append(line.strip())
        
        return exequentes
    
    def _is_valid_creditor_name(self, name: str) -> bool:
        """Verifica se o nome é válido para um credor"""
        if not name or len(name.strip()) < 3:
            return False
        
        name_lower = name.lower()
        
        # Filtra termos que não são nomes de pessoas
        invalid_terms = [
            'eletrônico', 'digital', 'sistema', 'processo', 'sentença', 
            'fazenda', 'pública', 'união', 'estado', 'município',
            'tribunal', 'justiça', 'federal', 'recurso', 'apelação',
            'agrav', 'embargos', 'habeas', 'mandado', 'segurança',
            'execução', 'cautelar', 'liminar', 'tutela', 'antecipada',
            'n/a', 'null', 'undefined', 'nome', 'credor', 'autor',
            'manaus', 'belém', 'brasília', 'rio', 'são paulo', 'salvador',
            'recife', 'fortaleza', 'porto alegre', 'curitiba', 'goiânia',
            'campo grande', 'cuiabá', 'belo horizonte', 'vitória',
            'florianópolis', 'aracaju', 'maceió', 'joão pessoa', 'natal',
            'teresina', 'são luís', 'macapá', 'boa vista', 'rio branco',
            'palmas', 'distrito federal', 'amazonas', 'pará', 'rondônia',
            'acre', 'roraima', 'amapá', 'tocantins', 'maranhão',
            'piauí', 'ceará', 'rio grande do norte', 'paraíba',
            'pernambuco', 'alagoas', 'sergipe', 'bahia', 'minas gerais',
            'espírito santo', 'rio de janeiro', 'são paulo', 'paraná',
            'santa catarina', 'rio grande do sul', 'mato grosso do sul',
            'mato grosso', 'goiás', '1ª', '2ª', '3ª', '4ª', '5ª', '6ª',
            'região', 'vara', 'juízo', 'órgão', 'código', 'municipio',
            'ibge', 'codigo', 'trf1', 'trf2', 'trf3', 'trf4', 'trf5', 'trf6'
        ]
        
        if any(term in name_lower for term in invalid_terms):
            return False
        
        # Deve conter pelo menos uma letra
        if not any(c.isalpha() for c in name):
            return False
        
        # Não deve ser apenas números
        if name.isdigit():
            return False
        
        # Tamanho razoável para um nome
        if len(name) < 5 or len(name) > 150:
            return False
        
        # Não deve conter apenas números e hífens (como códigos)
        if re.match(r'^[\d\-\s]+$', name):
            return False
        
        # Deve parecer com um nome de pessoa (contém espaços ou é um nome composto)
        if not re.search(r'[a-zA-Z]{3,}', name):
            return False
        
        return True
    
    def _extract_creditor_from_text(self, text: str) -> str:
        """Extrai credor de texto de movimentação"""
        if not text:
            return None
        
        # Padrões comuns para identificar participantes
        patterns = [
            r'credor[:\s]+([^,\n]+)',
            r'autor[:\s]+([^,\n]+)',
            r'requerente[:\s]+([^,\n]+)',
            r'beneficiário[:\s]+([^,\n]+)',
            r'favorecido[:\s]+([^,\n]+)'
        ]
        
        import re
        for pattern in patterns:
            match = re.search(pattern, text, re.IGNORECASE)
            if match:
                creditor = match.group(1).strip()
                if self._is_valid_creditor_name(creditor):
                    return creditor
        
        return None
    
    def _extract_creditor_from_assunto(self, assunto: str) -> str:
        """Extrai credor do assunto do processo"""
        if not assunto:
            return None
        
        # Para precatórios, tenta extrair o credor do assunto
        if 'precatório' in assunto.lower():
            # Padrão: "Precatório de [Nome] contra [Réu]"
            if 'contra' in assunto.lower():
                partes = assunto.split('contra')
                if len(partes) > 1:
                    credor_part = partes[0].replace('precatório', '').replace('de', '').strip()
                    if self._is_valid_creditor_name(credor_part):
                        return credor_part
            
            # Padrão: "Precatório - [Nome]"
            if ' - ' in assunto:
                partes = assunto.split(' - ')
                if len(partes) > 1:
                    credor_part = partes[1].strip()
                    if self._is_valid_creditor_name(credor_part):
                        return credor_part
        
        return None
    
    def _extract_partes_processo(self, source: Dict[str, Any]) -> str:
        """Extrai informações das partes do processo"""
        partes_info = []
        
        # Campos comuns para partes processuais
        partes_fields = [
            'partes', 'partesProcesso', 'partes_processo',
            'poloAtivo', 'polo_ativo', 'poloPassivo', 'polo_passivo',
            'autor', 'autores', 'reu', 'reus', 'requerido', 'requeridos',
            'advogado', 'advogados', 'representante', 'representantes',
            'procurador', 'procuradores'
        ]
        
        for field in partes_fields:
            value = source.get(field)
            if value and value != 'N/A' and value != '' and value is not None:
                if isinstance(value, list):
                    for item in value:
                        if isinstance(item, dict):
                            nome = item.get('nome', item.get('name', str(item)))
                            if nome and nome != 'N/A':
                                partes_info.append(f"{field}: {nome}")
                        elif isinstance(item, str) and item.strip():
                            partes_info.append(f"{field}: {item}")
                elif isinstance(value, dict):
                    nome = value.get('nome', value.get('name', str(value)))
                    if nome and nome != 'N/A':
                        partes_info.append(f"{field}: {nome}")
                elif isinstance(value, str) and value.strip():
                    partes_info.append(f"{field}: {value}")
        
        return " | ".join(partes_info) if partes_info else 'N/A'
    
    def test_extract_exequentes(self, process_number: str, trf: str = None) -> Dict[str, Any]:
        """Função de teste para extrair EXEQUENTES de um processo específico"""
        try:
            self.logger.info(f"=== TESTE DE EXTRAÇÃO DE EXEQUENTES ===")
            self.logger.info(f"Processo: {process_number}")
            self.logger.info(f"TRF: {trf}")
            
            # Busca o processo
            query = {
                "query": {
                    "term": {
                        "numeroProcesso": process_number
                    }
                },
                "size": 1
            }
            
            if trf:
                result = self.client.search(trf, query)
            else:
                result = self._search_all_trfs(query)
            
            if not result or not result.get('hits', {}).get('hits', []):
                return {
                    'success': False,
                    'error': 'Processo não encontrado',
                    'process_number': process_number
                }
            
            # Pega o primeiro resultado
            hit = result['hits']['hits'][0]
            source = hit['_source']
            
            self.logger.info(f"=== DADOS BRUTOS DO PROCESSO ===")
            self.logger.info(f"Campos disponíveis: {list(source.keys())}")
            
            # Analisa movimentos
            movimentos = source.get('movimentos', [])
            self.logger.info(f"Total de movimentos: {len(movimentos)}")
            
            for i, movimento in enumerate(movimentos[:10]):  # Primeiros 10 movimentos
                self.logger.info(f"--- Movimento {i+1} ---")
                self.logger.info(f"Nome: {movimento.get('nome', 'N/A')}")
                self.logger.info(f"Data: {movimento.get('dataHora', 'N/A')}")
                
                complementos = movimento.get('complementosTabelados', [])
                self.logger.info(f"Complementos: {len(complementos)}")
                
                # Busca por EXEQUENTE no nome do movimento
                nome_movimento = movimento.get('nome', '')
                if 'exequente' in nome_movimento.lower():
                    self.logger.info(f"*** MOVIMENTO COM EXEQUENTE ENCONTRADO: {nome_movimento}")
                
                for j, complemento in enumerate(complementos[:5]):  # Primeiros 5 complementos
                    self.logger.info(f"  Complemento {j+1}:")
                    self.logger.info(f"    Descrição: {complemento.get('descricao', 'N/A')}")
                    self.logger.info(f"    Nome: {complemento.get('nome', 'N/A')}")
                    self.logger.info(f"    Valor: {complemento.get('valor', 'N/A')}")
                    
                    # Busca por EXEQUENTE nos complementos
                    descricao = complemento.get('descricao', '')
                    nome_comp = complemento.get('nome', '')
                    valor = complemento.get('valor', '')
                    
                    if any('exequente' in str(x).lower() for x in [descricao, nome_comp, valor]):
                        self.logger.info(f"*** COMPLEMENTO COM EXEQUENTE ENCONTRADO:")
                        self.logger.info(f"    Descrição: {descricao}")
                        self.logger.info(f"    Nome: {nome_comp}")
                        self.logger.info(f"    Valor: {valor}")
            
            # Extrai EXEQUENTES
            exequentes = self._extract_exequentes(source)
            
            self.logger.info(f"=== RESULTADO DA EXTRAÇÃO ===")
            self.logger.info(f"EXEQUENTES encontrados: {exequentes}")
            
            return {
                'success': True,
                'process_number': process_number,
                'total_movimentos': len(movimentos),
                'exequentes': exequentes,
                'exequentes_count': len(exequentes)
            }
            
        except Exception as e:
            self.logger.error(f"Erro no teste de extração: {e}")
            return {
                'success': False,
                'error': str(e),
                'process_number': process_number
            }