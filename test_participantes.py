# -*- coding: utf-8 -*-
"""
Teste Completo de Extração de Participantes do DataJud
Testa a extração de informações de participantes (exequentes, partes, etc) 
segundo a estrutura de dados fornecida.
"""
import sys
import os
import json
import logging
from datetime import datetime

# Adiciona o diretório src ao path
sys.path.append(os.path.join(os.path.dirname(__file__), 'src'))

from search_client_final import DataJudSearchClient
from search_engine_final import DataJudSearchEngine
from datajud_client import DataJudClient
from exceptions import DataJudException

# Configurar logging
logging.basicConfig(
    level=logging.INFO,
    format='%(asctime)s - %(name)s - %(levelname)s - %(message)s'
)
logger = logging.getLogger(__name__)

class ParticipantExtractionTest:
    """Classe para testar extração de participantes do DataJud"""
    
    def __init__(self):
        """Inicializa o teste"""
        try:
            self.client = DataJudClient()
            self.search_engine = DataJudSearchEngine(self.client)
            self.search_client = DataJudSearchClient()
            logger.info("Teste de Participantes inicializado com sucesso")
        except Exception as e:
            logger.error(f"Erro ao inicializar teste: {e}")
            raise
    
    def test_process_structure(self, process_number: str, trf: str = 'trf1') -> dict:
        """
        Testa a estrutura completa de um processo segundo o schema fornecido
        
        Args:
            process_number: Número do processo (CNJ sem formatação)
            trf: TRF a ser consultado
            
        Returns:
            Dict com os dados do processo e informações de participantes
        """
        logger.info(f"=== TESTE DE ESTRUTURA DE PROCESSO ===")
        logger.info(f"Processo: {process_number}")
        logger.info(f"TRF: {trf}")
        
        try:
            # Constrói query
            query = {
                "query": {
                    "term": {
                        "numeroProcesso": process_number
                    }
                },
                "size": 1
            }
            
            # Executa busca
            result = self.client.search(trf, query)
            
            if not result or not result.get('hits', {}).get('hits', []):
                return {
                    'success': False,
                    'error': 'Processo não encontrado',
                    'process_number': process_number
                }
            
            # Obtém dados brutos
            hit = result['hits']['hits'][0]
            source = hit['_source']
            
            # Extrai dados segundo o schema
            process_data = self._extract_process_data(source)
            
            # Extrai participantes
            participants = self._extract_participants(source)
            
            logger.info(f"=== DADOS EXTRAÍDOS ===")
            logger.info(f"ID: {process_data.get('id', 'N/A')}")
            logger.info(f"Número do Processo: {process_data.get('numero_processo', 'N/A')}")
            logger.info(f"Classe: {process_data.get('classe', {}).get('nome', 'N/A')}")
            logger.info(f"Assuntos: {len(process_data.get('assuntos', []))}")
            logger.info(f"Participantes: {len(participants)}")
            
            return {
                'success': True,
                'process_number': process_number,
                'process_data': process_data,
                'participants': participants,
                'raw_data': source  # Para debug
            }
            
        except Exception as e:
            logger.error(f"Erro no teste: {e}")
            import traceback
            logger.error(f"Traceback: {traceback.format_exc()}")
            return {
                'success': False,
                'error': str(e),
                'process_number': process_number
            }
    
    def _extract_process_data(self, source: dict) -> dict:
        """
        Extrai dados do processo segundo o schema fornecido
        
        Schema esperado:
        - id: text/keyword
        - tribunal: text/keyword
        - numeroProcesso: text/keyword
        - dataAjuizamento: datetime
        - grau: text/keyword
        - nivelSigilo: long
        - formato: object{}
        - sistema: object{}
        - classe: object{}
        - assuntos: array[]
        - orgaoJulgador: object{}
        - movimentos: array[]
        """
        return {
            'id': source.get('id', 'N/A'),
            'tribunal': source.get('tribunal', 'N/A'),
            'numero_processo': source.get('numeroProcesso', 'N/A'),
            'data_ajuizamento': source.get('dataAjuizamento', 'N/A'),
            'grau': source.get('grau', 'N/A'),
            'nivel_sigilo': source.get('nivelSigilo', 'N/A'),
            'formato': source.get('formato', {}),
            'sistema': source.get('sistema', {}),
            'classe': source.get('classe', {}),
            'assuntos': source.get('assuntos', []),
            'orgao_julgador': source.get('orgaoJulgador', {}),
            'movimentos': source.get('movimentos', [])
        }
    
    def _extract_participants(self, source: dict) -> list:
        """
        Extrai informações de participantes do processo
        
        Busca em:
        - movimentos (principalmente para EXEQUENTES em precatórios)
        - campos de partes processuais
        - complementosTabelados dos movimentos
        """
        participants = []
        
        # 1. Extrair EXEQUENTES (credores em precatórios)
        exequentes = self._extract_exequentes(source)
        participants.extend(exequentes)
        
        # 2. Extrair outras partes processuais
        outras_partes = self._extract_outras_partes(source)
        participants.extend(outras_partes)
        
        # 3. Verificar se há participantes em campos específicos
        participantes_diretos = self._extract_participantes_diretos(source)
        participants.extend(participantes_diretos)
        
        return participants
    
    def _extract_exequentes(self, source: dict) -> list:
        """
        Extrai EXEQUENTES (credores) dos movimentos processuais
        
        Segundo o schema, busca em:
        - movimentos.complementosTabelados (principalmente)
        - movimentos.nome
        """
        exequentes = []
        movimentos = source.get('movimentos', [])
        
        logger.info(f"Analisando {len(movimentos)} movimentos para EXEQUENTES")
        
        for movimento in movimentos:
            if not isinstance(movimento, dict):
                continue
            
            # Busca em complementosTabelados
            complementos = movimento.get('complementosTabelados', [])
            
            for complemento in complementos:
                if not isinstance(complemento, dict):
                    continue
                
                # Extrai dados do complemento
                descricao = complemento.get('descricao', '')
                nome = complemento.get('nome', '')
                valor = complemento.get('valor', '')
                codigo = complemento.get('codigo', '')
                
                # Verifica se é informação de EXEQUENTE
                if self._is_exequente_info(descricao, nome, valor):
                    exequente_data = self._parse_exequente(descricao, nome, valor)
                    if exequente_data:
                        exequentes.append({
                            'tipo': 'EXEQUENTE',
                            'dados': exequente_data,
                            'movimento': movimento.get('nome', 'N/A'),
                            'data_movimento': movimento.get('dataHora', 'N/A'),
                            'complemento': {
                                'codigo': codigo,
                                'descricao': descricao,
                                'nome': nome
                            }
                        })
            
            # Busca no nome do movimento
            nome_movimento = movimento.get('nome', '')
            if 'exequente' in nome_movimento.lower():
                exequente_data = self._extract_from_text(nome_movimento)
                if exequente_data:
                    exequentes.append({
                        'tipo': 'EXEQUENTE',
                        'dados': exequente_data,
                        'movimento': nome_movimento,
                        'data_movimento': movimento.get('dataHora', 'N/A')
                    })
        
        logger.info(f"EXEQUENTES encontrados: {len(exequentes)}")
        return exequentes
    
    def _extract_participants_enhanced(self, raw_data: dict) -> list:
        """Extrai participantes de forma mais ampla, analisando todos os movimentos"""
        logger.info("=== EXTRAÇÃO APRIMORADA DE PARTICIPANTES ===")
        
        if not raw_data or not isinstance(raw_data, dict):
            logger.warning("Dados brutos inválidos para extração aprimorada")
            return []
        
        movimentos = raw_data.get('movimentos', [])
        if not movimentos:
            logger.warning("Nenhum movimento encontrado para extração aprimorada")
            return []
        
        logger.info(f"Analisando {len(movimentos)} movimentos para PARTICIPANTES (modo aprimorado)")
        
        participantes = []
        
        for movimento in movimentos:
            nome_movimento = movimento.get('nome', '')
            complementos = movimento.get('complementosTabelados', [])
            
            for complemento in complementos:
                descricao = complemento.get('descricao', '')
                nome = complemento.get('nome', '')
                valor = complemento.get('valor', '')
                
                # Verifica se pode ser um participante
                if self._is_potential_participant(descricao, nome, valor, nome_movimento):
                    participante = self._parse_participant_enhanced(descricao, nome, valor, nome_movimento)
                    if participante:
                        participantes.append(participante)
        
        logger.info(f"PARTICIPANTES encontrados (modo aprimorado): {len(participantes)}")
        return participantes
    
    def _is_potential_participant(self, descricao: str, nome: str, valor: str, movimento: str) -> bool:
        """Verifica se pode ser um participante (critérios mais amplos)"""
        text = f"{descricao} {nome} {valor} {movimento}".lower()
        
        # Palavras-chave que indicam participante
        participant_keywords = [
            'exequente', 'credor', 'credora', 'beneficiário', 'beneficiária', 
            'autor', 'requerente', 'parte', 'interessado', 'pessoa',
            'nome', 'cpf', 'cnpj', 'documento', 'identificação',
            'sociedade de advogados', 'advocacia', 'escritório', 'associados'
        ]
        
        # Verifica se contém alguma palavra-chave
        has_keyword = any(keyword in text for keyword in participant_keywords)
        
        # Verifica se tem CPF ou CNPJ
        has_document = 'cpf' in text or 'cnpj' in text
        
        # Verifica se parece com um nome de pessoa ou empresa
        looks_like_name = (
            len(text.strip()) > 5 and 
            any(c.isalpha() for c in text) and 
            (' ' in text or '&' in text or ',' in text) and
            not any(term in text for term in [
                'movimento', 'sistema', 'classe', 'formato', 'orgao', 'assunto',
                'distribuição', 'recebimento', 'documento', 'expedição', 'petição',
                'conclusão', 'decisão', 'julgamento', 'sentença', 'acordo',
                'pje', 'eletrônico', 'precatório', 'execução', 'cumprimento',
                'tipo', 'código', 'valor', 'data', 'hora', 'motivo', 'dependência',
                'informações', 'outros', 'certidão', 'mero', 'expediente',
                'tipo_de_distribuicao', 'tipo_de_documento', 'motivo_da_remessa'
            ])
        )
        
        # Verifica se contém padrões de escritórios de advocacia
        looks_like_law_firm = any(pattern in text for pattern in [
            'sociedade de advogados', 'advocacia', '& associados', 'advogados',
            'escritório', 'advocacia', 'sociedade', 'advogado'
        ])
        
        return has_keyword or has_document or looks_like_name or looks_like_law_firm
    
    def _parse_participant_enhanced(self, descricao: str, nome: str, valor: str, movimento: str) -> dict:
        """Extrai dados de participante de forma mais ampla"""
        import re
        
        text = f"{descricao} {nome} {valor}"
        
        participante = {
            'tipo': 'PARTICIPANTE',
            'dados': {
                'nome': None,
                'cpf': None,
                'tipo_pessoa': 'Física'
            },
            'movimento': movimento
        }
        
        # Extrai CPF
        cpf_pattern = r'(\d{3}\.?\d{3}\.?\d{3}-?\d{2})'
        cpf_match = re.search(cpf_pattern, text)
        if cpf_match:
            participante['dados']['cpf'] = cpf_match.group(1)
        
        # Extrai CNPJ
        cnpj_pattern = r'(\d{2}\.?\d{3}\.?\d{3}/?\d{4}-?\d{2})'
        cnpj_match = re.search(cnpj_pattern, text)
        if cnpj_match:
            participante['dados']['cpf'] = cnpj_match.group(1)
            participante['dados']['tipo_pessoa'] = 'Jurídica'
        
        # Extrai nome
        name_patterns = [
            r'([A-ZÁÊÇÕ][A-ZÁÊÇÕ\s,&]{5,80})',  # Nome com 5-80 caracteres (inclui & e ,)
            r'([A-ZÁÊÇÕ][A-ZÁÊÇÕ\s,&]{3,}?)(?:\s*[-–]\s*CPF)',  # Nome antes de "- CPF"
            r'([A-ZÁÊÇÕ][A-ZÁÊÇÕ\s,&]{3,}?)(?:\s*[-–]\s*CNPJ)',  # Nome antes de "- CNPJ"
            r'([A-ZÁÊÇÕ][A-ZÁÊÇÕ\s,&]{3,}?)(?:\s*[-–]\s*SOCIEDADE)',  # Nome antes de "- SOCIEDADE"
            r'([A-ZÁÊÇÕ][A-ZÁÊÇÕ\s,&]{3,}?)(?:\s*[-–]\s*ADVOGADOS)',  # Nome antes de "- ADVOGADOS"
        ]
        
        for pattern in name_patterns:
            match = re.search(pattern, text, re.IGNORECASE)
            if match:
                nome_extraido = match.group(1).strip()
                if len(nome_extraido) > 3 and len(nome_extraido) < 100:
                    participante['dados']['nome'] = nome_extraido
                    break
        
        # Se não encontrou nome específico, usa a descrição ou nome
        if not participante['dados']['nome']:
            if descricao and len(descricao) > 3:
                participante['dados']['nome'] = descricao.strip()
            elif nome and len(nome) > 3:
                participante['dados']['nome'] = nome.strip()
        
        # Define tipo de pessoa
        if participante['dados']['cpf'] and len(participante['dados']['cpf']) > 14:
            participante['dados']['tipo_pessoa'] = 'Jurídica'
        
        # Retorna apenas se tem nome ou documento
        return participante if participante['dados']['nome'] or participante['dados']['cpf'] else None
    
    def _is_exequente_info(self, descricao: str, nome: str, valor: str) -> bool:
        """Verifica se a informação é de um EXEQUENTE"""
        text = f"{descricao} {nome} {valor}".lower()
        
        # Palavras-chave que indicam EXEQUENTE
        keywords = ['exequente', 'credor', 'credora', 'beneficiário', 'beneficiária', 'autor', 'requerente']
        
        for keyword in keywords:
            if keyword in text:
                return True
        
        # Verifica se tem CPF (indicativo de pessoa)
        if 'cpf:' in text or 'cpf' in text:
            return True
        
        # Verifica se tem CNPJ (indicativo de pessoa jurídica)
        if 'cnpj:' in text or 'cnpj' in text:
            return True
        
        # Verifica se parece com um nome de pessoa (contém letras e espaços)
        if len(text.strip()) > 5 and any(c.isalpha() for c in text) and ' ' in text:
            # Exclui termos que não são nomes de pessoas
            excluded_terms = [
                'movimento', 'sistema', 'classe', 'formato', 'orgao', 'assunto',
                'distribuição', 'recebimento', 'documento', 'expedição', 'petição',
                'conclusão', 'decisão', 'julgamento', 'sentença', 'acordo',
                'pje', 'eletrônico', 'precatório', 'execução', 'cumprimento',
                'tipo', 'código', 'valor', 'data', 'hora', 'motivo'
            ]
            
            if not any(term in text for term in excluded_terms):
                return True
        
        return False
    
    def _parse_exequente(self, descricao: str, nome: str, valor: str) -> dict:
        """Extrai dados estruturados do EXEQUENTE"""
        import re
        
        # Monta texto completo
        text = f"{descricao} {nome} {valor}"
        
        exequente = {
            'nome': None,
            'cpf': None,
            'descricao': descricao.strip() if descricao else None,
            'tipo_pessoa': None
        }
        
        # Extrai CPF
        cpf_pattern = r'(\d{3}\.?\d{3}\.?\d{3}-?\d{2})'
        cpf_match = re.search(cpf_pattern, text)
        if cpf_match:
            exequente['cpf'] = cpf_match.group(1)
        
        # Extrai CNPJ
        cnpj_pattern = r'(\d{2}\.?\d{3}\.?\d{3}/?\d{4}-?\d{2})'
        cnpj_match = re.search(cnpj_pattern, text)
        if cnpj_match:
            exequente['cpf'] = cnpj_match.group(1)
            exequente['tipo_pessoa'] = 'Jurídica'
        
        # Extrai nome (tenta diferentes padrões)
        name_patterns = [
            r'([A-ZÁÊÇÕ][A-ZÁÊÇÕ\s]{10,60}?)(?:[-–]|CPF|CNPJ|$)',  # Nome antes de traço ou CPF
            r'EXEQUENTE[:\s]+([A-ZÁÊÇÕ][A-ZÁÊÇÕ\s]{10,60})',  # Após "EXEQUENTE:"
            r'([A-ZÁÊÇÕ][A-ZÁÊÇÕ\s]{3,}?)(?:\s*[-–]\s*CPF)',  # Nome antes de "- CPF"
            r'([A-ZÁÊÇÕ][A-ZÁÊÇÕ\s]{5,50})',  # Qualquer nome com 5-50 caracteres
        ]
        
        for pattern in name_patterns:
            match = re.search(pattern, text, re.IGNORECASE)
            if match:
                nome_extraido = match.group(1).strip()
                # Valida se é um nome válido
                if len(nome_extraido) > 5 and len(nome_extraido) < 100:
                    # Verifica se não é um termo excluído
                    excluded_terms = [
                        'movimento', 'sistema', 'classe', 'formato', 'orgao', 'assunto',
                        'distribuição', 'recebimento', 'documento', 'expedição', 'petição',
                        'conclusão', 'decisão', 'julgamento', 'sentença', 'acordo',
                        'pje', 'eletrônico', 'precatório', 'execução', 'cumprimento',
                        'tipo', 'código', 'valor', 'data', 'hora', 'motivo', 'dependência',
                        'informações', 'outros', 'certidão', 'mero', 'expediente'
                    ]
                    
                    if not any(term in nome_extraido.lower() for term in excluded_terms):
                        exequente['nome'] = nome_extraido
                        break
        
        # Se não encontrou nome específico, usa a descrição ou nome
        if not exequente['nome']:
            if descricao and len(descricao) > 5:
                exequente['nome'] = descricao.strip()
            elif nome and len(nome) > 5:
                exequente['nome'] = nome.strip()
        
        # Define tipo de pessoa
        if not exequente['tipo_pessoa']:
            if exequente['cpf'] and len(exequente['cpf']) > 14:
                exequente['tipo_pessoa'] = 'Jurídica'
            else:
                exequente['tipo_pessoa'] = 'Física'
        
        return exequente if exequente['nome'] or exequente['cpf'] else None
    
    def _extract_from_text(self, text: str) -> dict:
        """Extrai dados de EXEQUENTE de um texto genérico"""
        import re
        
        exequente = {
            'nome': None,
            'cpf': None,
            'tipo_pessoa': None,
            'descricao': text
        }
        
        # Extrai CPF
        cpf_pattern = r'(\d{3}\.?\d{3}\.?\d{3}-?\d{2})'
        cpf_match = re.search(cpf_pattern, text)
        if cpf_match:
            exequente['cpf'] = cpf_match.group(1)
        
        # Extrai nome
        name_pattern = r'([A-ZÁÊÇÕ][A-ZÁÊÇÕ\s]{10,60}?)(?:[-–]|CPF|$)'
        name_match = re.search(name_pattern, text)
        if name_match:
            exequente['nome'] = name_match.group(1).strip()
        
        if not exequente['nome']:
            exequente['nome'] = text[:80] if len(text) > 10 else None
        
        return exequente if exequente['nome'] else None
    
    def _extract_outras_partes(self, source: dict) -> list:
        """Extrai outras partes processuais (réus, requeridos, etc)"""
        partes = []
        
        # Busca em campos de partes
        partes_fields = ['partes', 'partesProcesso', 'poloAtivo', 'poloPassivo']
        
        for field in partes_fields:
            value = source.get(field)
            if value:
                if isinstance(value, list):
                    for item in value:
                        if isinstance(item, dict):
                            parte_data = self._parse_parte(item)
                            if parte_data:
                                partes.append({
                                    'tipo': 'PARTE',
                                    'dados': parte_data,
                                    'campo_origem': field
                                })
        
        return partes
    
    def _parse_parte(self, item: dict) -> dict:
        """Extrai dados estruturados de uma parte"""
        parte = {
            'nome': item.get('nome', item.get('name', None)),
            'tipo': item.get('tipo', item.get('type', 'N/A')),
            'cpf_cnpj': item.get('cpf', item.get('cnpj', item.get('cpfCnpj', None))),
            'qualificacao': item.get('qualificacao', item.get('qualification', None))
        }
        
        return parte if parte['nome'] else None
    
    def _extract_participantes_diretos(self, source: dict) -> list:
        """Extrai participantes de campos específicos"""
        participantes = []
        
        # Campos específicos onde podem estar participantes reais
        participant_fields = ['partes', 'partesProcesso', 'poloAtivo', 'poloPassivo', 
                             'exequente', 'credor', 'autor', 'reu', 'requerente', 'requerido']
        
        # Busca apenas em campos específicos de participantes
        for field in participant_fields:
            if field in source:
                value = source[field]
                if isinstance(value, dict) and self._is_participant_dict(value):
                    participante = {
                        'tipo': self._get_participant_type(value),
                        'dados': value,
                        'campo_origem': field
                    }
                    participantes.append(participante)
                elif isinstance(value, list):
                    for item in value:
                        if isinstance(item, dict) and self._is_participant_dict(item):
                            participante = {
                                'tipo': self._get_participant_type(item),
                                'dados': item,
                                'campo_origem': field
                            }
                            participantes.append(participante)
        
        return participantes
    
    def _is_participant_dict(self, data: dict) -> bool:
        """Verifica se um dict contém informações de participante"""
        # Campos que indicam participante REAL (pessoa física/jurídica)
        participant_keys = ['cpf', 'cnpj', 'cpfCnpj', 'participante', 'participant', 'pessoa', 'person']
        
        # Verifica se tem CPF/CNPJ (indicativo de pessoa)
        if any(key in data for key in participant_keys):
            return True
        
        # Verifica se tem nome E é uma pessoa (não movimento/sistema/classe)
        if 'nome' in data:
            nome = str(data.get('nome', '')).lower()
            # Exclui movimentos processuais, sistemas, classes, etc.
            excluded_terms = [
                'movimento', 'sistema', 'classe', 'formato', 'orgao', 'assunto',
                'distribuição', 'recebimento', 'documento', 'expedição', 'petição',
                'conclusão', 'decisão', 'julgamento', 'sentença', 'acordo',
                'pje', 'eletrônico', 'precatório', 'execução', 'cumprimento'
            ]
            
            # Se o nome contém termos excluídos, não é participante
            if any(term in nome for term in excluded_terms):
                return False
            
            # Se tem nome e não é termo excluído, pode ser participante
            return len(nome) > 3
        
        return False
    
    def _get_participant_type(self, data: dict) -> str:
        """Determina o tipo de participante"""
        if 'exequente' in str(data).lower():
            return 'EXEQUENTE'
        elif 'credor' in str(data).lower():
            return 'CREDOR'
        elif 'requerente' in str(data).lower() or 'autor' in str(data).lower():
            return 'REQUERENTE'
        elif 'requerido' in str(data).lower() or 'réu' in str(data).lower():
            return 'REQUERIDO'
        else:
            return 'PARTICIPANTE'
    
    def run_comprehensive_test(self, process_number: str = '10039215520184013200', trf: str = 'trf1'):
        """
        Executa teste completo
        
        Args:
            process_number: Número do processo a ser testado
            trf: TRF a ser consultado
        """
        logger.info("="*80)
        logger.info("TESTE COMPLETO DE EXTRAÇÃO DE PARTICIPANTES")
        logger.info("="*80)
        
        # Executa teste
        result = self.test_process_structure(process_number, trf)
        
        # Exibe resultados
        if result.get('success'):
            logger.info("")
            logger.info("="*80)
            logger.info("RESULTADOS DO TESTE")
            logger.info("="*80)
            
            # Dados do processo
            process_data = result.get('process_data', {})
            logger.info("")
            logger.info("DADOS DO PROCESSO:")
            logger.info(f"  ID: {process_data.get('id', 'N/A')}")
            logger.info(f"  Número: {process_data.get('numero_processo', 'N/A')}")
            logger.info(f"  Tribunal: {process_data.get('tribunal', 'N/A')}")
            logger.info(f"  Classe: {process_data.get('classe', {}).get('nome', 'N/A')}")
            logger.info(f"  Assuntos: {len(process_data.get('assuntos', []))}")
            logger.info(f"  Movimentos: {len(process_data.get('movimentos', []))}")
            
            # Participantes
            participants = result.get('participants', [])
            logger.info("")
            logger.info("PARTICIPANTES ENCONTRADOS:")
            logger.info(f"  Total: {len(participants)}")
            
            # Agrupa por tipo
            participantes_por_tipo = {}
            for p in participants:
                tipo = p.get('tipo', 'OUTROS')
                if tipo not in participantes_por_tipo:
                    participantes_por_tipo[tipo] = []
                participantes_por_tipo[tipo].append(p)
            
            # Exibe por tipo
            for tipo, lista in participantes_por_tipo.items():
                logger.info("")
                logger.info(f"{tipo} ({len(lista)}):")
                for i, p in enumerate(lista[:5], 1):  # Primeiros 5
                    dados = p.get('dados', {})
                    nome = dados.get('nome', dados.get('nome', 'N/A'))
                    cpf = dados.get('cpf', dados.get('cpf_cnpj', 'N/A'))
                    logger.info(f"  {i}. {nome} - {cpf}")
                
                if len(lista) > 5:
                    logger.info(f"  ... e mais {len(lista) - 5}")
            
            # Salva resultado em arquivo
            self._save_results(result)
            
        else:
            logger.error("")
            logger.error("ERRO NO TESTE:")
            logger.error(f"  {result.get('error', 'Erro desconhecido')}")
        
        logger.info("")
        logger.info("="*80)
        logger.info("TESTE CONCLUÍDO")
        logger.info("="*80)
    
    def _save_results(self, result: dict):
        """Salva resultados em arquivo JSON"""
        try:
            filename = f"test_result_{datetime.now().strftime('%Y%m%d_%H%M%S')}.json"
            
            # Remove dados brutos para reduzir tamanho
            result_copy = result.copy()
            if 'raw_data' in result_copy:
                result_copy.pop('raw_data')
            
            with open(filename, 'w', encoding='utf-8') as f:
                json.dump(result_copy, f, ensure_ascii=False, indent=2)
            
            logger.info(f"Resultado salvo em: {filename}")
        except Exception as e:
            logger.warning(f"Erro ao salvar resultado: {e}")


def main():
    """Função principal"""
    try:
        # Inicializa teste
        test = ParticipantExtractionTest()
        
        # Executa teste com processo padrão
        # Pode ser alterado para testar outros processos
        test.run_comprehensive_test(
            process_number='10039215520184013200',
            trf='trf1'
        )
        
    except Exception as e:
        logger.error(f"Erro no teste principal: {e}")
        import traceback
        logger.error(f"Traceback: {traceback.format_exc()}")


if __name__ == '__main__':
    main()

